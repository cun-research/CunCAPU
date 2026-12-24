# CunCAPU v1.1.0

CunCAPU restores punctuation and capital letters in Vietnamese text. It runs offline on a CPU. This version has newly trained models and fixes in the Python wrapper. The inputs and outputs of the ONNX models are the same as in v1.0.0.

## What is new

- All models were trained again. They are deeper than before (base has 12 blocks) and learn from an encoder that was fine-tuned for this task, starting from the CC-BY-SA-4.0 checkpoint dragonSwing/vibert-capu. The training text is Vietnamese Wikipedia, FineWeb-2 web text and a small share of synthetic chat and question text.
- Words with capitals inside, such as `iPhone`, `YouTube` and `mRNA`, keep their spelling. A unit after a number, such as `50kg`, gets no capital at the start of a sentence.
- Words in straight double quotes now get capitals like words in curly quotes. JSON, commands and other plain ASCII text in quotes stay as they are.
- Text that already has punctuation and capitals is changed less: a mark is added or a capital changed only when the model is clearly sure.
- A mark that stands alone after a space (`đẹp .`) counts as punctuation, so no second mark is added.
- No mark is added before an opening bracket or a dash, or between a word and a URL that touches it.

## Files

| File | Size | Quantization | Params | SHA-256 |
|---|---:|---|---:|---|
| `cun-capu.onnx` | 7.25 MB | int8-static-qdq | 7,070,763 | `c98db12e22b62943…` |
| `cun-capu-lite.onnx` | 2.30 MB | int8-static-qdq | 2,191,867 | `24d911b615a097ad…` |
| `cun-capu-max.onnx` | 28.27 MB | fp32 | 7,070,763 | `065c76ba75a0cf7a…` |

All files share the `vocab.json` of this release. Do not mix it with the `vocab.json` of another release.

## Compared with v1.0.0

The v1.0.0 and v1.1.0 columns were measured on the same machine with the same scorer, CPU, 1 thread. v1.0.0 was measured again for this comparison. A number that got worse is shown as it is.

| Test set | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| 6 essays, paragraphs (28): word acc / punctuation F1 | 0.914 / 0.542 | 0.936 / 0.700 | 0.907 / 0.511 | 0.922 / 0.627 | 0.914 / 0.535 | 0.935 / 0.698 |
| Wikipedia, held-out articles, paragraphs (300): word acc / punctuation F1 | 0.920 / 0.659 | 0.934 / 0.727 | 0.914 / 0.638 | 0.920 / 0.672 | 0.921 / 0.660 | 0.935 / 0.728 |
| web, FineWeb-2 test split, paragraphs (300): word acc / punctuation F1 | 0.910 / 0.548 | 0.932 / 0.677 | 0.907 / 0.537 | 0.923 / 0.634 | 0.911 / 0.556 | 0.932 / 0.675 |
| typed without diacritics: word acc / punctuation F1 | 0.886 / 0.408 | 0.914 / 0.610 | 0.885 / 0.415 | 0.898 / 0.528 | 0.886 / 0.405 | 0.914 / 0.612 |
| web text with `?` `!` `:`: F1 of `?` / `!` | 0.635 / 0.329 | 0.846 / 0.526 | 0.563 / 0.363 | 0.832 / 0.492 | 0.638 / 0.331 | 0.846 / 0.523 |
| file size (MB) | 6.11 | 7.25 | 2.25 | 2.30 | 23.86 | 28.27 |
| parameters | 5,958,955 | 7,070,763 | 2,154,235 | 2,191,867 | 5,958,955 | 7,070,763 |
| syllables per second | 29,332 | 35,533 | 57,656 | 80,819 | 13,781 | 11,939 |

52 of the 315 compared numbers are worse in v1.1.0 than in v1.0.0. The 15 largest changes:

- max, cold start (s): 0.09, now 0.16
- max, short sentence, median (ms): 1.06, now 1.51
- base, cold start (s): 0.08, now 0.11
- lite, long: paragraphs labelled by viBERT-CAPU, exact: 0.402, now 0.275
- max, long: paragraphs labelled by viBERT-CAPU, exact: 0.417, now 0.304
- lite, cold start (s): 0.07, now 0.09
- base, long: paragraphs labelled by viBERT-CAPU, exact: 0.412, now 0.306
- max, wiki2: Wikipedia sentences, set 2, exact: 0.330, now 0.265
- base, wiki2: Wikipedia sentences, set 2, exact: 0.331, now 0.267
- base, file size (MB): 6.11, now 7.25
- max, file size (MB): 23.86, now 28.27
- lite, wiki: Wikipedia sentences, set 1, punctuation macro-F1: 0.578, now 0.472
- max, web paragraph (ms): 7.4, now 8.5
- lite, wiki2: Wikipedia sentences, set 2, exact: 0.276, now 0.235
- max, syllables per second: 13,781, now 11,939

The complete list: `docs/BENCHMARK.md`.

Tables with every test set: `docs/BENCHMARK.md` and `docs/COMPARISON.md`.

## Comparison with other models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.936 / 0.700 | 0.934 / 0.727 | 0.932 / 0.677 | 0.625 | 2.9 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.922 / 0.627 | 0.920 / 0.672 | 0.923 / 0.634 | 0.572 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.935 / 0.698 | 0.935 / 0.728 | 0.932 / 0.675 | 0.623 | 8.5 |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 436.2 |

Cells: word acc / punctuation F1. Input is the reference text in lowercase without punctuation; same machine, same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of at most 128 words (512-subword limit).

License: see LICENSE, MODEL_LICENSE.md and NOTICE.md.
