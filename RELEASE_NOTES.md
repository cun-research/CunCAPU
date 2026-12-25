# CunCAPU v1.2.0

CunCAPU restores punctuation and capital letters in Vietnamese text. It runs offline on a CPU. This version was made for the weak points of v1.1.0: headings, wrapped lines, codes with periods, colons, and text from domains that are not in the training data. The inputs and outputs of the ONNX models are the same as in v1.1.0.

## What is new

- All models were trained again, on 5.9 million rows (279 million syllables). They learn from the average of two fine-tuned encoders instead of one (starting points: dragonSwing/vibert-capu and dragonSwing/xlm-roberta-capu, both CC BY-SA 4.0).
- Most headings, list items and many unfinished sentences now keep their bare end. v1.1.0 put a period after nearly all of them.
- The price: about 5% of short complete sentences now come back without their period (v1.1.0 almost always wrote one), and poems get fewer marks at the line ends. If the input is always complete sentences, pass `ensure_final_period=True` (CLI: `--ensure-final-period`).
- New training text for `:` before lists and speech, for `?` and `!`, for chat, and for names cut to a letter as in court rulings (`Nguyễn Văn T`).
- Short sentences: during training the network saw other statistics on short inputs than in use. This is fixed, for training and for the released files.
- `restore()` detects lines that were wrapped in the middle of a sentence and reads them together. `join_lines=True` and `join_lines=False` still force one way (CLI: `--join-lines`, `--no-join-lines`). **This changes the default output for text of several lines, and such text takes longer (about a third longer for documents, 50% to 90% for many short lines).**
- The complete `restore()` is now also available for Node, Java, C# and Rust in `examples/`, not only the model call. All of them give the same output as Python on 16,086 test cases.

## License and author

- Author: Nguyễn Trung Nhẫn ([nhannt201](https://github.com/nhannt201)), Cún Research.
- The code license changed from Apache-2.0 to **Apache-2.0 with Attribution Condition**: commercial use is allowed, and public use must be declared with the name, the author and the link. The weights stay CC BY-SA 4.0. v1.1.0 and older keep their licenses.

## Correction for v1.1.0

- The documents of v1.1.0 said that no training row shared eight words in a row with a test set. That was wrong for the older sets, see `docs/BENCHMARK.md`. The affected test rows are now left out for all versions. The comparison below uses the cleaned sets.
- The macro-F1 of a set no longer counts marks that occur fewer than 20 times in it, and the last label of a row that was cut at 48 syllables is not counted.

## Files

| File | Size | Quantization | Params | SHA-256 |
|---|---:|---|---:|---|
| `cun-capu.onnx` | 7.25 MB | int8-static-qdq | 7,070,763 | `a300cbdc6aaac3bd…` |
| `cun-capu-lite.onnx` | 2.30 MB | int8-static-qdq | 2,191,867 | `20754a9d3bced0d3…` |
| `cun-capu-max.onnx` | 28.27 MB | fp32 | 7,070,763 | `4b6592f40007adf1…` |

All files share the `vocab.json` of this release. Do not mix it with the `vocab.json` of another release.

## Compared with v1.1.0

The v1.1.0 and v1.2.0 columns were measured on the same machine with the same scorer, CPU, 1 thread. v1.1.0 was measured again for this comparison. A number that got worse is shown as it is.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| 6 essays, paragraphs (28): word acc / punctuation F1 | 0.938 / 0.697 | 0.941 / 0.711 | 0.928 / 0.651 | 0.925 / 0.628 | 0.938 / 0.697 | 0.939 / 0.704 |
| Wikipedia, held-out articles, paragraphs (300): word acc / punctuation F1 | 0.935 / 0.726 | 0.936 / 0.737 | 0.921 / 0.672 | 0.923 / 0.685 | 0.935 / 0.727 | 0.937 / 0.740 |
| web, FineWeb-2 test split, paragraphs (300): word acc / punctuation F1 | 0.931 / 0.673 | 0.937 / 0.707 | 0.920 / 0.625 | 0.925 / 0.645 | 0.930 / 0.672 | 0.937 / 0.704 |
| typed without diacritics: word acc / punctuation F1 | 0.914 / 0.609 | 0.923 / 0.655 | 0.899 / 0.530 | 0.905 / 0.569 | 0.914 / 0.612 | 0.923 / 0.653 |
| arbitrary line breaks, default call: word acc / punctuation F1 | 0.788 / 0.334 | 0.933 / 0.703 | 0.779 / 0.302 | 0.916 / 0.628 | 0.788 / 0.333 | 0.933 / 0.700 |
| 26 sets from other domains, mean: word acc / punctuation F1 | 0.897 / 0.589 | 0.913 / 0.629 | 0.889 / 0.550 | 0.902 / 0.577 | 0.897 / 0.589 | 0.913 / 0.628 |
| headings: joint acc / share with nothing wrong | 0.766 / 0.018 | 0.911 / 0.706 | 0.759 / 0.000 | 0.888 / 0.626 | 0.766 / 0.020 | 0.910 / 0.709 |
| web text with `?` `!` `:`: F1 of `?` / `!` | 0.846 / 0.526 | 0.854 / 0.505 | 0.832 / 0.492 | 0.822 / 0.465 | 0.846 / 0.523 | 0.852 / 0.507 |
| file size (MB) | 7.25 | 7.25 | 2.30 | 2.30 | 28.27 | 28.27 |
| parameters | 7,070,763 | 7,070,763 | 2,191,867 | 2,191,867 | 7,070,763 | 7,070,763 |
| syllables per second | 36,108 | 36,019 | 80,863 | 78,283 | 12,492 | 12,540 |

97 of the 504 compared numbers are worse in v1.2.0 than in v1.1.0. The 15 largest changes:

- max, cold start (s): 0.08, now 0.11
- lite, verse: poems, punctuation F1: 0.357, now 0.236
- max, verse: poems, punctuation F1: 0.381, now 0.261
- base, verse: poems, punctuation F1: 0.379, now 0.261
- lite, hard sentences, set 1 (31), comma F1: 0.690, now 0.581
- lite, hard sentences, set 4 (32), comma F1: 0.667, now 0.593
- lite, gold: hand-written sentences, exact: 0.913, now 0.826
- max, tatoeba: short everyday sentences, punctuation F1: 0.945, now 0.861
- lite, web paragraph (ms): 1.2, now 1.3
- base, frozen4: hard sentences, set 4, exact: 0.750, now 0.688
- base, tatoeba: short everyday sentences, punctuation F1: 0.942, now 0.871
- base, short sentence, median (ms): 0.41, now 0.44
- lite, frozen: hard sentences, set 1, exact: 0.467, now 0.433
- lite, webheadings: web headings (no final mark), punctuation macro-F1: 0.690, now 0.644
- lite, hand-written sentences (25), punctuation F1: 0.941, now 0.880

The complete list: `docs/BENCHMARK.md`.

Tables with every test set: `docs/BENCHMARK.md` and `docs/COMPARISON.md`.

## Comparison with other models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.941 / 0.711 | 0.936 / 0.737 | 0.937 / 0.707 | 0.643 | 2.8 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.925 / 0.628 | 0.923 / 0.685 | 0.925 / 0.645 | 0.586 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.939 / 0.704 | 0.937 / 0.740 | 0.937 / 0.704 | 0.641 | 8.0 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Cells: word acc / punctuation F1. Input is the reference text in lowercase without punctuation; same machine, same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of at most 128 words (512-subword limit).

Author: Nguyễn Trung Nhẫn (nhannt201), Cún Research. Commercial use is allowed; public use must be declared with the source. See LICENSE, MODEL_LICENSE.md and NOTICE.md.
