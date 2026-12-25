"""CunCAPU ONNX inference (public, model-first).

The ONNX file is the product; this wrapper is an optional Python
convenience. Any ONNX Runtime consumer implementing docs/ONNX_CONTRACT.md
gets identical results without this package.

Model location: explicit model_path/model_dir > $CUNCAPU_MODEL_DIR >
$CUNCAPU_MODEL_PATH > bundled package models/ > checkout models/ >
./models/cuncapu. A model directory must contain vocab.json next to the
.onnx file. Models are relocatable — no absolute paths are baked in.
"""
from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .features import (
    CASE_LABELS,
    LINE_END_NONE_BIAS,
    PUNCT_LABELS,
    PUNCTUATED_MIN_MARGIN,
    Vocab,
    apply_case,
    apply_span_edits,
    encode_batch,
    nfc,
    predict_windows,
    split_protected_spans,
    syllable_spans,
)

_INPUTS = ("syll_ids", "char_ids", "char_mask", "feats", "mask")
_MODEL_NAMES = ("cun-capu.onnx", "cun-capu-q8.onnx", "capu.onnx", "model.int8.onnx", "model.onnx",
                "cun-capu-lite.onnx", "cun-capu-max.onnx")
_DETACHED_RE = re.compile(r"[^\S\n]+([.,;:?!]+)(?!\S)")  # dấu rời: "đẹp . tôi"
_NO_MARK_BEFORE_RE = re.compile(r"[^\S\n]+(?:\(|[–—-](?!\S))")  # trước "(" và gạch ngang rời
_HAS_MARK_RE = re.compile(r"\w[.,;:?!](?!\S)")
# Ends a paragraph and is copied as it is: a fenced code block, a subtitle time line (with its number), a blank line.
_BREAK_RE = re.compile(r"(^[ \t]*```[^`\n]*\n(?s:.*?\n)?[ \t]*```[^\n]*"
                       r"|^(?:[0-9]+[ \t\r]*\n)?[ \t]*[0-9:.,]+ --> [^\n]*|\n[ \t\r]*\n)", re.M)
_DIGIT_UNIT_RE = re.compile(r"[\W\d_]*\d[^\W\d_]")  # "50kg", "8h30", "1,5kg", "10-15kg"

# Tiếng ngập ngừng của lời nói: từ 3 tiếng giữa dòng trở lên thì model đọc dòng không có chúng.
_FILLERS = frozenset({"ờ", "ờm", "ừm", "uhm", "uhmm", "ừmm", "ờờ"})
_NOT_FILLER_AFTER = frozenset({"ậm", "ỡm", "ầm", "ù", "à"})
_MIN_FILLERS = 3
# A line that is certainly an item of its own: bullet, number, "Bước 1", "Chương 2".
_LIST_RE = re.compile(r"\s*(?:[-–—•*+·▪►✓>|#]|\(?(?:\d{1,3}|[a-zđ]|[ivx]{1,4})[.)/]\s"
                      r"|(?:bước|bài|chương|điều|phần|câu)\s+\d+\b)", re.I)
_LINE_DONE = (".", "?", "!", ":", ";", "…", "”", '"')
# Soft wrap: sum over the line ends of (P(no mark) - centre) must reach the minimum; fitted on dev for the
# logits of this model version. Second pair: lines with capitals that already continue in lower case.
_WRAP_LOWER = (0.70, 0.27)
_WRAP_CASED = (0.50, -0.20)
_WRAP_SYLLABLES = 200  # enough of a block to decide


def _is_verse(lines: list[str]) -> bool:
    """Lục bát (6/8), hoặc các dòng cùng 4 đến 8 âm tiết."""
    n = [len(line.split()) for line in lines]
    return len(n) >= 4 and (len(set(n)) == 1 and 4 <= n[0] <= 8
                            or n[0] + n[1] == 14 and n[0] in (6, 8) and all(x == n[k % 2] for k, x in enumerate(n)))


@dataclass(frozen=True)
class TaggedSyllable:
    syllable: str  # lowercased input syllable
    punct: str     # one of PUNCT_LABELS
    case: str      # one of CASE_LABELS

def _has_inner_capital(core: str) -> bool:
    """YouTube, iPhone, mRNA, NaCl: có chữ hoa sau ký tự đầu và có chữ thường."""
    return any(c.isupper() for c in core[1:]) and any(c.islower() for c in core)

def _upper_first_alpha(text: str) -> str:
    for i, ch in enumerate(text):
        if ch.isalpha():
            up = ch.upper()  # "ß" -> "SS", "µ" -> "Μ" là đổi chữ, giữ nguyên
            return text[:i] + up + text[i + 1:] if up.lower() == ch.lower() else text
    return text

def _append_mark(line: str, mark: str) -> str:
    """Thêm dấu cuối dòng, giữ nguyên khoảng trắng cuối (kể cả "\\r" của CRLF)."""
    end = len(line.rstrip())
    return line[:end] + mark + line[end:]

def _try_candidate(cand: Path) -> tuple[Path, Path] | None:
    if cand.is_file() and cand.suffix == ".onnx":
        vocab = cand.parent / "vocab.json"
        return (cand, vocab) if vocab.exists() else None
    if cand.is_dir():
        for name in _MODEL_NAMES:
            onnx = cand / name
            if onnx.exists() and (cand / "vocab.json").exists():
                return onnx, cand / "vocab.json"
    return None

def _resolve(model_dir=None, model_path=None) -> tuple[Path, Path]:
    candidates: list[Path] = []
    explicit = bool(model_path or model_dir)
    if model_path:
        candidates.append(Path(model_path))
    if model_dir:
        candidates.insert(0, Path(model_dir))
    if explicit:
        # An explicit path that does not resolve is an error, never a silent
        # fallback to a different model.
        for cand in candidates:
            found = _try_candidate(cand)
            if found:
                return found
        raise FileNotFoundError(
            f"model_path/model_dir không tồn tại hoặc thiếu vocab.json: {candidates}")
    if os.environ.get("CUNCAPU_MODEL_DIR"):
        candidates.append(Path(os.environ["CUNCAPU_MODEL_DIR"]))
    if os.environ.get("CUNCAPU_MODEL_PATH"):
        candidates.append(Path(os.environ["CUNCAPU_MODEL_PATH"]))
    here = Path(__file__).resolve().parent
    candidates += [here / "models", here.parent.parent / "models",
                   Path.cwd() / "models" / "cuncapu", Path.cwd() / "models"]
    seen: set[Path] = set()
    for cand in candidates:
        if cand in seen:
            continue
        seen.add(cand)
        found = _try_candidate(cand)
        if found:
            return found
    raise FileNotFoundError(
        "Không tìm thấy model CunCAPU (cun-capu.onnx + vocab.json). Truyền "
        "Restorer(model_path='đường/dẫn/cun-capu.onnx') hoặc "
        "Restorer(model_dir='thư mục chứa model'), hoặc đặt $CUNCAPU_MODEL_DIR.")

class Restorer:
    """Vietnamese capitalization + punctuation restoration (ONNX)."""

    def __init__(self, model_path: str | Path | None = None,
                 model_dir: str | Path | None = None, threads: int = 0,
                 providers: list[str] | None = None):
        self._sess: Any = None
        self.onnx_path, vocab_path = _resolve(model_dir, model_path)
        self.model_dir = self.onnx_path.parent
        self.vocab = Vocab.load(vocab_path)
        import onnxruntime as ort
        so = ort.SessionOptions()
        if threads > 0:
            so.intra_op_num_threads = threads
        self._sess = ort.InferenceSession(
            str(self.onnx_path), so,
            providers=providers or ["CPUExecutionProvider"])
        self._in_names = {i.name for i in self._sess.get_inputs()}
        self._out_names = ["punct_logits", "case_logits"]

    _ready: tuple | None = None  # (chunk, logits) of the wrap check; the joined block needs the same model call

    def _run(self, chunk: list[str]):
        ready, self._ready = self._ready, None
        if ready and ready[0] == chunk:
            return ready[1]
        arrs = encode_batch([chunk], self.vocab)
        outs = self._sess.run(self._out_names, {k: v for k, v in zip(_INPUTS, arrs) if k in self._in_names})
        return outs[0][0], outs[1][0]

    def predict_labels(self, syllables: list[str], min_margin: float = 0.0,
                       case_now: list[int] | None = None, end_bias: float = 0.0) -> tuple[list[int], list[int]]:
        """Syllables -> (punct_ids, case_ids) THÔ của model (chưa áp sentence-case).

        Một lượt ONNX cho tới 512 âm tiết; dài hơn thì cửa sổ 512 chồng 128
        ngữ cảnh mỗi phía (features.window_plan), mỗi cửa sổ một session.run.
        """
        keep = [k for k, s in enumerate(syllables)
                if not (k and s.lower() in _FILLERS and syllables[k - 1].lower() not in _NOT_FILLER_AFTER)]
        if len(syllables) - len(keep) < _MIN_FILLERS:
            return predict_windows(self._run, syllables, min_margin, case_now, end_bias)
        p, c = predict_windows(self._run, [syllables[k] for k in keep], min_margin,
                               [case_now[k] for k in keep] if case_now else None, end_bias)
        p_ids, c_ids = [0] * len(syllables), [0] * len(syllables)
        for a, k in enumerate(keep):
            p_ids[k], c_ids[k] = p[a], c[a]
        last, kept = keep[-1], set(keep)
        for k in range(1, last):
            if k not in kept and p_ids[k - 1] in (2, 4, 5) and k - 1 in kept and k + 1 in kept:
                p_ids[k] = 1  # "… . Ừm, tôi …"
        if last < len(syllables) - 1 and p_ids[last]:  # dòng kết thúc bằng tiếng đệm
            p_ids[-1], p_ids[last] = p_ids[last], 1
        return p_ids, c_ids

    def tag(self, text: str) -> list[TaggedSyllable]:
        """Text -> per-syllable (punct, case) tags cho các âm tiết prose
        (bỏ qua protected spans và token chỉ gồm dấu câu)."""
        text = nfc(text)
        spans = syllable_spans(text, split_protected_spans(text))
        if not spans:
            return []
        p_ids, c_ids = self.predict_labels([sp.core for sp in spans])
        return [TaggedSyllable(syllable=sp.core.lower(), punct=PUNCT_LABELS[p],
                               case=CASE_LABELS[c])
                for sp, p, c in zip(spans, p_ids, c_ids, strict=True)]

    def restore(self, text: str, mode: str = "restore",
                capitalize_first: bool | None = None,
                ensure_final_period: bool = False, join_lines: bool | None = None) -> str:
        """Khôi phục viết hoa/dấu câu bằng cách sửa trên text gốc (edit-based).

        Modes:
        - "restore" (mặc định): áp nhãn case/punct của model lên prose;
          punctuation sẵn có được giữ nguyên, protected spans giữ nguyên văn.
        - "preserve": chỉ bổ sung cho âm tiết đã lowercase và vị trí chưa có
          dấu câu; không hạ/thay đổi chữ đã hoa sẵn.
        - "stream": như preserve, không chèn dấu ở âm tiết cuối và mặc định
          không viết hoa âm tiết đầu (đoạn stream có thể bắt đầu giữa câu —
          truyền capitalize_first=True khi đoạn trước kết thúc bằng . ? !).

        Dòng đã có dấu câu (người viết sẵn, hoặc output của chính restore) chỉ được
        chèn thêm dấu khi model chắc (logit hơn NONE ≥ PUNCTUATED_MIN_MARGIN), nên
        văn bản viết tay ít bị sửa và restore(restore(x)) ≈ restore(x).

        Viết hoa đầu câu là luật xác định (sau . ? ! — có sẵn hoặc model chèn)
        ở MỌI mode; model chỉ quyết định hoa "nội tại" (tên riêng, viết tắt),
        nên sau dấu phẩy không còn bị viết hoa vì model tưởng là đầu câu.

        join_lines: None (default) detects soft wraps (subtitles, ASR, wrapped text) for each
        blank-line block; True treats every single newline as a soft wrap (one context per
        blank-line paragraph); False restores each line on its own. Stream mode never joins by itself.
        Nếu kết quả
        vi phạm toàn vẹn nội dung (cores thay đổi), trả về fallback an toàn
        thay vì output đã hỏng.
        """
        if mode not in ("restore", "preserve", "stream"):
            raise ValueError(f"mode lạ: {mode!r} (hỗ trợ: restore, preserve, stream)")
        if capitalize_first is None:
            capitalize_first = mode != "stream"
        if mode == "stream":
            ensure_final_period = False
        text = nfc(text)
        if not text.strip():
            return text
        # Đơn vị xử lý: một dòng, hoặc cả khối (tách bởi _BREAK_RE) khi xuống dòng chỉ là ngắt dòng mềm
        # (phụ đề, ASR, văn bản bị wrap); vị trí xuống dòng luôn được giữ nguyên.
        if join_lines is None and mode == "stream":
            join_lines = False
        blocks = _BREAK_RE.split(text)
        several = sum(1 for block in blocks[::2] if block.strip()) > 1
        # Text that has marks already: a capitalised line without one was left so on purpose (heading).
        done = PUNCTUATED_MIN_MARGIN if any(_HAS_MARK_RE.search(block) for block in blocks[::2]) else 0.0
        out: list[str] = []
        for i, block in enumerate(blocks):
            if i % 2 or not block.strip():
                out.append(block)
                continue
            joined = self._soft_wrapped(block.strip("\n").split("\n")) if join_lines is None else join_lines
            parts = [block] if joined else re.split(r"(\n)", block)
            end_bias = LINE_END_NONE_BIAS if several or sum(1 for p in parts if p.strip()) > 1 else 0.0
            out += [self._restore_line(p, mode, capitalize_first, ensure_final_period,
                                       end_bias + (done if end_bias and p.lstrip()[:1].isupper() else 0.0))
                    if p.strip() else p for p in parts]
        return "".join(out)

    def _soft_wrapped(self, lines: list[str]) -> bool:
        """Các dòng là một đoạn văn bị ngắt dòng? Luật rẻ trước, rồi P(không dấu) của model ở cuối mỗi dòng."""
        # The first line may be a list item that is wrapped itself, and in a long text a line starts with "-" by chance.
        if (len(lines) < 2 or _is_verse(lines)
                or sum(bool(_LIST_RE.match(line)) for line in lines[1:]) * 10 >= len(lines)):
            return False
        open_ends = [b.lstrip()[:1] for a, b in zip(lines, lines[1:]) if not a.rstrip().endswith(_LINE_DONE)]
        if not open_ends:
            return False
        cased = any(c.isupper() for line in lines for c in line) and any(line.upper() != line for line in lines)
        if cased and sum(ch.islower() or ch.isdigit() for ch in open_ends) * 2 < len(open_ends):
            return False
        cores: list[str] = []
        ends: list[int] = []  # last syllable of each line that has a syllable after it
        for line in lines:
            new = [sp.core for sp in syllable_spans(line, split_protected_spans(line))]
            if new and cores:
                ends.append(len(cores) - 1)
            cores += new
            if len(cores) > _WRAP_SYLLABLES:
                break
        chunk = cores[:_WRAP_SYLLABLES]
        ends = [k for k in ends if k < len(chunk) - 1]
        if not ends:
            return False
        out = self._run(chunk)
        logits = out[0][ends]
        odds = np.exp(logits - logits.max(-1, keepdims=True))
        centre, minimum = _WRAP_CASED if cased else _WRAP_LOWER
        joined = float((odds[:, 0] / odds.sum(-1) - centre).sum()) >= minimum
        if joined and chunk == cores:
            self._ready = (chunk, out)
        return joined

    def _restore_line(self, line: str, mode: str, capitalize_first: bool,
                      ensure_final_period: bool, end_bias: float = 0.0) -> str:
        protected = split_protected_spans(line)
        spans = syllable_spans(line, protected)
        if not spans:
            return line
        # Dấu rời thuộc về token đứng trước nó.
        trails = []
        for sp in spans:
            m = _DETACHED_RE.match(line, sp.token_end)
            trails.append(line[sp.core_end:sp.token_end] + (m[1] if m else ""))
        punctuated = any(ch in trail for trail in trails for ch in ".,;:?!")
        letters = [sp.core for sp in spans if any(c.isalpha() for c in sp.core)]
        capped = sum(1 for core in letters if core != core.lower())
        # Có dấu câu và chỉ một phần (≤ nửa) từ viết hoa: người viết đã cố ý chọn hoa/thường.
        case_now = ([next((i for i, lab in enumerate(CASE_LABELS) if apply_case(sp.core.lower(), lab) == sp.core), -1)
                     for sp in spans] if punctuated and 0 < capped * 2 <= len(letters) else None)
        p_ids, c_ids = self.predict_labels([sp.core for sp in spans],
                                           PUNCTUATED_MIN_MARGIN if punctuated else 0.0, case_now, end_bias)
        caps = sum(1 for sp in spans if len(sp.core) > 1 and sp.core.isupper())
        alpha = sum(1 for sp in spans if any(c.isalpha() for c in sp.core))
        # A mostly-caps line is restored as before; on a mixed line an all-caps token is intentional.
        keep_caps = 0 < caps * 2 <= alpha
        # YouTube, iPhone giữ nguyên, trừ dòng hoa/thường ngẫu nhiên: quá nửa số từ (và ≥ 2 từ) như vậy.
        inner = [_has_inner_capital(sp.core) for sp in spans]
        words = sum(1 for sp in spans if len(sp.core) > 1 and any(c.isalpha() for c in sp.core))
        if sum(inner) > 1 and sum(inner) * 2 > words:
            inner = [False] * len(spans)
        quotes = [(m.start(), m.end())
                  for m in re.finditer(r'“[^”\n]+”|‘[^’\n]+’|"[^"\n]+"', line)]
        protected_starts = {a for a, _b in protected}
        new_cores: list[str] = []
        punct_chars: list[str] = []
        prev_terminal = False
        deferred_terminal = ""  # dấu kết bị chặn trước protected span cuối dòng
        for idx, (span, pid, cid) in enumerate(zip(spans, p_ids, c_ids, strict=True)):
            trail = trails[idx]
            if (span.verbatim or inner[idx]
                    or (mode in ("preserve", "stream") and span.core != span.core.lower())
                    or (keep_caps and len(span.core) > 1 and span.core.isupper())):
                new_core = span.core
            else:
                new_core = apply_case(span.core.lower(), CASE_LABELS[cid])
            if (not (span.verbatim or inner[idx] or _DIGIT_UNIT_RE.match(span.core))
                    and (prev_terminal or (idx == 0 and capitalize_first))):
                new_core = _upper_first_alpha(new_core)
            punct_char = ""
            if not any(ch in trail for ch in ".,;:?!"):
                label = PUNCT_LABELS[pid]
                if label != "NONE":
                    punct_char = label
            if punct_char and (_NO_MARK_BEFORE_RE.match(line, span.token_end)
                               or any(a < span.token_end <= b for a, b in quotes)):
                punct_char = ""  # lời trong nháy: chỉ sửa hoa/thường, không chèn dấu mới
            if punct_char in (".", "?", "!"):
                gap_end = spans[idx + 1].token_start if idx < len(spans) - 1 else len(line)
                if any(span.core_end <= a < gap_end for a, _b in protected):
                    deferred_terminal = punct_char
                    punct_char = ""  # không chèn dấu kết trước code/URL/email/quoted (kể cả cuối dòng)
            if span.token_end in protected_starts:
                punct_char = ""  # token dính liền URL/email/literal
            if mode == "stream" and idx == len(spans) - 1:
                punct_char = ""  # stream: không ép dấu câu kết đoạn ở token cuối
            new_cores.append(new_core)
            punct_chars.append(punct_char)
            prev_terminal = punct_char in (".", "?", "!") or any(ch in trail for ch in ".?!")
        out = apply_span_edits(line, spans, new_cores, punct_chars)
        if (deferred_terminal and mode == "restore" and out.strip()
                and not out.rstrip().endswith(tuple(".,;:?!"))):
            out = _append_mark(out, deferred_terminal)  # dời dấu kết ra SAU email/URL
        if ensure_final_period and out.strip() and not out.rstrip().endswith((".", "?", "!")):
            out = _append_mark(out, ".")
        if not self._integrity_ok(line, out, spans, protected, new_cores):
            # Fallback an toàn: không trả output đã thay đổi lexical content; chỉ viết hoa
            # âm tiết prose đầu (không đụng URL/code/số ở đầu dòng).
            sp = spans[0]
            if capitalize_first and not (sp.verbatim or inner[0] or _DIGIT_UNIT_RE.match(sp.core)):
                return line[:sp.core_start] + _upper_first_alpha(sp.core) + line[sp.core_end:]
            return line
        return out

    @staticmethod
    def _integrity_ok(original: str, restored: str, spans, protected, new_cores) -> bool:
        if any(new.lower() != sp.core.lower() for sp, new in zip(spans, new_cores, strict=True)):
            return False
        pos = 0
        for a, b in protected:
            piece = original[a:b]
            found = restored.find(piece, pos)
            if found < 0:
                return False
            pos = found + len(piece)
        return True

    def restore_batch(self, texts: list[str], **kw) -> list[str]:
        return [self.restore(t, **kw) for t in texts]

    def model_info(self) -> dict:
        data = self.onnx_path.read_bytes()
        return {
            "model_path": str(self.onnx_path),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "vocab_size": len(self.vocab.syll),
            "hash_buckets": self.vocab.hash_buckets,
            "punct_labels": PUNCT_LABELS,
            "case_labels": CASE_LABELS,
            "inputs": [{"name": i.name, "type": i.type, "shape": i.shape}
                       for i in self._sess.get_inputs()],
            "outputs": [{"name": o.name, "type": o.type, "shape": o.shape}
                        for o in self._sess.get_outputs()],
            "providers": self._sess.get_providers(),
        }

    def close(self) -> None:
        self._sess = None

    def __enter__(self) -> "Restorer":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
