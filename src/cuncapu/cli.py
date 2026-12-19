"""cuncapu CLI (optional Python convenience; the ONNX model works without it)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .features import nfc
from .infer import Restorer


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cuncapu",
                                 description="Vietnamese capitalization + punctuation restoration (CunCAPU ONNX)")
    ap.add_argument("--model-path", default=None)
    ap.add_argument("--model-dir", default=None)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--no-capitalize-first", action="store_true")
    ap.add_argument("--ensure-final-period", action="store_true")
    ap.add_argument("--join-lines", action="store_true",
                    help="xuống dòng đơn = ngắt mềm (phụ đề/ASR): cả đoạn dùng chung ngữ cảnh")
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
    lines: list[str] = []
    try:
        for f in args.files or ["-"]:
            src = sys.stdin.read() if f == "-" else Path(f).read_text(encoding="utf-8")
            lines.extend(src.splitlines())
    except (OSError, UnicodeDecodeError) as e:
        print(f"cuncapu: {e}", file=sys.stderr)
        return 2
    if args.join_lines and not args.json:
        text = "\n".join(lines)
        out = [r.restore(text, capitalize_first=not args.no_capitalize_first,
                         ensure_final_period=args.ensure_final_period, join_lines=True)] if text else []
    else:
        out = []
        for line in lines:
            if not line.strip():
                out.append("")
                continue
            if args.json:
                out.append(json.dumps([vars(t) for t in r.tag(line)], ensure_ascii=False))
            else:
                out.append(r.restore(line, capitalize_first=not args.no_capitalize_first,
                                     ensure_final_period=args.ensure_final_period))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
