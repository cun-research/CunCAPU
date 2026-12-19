# CunCAPU v1.0.0

First public release of CunCAPU: offline Vietnamese punctuation and capitalization restoration as small ONNX models (base INT8 6 MB, lite INT8 2 MB, FP32 `max`), CPU-only, no server.

## Files

| File | Size | Quantization | SHA-256 |
|---|---:|---|---|
| `cun-capu.onnx` | 6.11 MB | int8-static-qdq | `0327573076c4dfcd…` |
| `cun-capu-max.onnx` | 23.86 MB | fp32 | `4198c6aefe9dedf9…` |
| `cun-capu-lite.onnx` | 2.25 MB | int8-static-qdq | `6563b754f3d6f6b0…` |

## Features

- Long text: one pass up to 512 syllables, longer input uses windows with 128 syllables of context on each side.
- Sentence-initial capitals come from a rule after `. ? !`; the model only decides names and acronyms (no capital after a comma).
- Numbers, dates, paths, URLs, e-mails and code are kept verbatim.
- Robust to ALL CAPS, Title Case and no-diacritics input; `join_lines=True` for subtitles/ASR; already-punctuated text is mostly left as written.
- Static INT8: batched runs give the same labels as batch=1.

## Results on unseen text (real `restore()` calls)

| Test set | base INT8 | lite INT8 |
|---|---:|---:|
| 6 essays, paragraphs — word acc / punct F1 | 0.914 / 0.537 | 0.907 / 0.511 |
| Wikipedia, held-out articles (paragraphs) — word acc / punct F1 | 0.920 / 0.659 | 0.914 / 0.638 |
| **web, out-of-domain** (FineWeb-2 test split, paragraphs) — word acc / punct F1 | 0.910 / 0.549 | 0.907 / 0.537 |
| typed without diacritics — word acc / punct F1 | 0.886 / 0.408 | 0.885 / 0.415 |
| ALL CAPS — word acc / punct F1 | 0.912 / 0.580 | 0.908 / 0.570 |
| arbitrary line breaks, `join_lines=True` — word acc / punct F1 | 0.914 / 0.583 | 0.910 / 0.571 |
| Speed, syllables/s (1 thread) | 23,089 | 45,778 |

Full protocol and every suite: `docs/BENCHMARK.md`.

## Comparison with other Vietnamese punctuation / capitalization models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | **6.11 MB** | **0.914 / 0.537** | **0.920 / 0.659** | **0.910 / 0.549** | **0.458** | **4.0** |
| **CunCAPU lite (INT8)** | **2.25 MB** | **0.907 / 0.511** | **0.914 / 0.638** | **0.907 / 0.537** | **0.458** | **2.1** |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 130.1 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 374.9 |

Cells = word acc / punct F1. Input = the reference text lowercased with punctuation removed; same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of ≤128 words (512-subword limit).

License: see LICENSE / MODEL_LICENSE.md / NOTICE.md.
