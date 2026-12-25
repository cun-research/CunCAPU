"""cuncapu CLI (optional Python convenience; the ONNX model works without it)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .features import nfc
from .infer import Restorer

_BLOCK_CHARS = 100_000


def _blocks(lines: list[str]):
    """Big input in pieces that end at an empty line outside fenced code (without one: at 5 times the size)."""
    # shortcut: a piece alone decides whether the text has several lines and marks; matters only for a last piece
    # of one line, pass both to restore() if that ever shows.
    start = size = 0
    fenced = False
    for i, line in enumerate(lines, 1):
        size += len(line)
        fenced ^= line.lstrip().startswith("```")
        if size >= _BLOCK_CHARS and (not line and not fenced or size >= 5 * _BLOCK_CHARS):
            yield lines[start:i]
            start, size = i, 0
    if start < len(lines):
        yield lines[start:]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cuncapu",
                                 description="Vietnamese capitalization + punctuation restoration (CunCAPU ONNX)")
    ap.add_argument("--model-path", default=None)
    ap.add_argument("--model-dir", default=None)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--no-capitalize-first", action="store_true")
    ap.add_argument("--ensure-final-period", action="store_true")
    ap.add_argument("--join-lines", action=argparse.BooleanOptionalAction, default=None,
                    help="xuống dòng đơn = ngắt mềm (phụ đề/ASR): cả đoạn dùng chung ngữ cảnh; "
                         "--no-join-lines: mỗi dòng độc lập (mặc định: tự nhận biết)")
    ap.add_argument("--json", action="store_true", help="JSON [{syllable,punct,case}] mỗi dòng")
    ap.add_argument("--version", action="version", version=f"cuncapu {__version__}")
    ap.add_argument("files", nargs="*", help="file đầu vào (mặc định stdin); '-' = stdin")
    args = ap.parse_args(argv)
    try:
        r = Restorer(model_path=args.model_path, model_dir=args.model_dir,
                     threads=args.threads)
    except (FileNotFoundError, OSError) as e:
        print(f"cuncapu: {e}", file=sys.stderr)
        return 2
    texts: list[list[str]] = []
    try:
        for f in args.files or ["-"]:
            src = sys.stdin.read() if f == "-" else Path(f).read_text(encoding="utf-8")
            texts.append([line if line.strip() else "" for line in src.splitlines()])
    except (OSError, UnicodeDecodeError) as e:
        print(f"cuncapu: {e}", file=sys.stderr)
        return 2
    if args.json:
        out = [json.dumps([vars(t) for t in r.tag(line)], ensure_ascii=False) if line else ""
               for lines in texts for line in lines]
    else:
        out = [r.restore("\n".join(block), capitalize_first=not args.no_capitalize_first,
                         ensure_final_period=args.ensure_final_period, join_lines=args.join_lines)
               for lines in texts for block in _blocks(lines)]
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
