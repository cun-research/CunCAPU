# CunCAPU v1.3.0

CunCAPU puts punctuation marks and capital letters into Vietnamese text. v1.3.0 has new models, which now read the line breaks of a text, and a new program to run them: one library in Rust for Windows, Android, browsers and Python.

## What is new

- **The models read line breaks.** They decide for each line of a poem, a song, a dialogue, a list or a wrapped text if a sentence ends there. v1.2.0 guessed this with rules around the model. New training text with real line breaks was added for it. **A text of several lines can therefore give another result than in v1.2.0.** `join_lines=True` and `join_lines=False` still force one way.
- **Everything that runs the models is now one library in Rust.** New downloads: `cuncapu-1.3.0-windows-x64.zip` (`cuncapu.exe`, `cuncapu.dll`), `cuncapu-1.3.0-android-arm64.zip` (`libcuncapu.so` and a program for Termux or adb), `cuncapu.wasm` for browsers and Node.js, and Python wheels for Linux x86-64 and Windows x64. ONNX Runtime and NumPy are not needed any more. How to use each: `docs/INTEGRATION.md`.
- `max` was the FP32 copy of base. It is now a larger network with INT8 weights.
- The networks have a table for pairs of neighbouring syllables, which makes the files larger.
- The students learn from three encoders instead of two. The third started from [mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) (MIT) and is the only one that was taught with line breaks.
- The hand-written ports for Node.js, C#, Java and Rust are gone. The examples for these languages now call the library, so they always give the same text.

## Removed from the Python package

The option `providers`, the functions `capu_syllables` and `restore_from_labels`, and the modules `cuncapu.infer` and `cuncapu.features`. `Restorer`, `restore`, `restore_batch`, `tag` and the command `cuncapu` stay. A Python string with half of a surrogate pair now raises `UnicodeEncodeError`; earlier versions accepted it.

## Good to know

- The aim was the weakest kinds of text: poems, songs and dialogue. Some numbers on plain prose are slightly lower than in v1.2.0, and text that is broken into lines at arbitrary places loses the most with the default call; use `join_lines=True` when you know that the breaks mean nothing. All numbers: `docs/COMPARISON.md`.
- `max` is slightly better than `base` on web text, headings and dialogue, and about equal or slightly lower on other kinds, at a third of the speed. `base` is the right choice for most uses.
- The speed was measured on a processor with AVX-VNNI (Intel Core i5-14400F). On processors without it the INT8 models are about 2 to 3 times slower than in the tables, and `base` can be slower there than v1.2.0.

## Files

| File | Size | Quantization | Params | SHA-256 |
|---|---:|---|---:|---|
| `cun-capu.onnx` | 10.43 MB | int8-static-qdq | 10,244,643 | `cae5909f7febba8f…` |
| `cun-capu-lite.onnx` | 3.36 MB | int8-static-qdq | 3,248,899 | `c4c9b51a1527c52d…` |
| `cun-capu-max.onnx` | 19.20 MB | int8-static-qdq | 18,928,675 | `79c6ef6c63856159…` |

All files share the `vocab.json` of this release. Do not mix it with the `vocab.json` of another release.

## Compared with v1.2.0

The v1.2.0 and v1.3.0 columns were measured on the same machine with the same scorer, CPU, 1 thread. v1.2.0 was measured again for this comparison. A number that got worse is shown as it is.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| 6 essays, paragraphs (28): word acc / punctuation F1 | 0.941 / 0.711 | 0.935 / 0.691 | 0.925 / 0.628 | 0.926 / 0.644 | 0.939 / 0.704 | 0.938 / 0.698 |
| Wikipedia, held-out articles, paragraphs (300): word acc / punctuation F1 | 0.936 / 0.737 | 0.936 / 0.744 | 0.923 / 0.685 | 0.922 / 0.693 | 0.937 / 0.740 | 0.937 / 0.741 |
| web, FineWeb-2 test split, paragraphs (300): word acc / punctuation F1 | 0.937 / 0.707 | 0.935 / 0.705 | 0.925 / 0.645 | 0.923 / 0.647 | 0.937 / 0.704 | 0.937 / 0.713 |
| typed without diacritics: word acc / punctuation F1 | 0.923 / 0.655 | 0.921 / 0.654 | 0.905 / 0.569 | 0.904 / 0.570 | 0.923 / 0.653 | 0.922 / 0.659 |
| arbitrary line breaks, default call: word acc / punctuation F1 | 0.933 / 0.703 | 0.921 / 0.666 | 0.916 / 0.628 | 0.899 / 0.584 | 0.933 / 0.700 | 0.920 / 0.661 |
| 26 sets from other domains, mean: word acc / punctuation F1 | 0.913 / 0.629 | 0.914 / 0.645 | 0.902 / 0.577 | 0.902 / 0.600 | 0.913 / 0.628 | 0.915 / 0.646 |
| hard set: mean of the 18 kinds: word acc / punctuation F1 | 0.908 / 0.589 | 0.919 / 0.647 | 0.900 / 0.550 | 0.909 / 0.598 | 0.908 / 0.588 | 0.920 / 0.640 |
| hard set: poems: word acc / punctuation F1 | 0.801 / 0.200 | 0.885 / 0.520 | 0.792 / 0.214 | 0.874 / 0.475 | 0.802 / 0.202 | 0.884 / 0.511 |
| hard set: verses in the form of songs: word acc / punctuation F1 | 0.773 / 0.194 | 0.857 / 0.530 | 0.766 / 0.187 | 0.832 / 0.448 | 0.772 / 0.188 | 0.849 / 0.474 |
| hard set: dialogue, one speaker per line: word acc / punctuation F1 | 0.889 / 0.609 | 0.923 / 0.738 | 0.885 / 0.596 | 0.911 / 0.719 | 0.889 / 0.611 | 0.929 / 0.757 |
| hard set: questions with short answers: word acc / punctuation F1 | 0.857 / 0.427 | 0.846 / 0.473 | 0.853 / 0.420 | 0.843 / 0.482 | 0.857 / 0.417 | 0.860 / 0.487 |
| hard set: lists with their markers: word acc / punctuation F1 | 0.978 / 0.480 | 0.977 / 0.524 | 0.975 / 0.362 | 0.970 / 0.418 | 0.978 / 0.475 | 0.975 / 0.440 |
| hard set: headings with their text: word acc / punctuation F1 | 0.950 / 0.746 | 0.951 / 0.753 | 0.938 / 0.680 | 0.938 / 0.690 | 0.950 / 0.743 | 0.953 / 0.760 |
| hard set: short everyday sentences: word acc / punctuation F1 | 0.904 / 0.594 | 0.927 / 0.713 | 0.904 / 0.616 | 0.911 / 0.665 | 0.905 / 0.596 | 0.927 / 0.697 |
| headings: joint acc / share with nothing wrong | 0.911 / 0.706 | 0.890 / 0.608 | 0.888 / 0.626 | 0.866 / 0.517 | 0.910 / 0.709 | 0.894 / 0.631 |
| web text with `?` `!` `:`: F1 of `?` / `!` | 0.854 / 0.505 | 0.851 / 0.464 | 0.822 / 0.465 | 0.814 / 0.400 | 0.852 / 0.507 | 0.851 / 0.459 |
| file size (MB) | 7.25 | 10.43 | 2.30 | 3.36 | 28.27 | 19.20 |
| parameters | 7,070,763 | 10,244,643 | 2,191,867 | 3,248,899 | 7,070,763 | 18,928,675 |
| syllables per second | 33,912 | 47,511 | 79,662 | 149,750 | 11,905 | 17,451 |

257 of the 624 compared numbers are worse in v1.3.0 than in v1.2.0. The 15 largest changes:

- lite, file size (MB): 2.30, now 3.36
- base, file size (MB): 7.25, now 10.43
- base, headings: headings (no final mark), punctuation F1: 0.369, now 0.268
- max, headings: headings (no final mark), punctuation F1: 0.351, now 0.265
- base, hard sentences, set 4 (32), comma F1: 0.846, now 0.643
- base, wikipara: Wikipedia, held-out articles, paragraphs, exact: 0.085, now 0.066
- max, frozen3: hard sentences, set 3, exact: 0.523, now 0.409
- lite, webpara: web, FineWeb-2 test split, paragraphs, exact: 0.025, now 0.019
- lite, webheadings: web headings (no final mark), exact: 0.378, now 0.303
- base, frozen4: hard sentences, set 4, exact: 0.688, now 0.562
- lite, headings: Wikipedia headings (no final mark), exact: 0.626, now 0.517
- base, webheadings: web headings (no final mark), exact: 0.472, now 0.394
- max, webheadings: web headings (no final mark), exact: 0.473, now 0.405
- lite, `!`, F1: 0.465, now 0.400
- base, headings: Wikipedia headings (no final mark), exact: 0.706, now 0.608

The complete list: `docs/BENCHMARK.md`.

Tables with every test set: `docs/BENCHMARK.md` and `docs/COMPARISON.md`.

## Comparison with other models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 10.43 MB | 0.935 / 0.691 | 0.936 / 0.744 | 0.935 / 0.705 | 0.651 | 2.1 |
| **CunCAPU lite (INT8)** | 3.36 MB | 0.926 / 0.644 | 0.922 / 0.693 | 0.923 / 0.647 | 0.596 | 0.7 |
| **CunCAPU max (INT8)** | 19.20 MB | 0.938 / 0.698 | 0.937 / 0.741 | 0.937 / 0.713 | 0.652 | 5.8 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Cells: word acc / punctuation F1. Input is the reference text in lowercase without punctuation; same machine, same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of at most 128 words (512-subword limit).

Author: Nguyễn Trung Nhẫn (nhannt201), Cún Research. Commercial use is allowed; public use must be declared with the source. See LICENSE, MODEL_LICENSE.md and NOTICE.md.
