"""Runtime featurization + label spaces for CunCAPU (numpy only).

Public inference contract: any ONNX consumer must reproduce this logic
(see docs/ONNX_CONTRACT.md). Training-only helpers (gold parsing) are not
included in the public package.

Task per syllable (multi-head sequence tagging, cf. sherpa-onnx Edge-Punct-Casing):
  punct: dấu câu đi SAU âm tiết — NONE , . : ? !
  case:  viết hoa âm tiết — lower / CAPITAL / UPPER / CAPITAL_1 / UPPER_-1
         (4 biến thể cuối khớp nhãn $TRANSFORM_CASE_* của teacher GECToR)

ONNX inputs: syll_ids int64 [B,T], char_ids int64 [B,T,C], char_mask float32
[B,T,C], feats float32 [B,T,4], mask float32 [B,T,1]. Outputs: punct_logits
[B,T,6], case_logits [B,T,5].
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 16
FEAT_DIM = 4
PUNCT_LABELS = ["NONE", ",", ".", ":", "?", "!"]
CASE_LABELS = ["lower", "capital", "upper", "capital_1", "upper_-1"]
_LEAD_STRIP = '([{\u201c\u2018\u201e\u201a\u2039\u300c\u300e\u300a\u3010\u301d"\'`\u00ab'
_TRAIL_STRIP = '.,;:?!)]}%\u201d\u2019\u203a\u300d\u300f\u300b\u3011\u301e"\u00bb'

def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text or "")

def capu_syllables(text: str) -> list[str]:
    """Âm tiết đầu vào: bỏ dấu câu biên (giữ dấu nội bộ như '-', số thập phân),
    giữ nguyên bề mặt (case) để featurize; model học từ dạng thường là chính."""
    out: list[str] = []
    for tok in nfc(text).split():
        while tok and tok[0] in _LEAD_STRIP:
            tok = tok[1:]
        while tok and tok[-1] in _TRAIL_STRIP:
            tok = tok[:-1]
        if tok and any(c.isalnum() for c in tok):
            out.append(tok)
    return out

def syllable_feats(syl: str) -> list[float]:
    low = syl.lower()
    return [
        1.0 if any(c.isdigit() for c in syl) else 0.0,
        1.0 if any(not c.isalnum() for c in low) else 0.0,
        1.0 if syl[:1].isupper() and syl[1:] == low[1:] else 0.0,
        1.0 if len(syl) > 1 and syl.isupper() else 0.0,
    ]

def hash_bucket(syl_lower: str, buckets: int) -> int:
    d = hashlib.blake2b(syl_lower.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(d, "little") % buckets

def apply_case(syl: str, case: str) -> str:
    if not syl:
        return syl
    if case == "capital":
        return syl.capitalize()
    if case == "upper":
        return syl.upper()
    if case == "capital_1":
        return syl[0] + syl[1:].capitalize()
    if case == "upper_-1":
        return syl[:-1].upper() + syl[-1]
    return syl.lower()

def restore_from_labels(syllables: list[str], punct_ids: list[int],
                        case_ids: list[int]) -> str:
    parts: list[str] = []
    for syl, p, c in zip(syllables, punct_ids, case_ids, strict=True):
        word = apply_case(syl.lower(), CASE_LABELS[c])
        mark = PUNCT_LABELS[p]
        parts.append(word + ("" if mark == "NONE" else mark))
    return " ".join(parts)

class Vocab:
    def __init__(self, syll: dict[str, int], chars: dict[str, int],
                 hash_buckets: int = 4096, max_chars: int = MAX_CHARS):
        self.syll = syll
        self.chars = chars
        self.hash_buckets = hash_buckets
        self.max_chars = max_chars
        self.syll_offset = 1 + len(syll)
        self.emb_size = self.syll_offset + hash_buckets
        self._cache: dict[str, tuple[int, list[int], list[float]]] = {}

    def encode_one(self, syl: str) -> tuple[int, list[int], list[float]]:
        """(syll_id, char_ids, feats) của một âm tiết; cache vì âm tiết lặp rất nhiều
        (giảm thời gian featurize ~3x, kết quả y hệt)."""
        hit = self._cache.get(syl)
        if hit is None:
            low = nfc(syl).lower()
            hit = (self.syll_id(syl), [self.chars.get(ch, 0) for ch in low[:self.max_chars]],
                   syllable_feats(syl))
            if len(self._cache) >= 200_000:  # chặn bộ nhớ với input bất thường
                self._cache.clear()
            self._cache[syl] = hit
        return hit

    def syll_id(self, syl: str) -> int:
        low = nfc(syl).lower()
        i = self.syll.get(low)
        return i if i is not None else self.syll_offset + hash_bucket(low, self.hash_buckets)

    def to_dict(self) -> dict:
        return {"syll": self.syll, "chars": self.chars,
                "hash_buckets": self.hash_buckets, "max_chars": self.max_chars}

    @classmethod
    def from_dict(cls, d: dict) -> "Vocab":
        return cls(d["syll"], d["chars"], int(d.get("hash_buckets", 4096)),
                   int(d.get("max_chars", MAX_CHARS)))

    def save(self, path: str | Path) -> None:
        import json
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(self.to_dict(), ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Vocab":
        import json
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            return cls.from_dict(data)
        except (OSError, ValueError, KeyError, TypeError) as e:
            raise OSError(f"Failed to load vocab from {path}: {e}") from e

def encode_batch(seqs: list[list[str]], vocab: Vocab):
    import numpy as np
    B = max(1, len(seqs))
    T = max(1, max((len(s) for s in seqs), default=0))
    C = vocab.max_chars
    syll_ids = np.zeros((B, T), dtype=np.int64)
    char_ids = np.zeros((B, T, C), dtype=np.int64)
    char_mask = np.zeros((B, T, C), dtype=np.float32)
    feats = np.zeros((B, T, FEAT_DIM), dtype=np.float32)
    mask = np.zeros((B, T, 1), dtype=np.float32)
    for b, seq in enumerate(seqs):
        for t, syl in enumerate(seq):
            sid, cids, ft = vocab.encode_one(syl)
            syll_ids[b, t] = sid
            feats[b, t] = ft
            mask[b, t, 0] = 1.0
            n = len(cids)
            char_ids[b, t, :n] = cids
            char_mask[b, t, :n] = 1.0
    return syll_ids, char_ids, char_mask, feats, mask


# --- Protected spans & syllable spans (span-preserving inference) ---


@dataclass
class SylSpan:
    core: str
    core_start: int
    core_end: int
    token_start: int
    token_end: int
    verbatim: bool = False  # số/ngày/giờ/phiên bản/đường dẫn: vào model làm ngữ cảnh, không đổi case


_CODE_FENCE_RE = re.compile(r"```.*?```", re.S)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_URL_RE = re.compile(r'https?://[^\s<>"\']+|www\.[^\s<>"\']+')
_EMAIL_RE = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_QUOTED_RE = re.compile(r'"[^"\n]+"')  # chỉ được bảo vệ khi là literal, xem _is_literal_quote
_PROTECTED_RES = [_CODE_FENCE_RE, _INLINE_CODE_RE, _URL_RE, _EMAIL_RE, _QUOTED_RE]
_NUMBERISH_RE = re.compile(
    r"(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
    r"|\d{1,2}:\d{2}(?::\d{2})?"
    r"|v?\d+\.\d+\.\d+(?:[-+][\w.-]+)?"
    r"|[+-]?(?:\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)(?:%|đ|₫)?)",
    re.I,
)
_PATH_TOKEN_RE = re.compile(
    r"^(?:~/|/|\./|\.\./)?(?:[\w.-]+/)+[\w.-]+\.\w{1,6}$"
    r"|^(?:~/|/)(?:[\w.-]+/)*[\w.-]+$"
)


def _is_literal_quote(text: str, a: int, b: int) -> bool:
    """Nháy thẳng text[a:b] là literal (JSON, code, lệnh) khi nội dung toàn ASCII hoặc đứng sát
    { } [ ] = hay '":'; còn lại là lời văn, vào model như nháy cong."""
    if text[a:b].isascii():
        return True
    while a and text[a - 1].isspace():
        a -= 1
    while text[b:b + 1].isspace():
        b += 1
    return text.endswith((*"{}[]=", '":'), 0, a) or text.startswith(tuple("{}[]=:"), b)


def split_protected_spans(text: str) -> list[tuple[int, int]]:
    """Các span (start,end) phải giữ nguyên văn: code fence/inline, URL, email, literal trong nháy."""
    found: list[tuple[int, int, int]] = []
    for prio, rx in enumerate(_PROTECTED_RES):
        for m in rx.finditer(text):
            if rx is not _QUOTED_RE or _is_literal_quote(text, m.start(), m.end()):
                found.append((m.start(), m.end(), prio))
    found.sort(key=lambda x: (x[0], x[2]))
    accepted: list[tuple[int, int]] = []
    occupied_end = -1
    for a, b, _prio in found:
        if a >= occupied_end:
            accepted.append((a, b))
            occupied_end = b
    return accepted


def syllable_spans(text: str, protected: list[tuple[int, int]]) -> list[SylSpan]:
    """Âm tiết có span trong text gốc; bỏ qua protected spans (danh sách đã sắp xếp của
    split_protected_spans), token dính liền protected span kết thúc ngay trước nó. Số liệu và token
    dạng đường dẫn VẪN vào model (verbatim=True: giữ nguyên chữ, chỉ nhận dấu câu
    sau nó) — bỏ chúng khỏi input từng làm model đặt dấu sai chỗ ("năm, 1945")."""
    out: list[SylSpan] = []
    k = 0  # protected span đầu tiên kết thúc sau vị trí đang xét
    for m in re.finditer(r"\S+", text):
        a, b = m.start(), m.end()
        i = a
        while i < b and text[i] in _LEAD_STRIP:
            i += 1
        while k < len(protected) and protected[k][1] <= i:
            k += 1
        if k < len(protected):
            if protected[k][0] <= i:  # theo đầu core: "(https://x.com)" cũng được bảo vệ
                continue
            b = min(b, protected[k][0])  # "link:https://x.com" -> token "link:"
        j = b
        while j > i and text[j - 1] in _TRAIL_STRIP:
            j -= 1
        if j <= i:
            continue
        core = text[i:j]
        if not any(c.isalnum() for c in core):
            continue  # token dấu câu độc lập (— …): giữ nguyên văn khi reconstruct
        verbatim = bool(_NUMBERISH_RE.fullmatch(core) or _PATH_TOKEN_RE.fullmatch(core))
        out.append(SylSpan(core=core, core_start=i, core_end=j, token_start=a, token_end=b,
                           verbatim=verbatim))
    return out


def apply_span_edits(text: str, spans: list[SylSpan], new_cores: list[str],
                     punct_chars: list[str]) -> str:
    """Áp edits vào text gốc: thay core, chèn dấu câu SAU ký tự đóng của token
    ("2%." , "(bạn)." chứ không "2.%"); mọi thứ khác sao chép nguyên văn.
    Caller chỉ chèn khi token chưa có dấu câu sẵn nên phần đuôi chỉ gồm ký tự đóng."""
    parts: list[str] = []
    pos = 0
    for span, new_core, punct in zip(spans, new_cores, punct_chars, strict=True):
        parts.append(text[pos:span.core_start])
        parts.append(new_core)
        pos = span.core_end
        if punct:
            parts.append(text[span.core_end:span.token_end])
            parts.append(punct)
            pos = span.token_end
    parts.append(text[pos:])
    return "".join(parts)


# --- Cửa sổ suy luận + hậu xử lý nhãn (một nguồn cho infer/eval/train) ---

WINDOW = 512   # âm tiết tối đa mỗi lượt session.run
CONTEXT = 128  # ngữ cảnh giữ mỗi phía khi ghép cửa sổ (≥ trường nhìn TCN ±127)
TERMINAL_IDS = frozenset(PUNCT_LABELS.index(p) for p in ".?!")


def window_plan(n: int, window: int = WINDOW, context: int = CONTEXT) -> list[tuple[int, int, int, int]]:
    """[(start, end, lo, hi)]: chạy model trên [start, end), giữ nhãn local [lo, hi).

    Phần giữ nối liền phủ đúng [0, n); mỗi nhãn giữ có ≥context âm tiết ngữ
    cảnh mỗi phía (trừ mép văn bản) nên kết quả bằng một lượt chạy toàn chuỗi.
    """
    if n <= window:
        return [(0, n, 0, n)]
    step = window - 2 * context
    plan, s = [], 0
    while True:
        e = min(s + window, n)
        lo = 0 if s == 0 else context
        if e == n:
            plan.append((s, e, lo, e - s))
            return plan
        plan.append((s, e, lo, window - context))
        s += step


# Input that already carries punctuation: insert a mark only when its logit beats NONE by
# this margin (human-written text keeps its own punctuation; restore(restore(x)) == restore(x)).
PUNCTUATED_MIN_MARGIN = 2.5
# Line that is punctuated and already has deliberate capitals: change the case of a word only when
# the new case beats the present one by this margin.
CASED_MIN_MARGIN = 3.0
# Text of several lines: headings and list items stand between sentences, so a mark at the end of a
# line must beat NONE by this margin more. A single line is not affected.
LINE_END_NONE_BIAS = 1.75


def predict_windows(run, syllables: list[str], min_margin: float = 0.0,
                    case_now: list[int] | None = None, end_bias: float = 0.0) -> tuple[list[int], list[int]]:
    """run(chunk) -> (punct_logits [T,6], case_logits [T,5]) của một chuỗi; ghép theo window_plan.
    min_margin > 0: nhãn dấu khác NONE chỉ giữ khi logit vượt NONE ít nhất min_margin.
    case_now: id kiểu chữ đang có (-1 = không rõ), chỉ đổi khi logit vượt nó ít nhất CASED_MIN_MARGIN."""
    p_out: list[int] = []
    c_out: list[int] = []
    if not syllables:
        return p_out, c_out
    for s, e, lo, hi in window_plan(len(syllables)):
        p, c = run(syllables[s:e])
        p, c = p[lo:hi], c[lo:hi]
        if end_bias and e == len(syllables):
            p = p.copy()
            p[-1, 0] += end_bias
        arg = p.argmax(-1)
        if min_margin > 0:
            arg = arg * ((p.max(-1) - p[:, 0]) >= min_margin)
        p_out += arg.tolist()
        for k, new in enumerate(c.argmax(-1).tolist(), s + lo):
            now = case_now[k] if case_now else -1
            c_out.append(now if now >= 0 and c[k - s - lo, new] - c[k - s - lo, now] < CASED_MIN_MARGIN else new)
    return p_out, c_out


def sentence_case(punct_ids: list[int], case_ids: list[int]) -> list[int]:
    """Hậu xử lý chuẩn trên nhãn: âm tiết đầu và sau . ? ! mà model
    để lower -> capital. Model học case "nội tại" (chữ đầu câu không phải tên
    riêng được gán lower), nên quy tắc này là phần bắt buộc của contract."""
    out = list(case_ids)
    for i, c in enumerate(out):
        if c == 0 and (i == 0 or punct_ids[i - 1] in TERMINAL_IDS):
            out[i] = 1
    return out
