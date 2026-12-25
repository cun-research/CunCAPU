# CunCAPU: Vietnamese punctuation and capital letters

`hà nội là thủ đô của việt nam bạn đến đó chưa` → `Hà Nội là thủ đô của Việt Nam. Bạn đến đó chưa?`

Small models that put punctuation marks and capital letters back into Vietnamese text. They run offline on a CPU.

From v1.3.0 one library in Rust does all of the work: Windows program and DLL, Android library, WebAssembly for the
browser, and a Python package. It needs no ONNX Runtime, no NumPy and no network.

Version v1.3.0. What is new: [release notes](RELEASE_NOTES.md).

[Model on Hugging Face](https://huggingface.co/cun-research/CunCAPU) · [Tiếng Việt](README.vi.md) · [Use it on every platform](docs/INTEGRATION.md) · [Downloads](https://github.com/cun-research/CunCAPU/releases)

## Quick start

Windows, no Python (`cuncapu-<version>-windows-x64.zip` from the release):

```bat
chcp 65001
echo hà nội là thủ đô của việt nam | cuncapu.exe
cuncapu.exe in.txt > out.txt
```

Python 3.10 or newer, Linux x86-64 and Windows x64 (wheel from the release, models included):

```python
from cuncapu import Restorer

r = Restorer()
r.restore("hà nội là thủ đô của việt nam")      # 'Hà Nội là thủ đô của Việt Nam.'
r.restore_batch(texts)                          # on all of the processor
```

Android, browser, Node.js, C, C++, C#, Java, Rust: [docs/INTEGRATION.md](docs/INTEGRATION.md).

Give a text of several lines in one piece: the model reads the line breaks and decides if a sentence ends there.
Only marks and capital letters change. URLs, e-mail addresses and code are copied.

## Models

| Model | File | Precision | Params | Size |
|---|---|---|---:|---:|
| base (recommended) | `cun-capu.onnx` | INT8 | 10,244,643 | 10.43 MB |
| lite | `cun-capu-lite.onnx` | INT8 | 3,248,899 | 3.36 MB |
| max | `cun-capu-max.onnx` | INT8 | 18,928,675 | 19.20 MB |

`max` is a larger INT8 model, `lite` a smaller one. All files share one `vocab.json`.

The files are plain ONNX, so other runtimes can run them: [docs/ONNX_CONTRACT.md](docs/ONNX_CONTRACT.md).

**Moving from v1.2:** `restore()` and `restore_batch()` work as before. The option `providers`, the functions `capu_syllables` and
`restore_from_labels`, and the modules `cuncapu.infer` and `cuncapu.features` are gone. A text of several lines can give another result, because
the model now sees the line breaks.

## Results

| File | Size | Hand-written, exact | Held-out, joint acc | Wikipedia 1, joint acc | Wikipedia 2, joint acc |
|---|---:|---:|---:|---:|---:|
| `cun-capu.onnx` (INT8) | 10.43 MB | 0.88 | 0.9816 | 0.9329 | 0.9202 |
| `cun-capu-lite.onnx` (INT8) | 3.36 MB | 0.84 | 0.9772 | 0.9234 | 0.9078 |
| `cun-capu-max.onnx` (INT8) | 19.20 MB | 0.88 | 0.9815 | 0.9333 | 0.9216 |

Hand-written: 25 sentences. Held-out: unseen text labelled by viBERT-CAPU. Wikipedia: real text that was not used for training. Joint acc counts a syllable when both its mark and its case are right.

viBERT-CAPU (BERT-based) is 11 to 44 times larger than base and 72 to 208 times slower on a CPU. Comma F1 on web paragraphs: base 0.651, max 0.652, viBERT-CAPU 0.631. lite is 3.1 times smaller and 3.2 times faster than base.

### v1.3.0 compared with v1.2.0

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

257 of the 624 compared numbers are worse in v1.3.0 than in v1.2.0. The 5 largest changes:

- lite, file size (MB): 2.30, now 3.36
- base, file size (MB): 7.25, now 10.43
- base, headings: headings (no final mark), punctuation F1: 0.369, now 0.268
- max, headings: headings (no final mark), punctuation F1: 0.351, now 0.265
- base, hard sentences, set 4 (32), comma F1: 0.846, now 0.643

The complete list: `docs/BENCHMARK.md`.

Every test set and model: `docs/BENCHMARK.md` and `docs/COMPARISON.md`.

## Comparison with other models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 10.43 MB | 0.935 / 0.691 | 0.936 / 0.744 | 0.935 / 0.705 | 0.651 | 2.1 |
| **CunCAPU lite (INT8)** | 3.36 MB | 0.926 / 0.644 | 0.922 / 0.693 | 0.923 / 0.647 | 0.596 | 0.7 |
| **CunCAPU max (INT8)** | 19.20 MB | 0.938 / 0.698 | 0.937 / 0.741 | 0.937 / 0.713 | 0.652 | 5.8 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Cells: word acc / punctuation F1. Input is the reference text in lowercase without punctuation; same machine, same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of at most 128 words (512-subword limit).

## Speed and memory

| Model | Cold start | Short sentence (median) | Paragraphs | Peak RAM |
|---|---:|---:|---:|---:|
| base | 0.01 s | 0.23 ms | 47,511 syllables/s | 53 MB |
| lite | 0.01 s | 0.07 ms | 149,750 syllables/s | 38 MB |
| max | 0.03 s | 0.63 ms | 17,451 syllables/s | 69 MB |

Complete `restore()` call, CPU, 1 thread.

## How it was made

A convolutional network (dilated TCN) with a syllable embedding, a small character CNN and two outputs: the mark after each syllable and its case. base: hidden 288, emb 160, 12 blocks, dilations 1–32; lite: hidden 128, emb 80, 10 blocks, dilations 1–32; max: hidden 512, emb 160, 12 blocks, dilations 1–32. All files share one vocabulary.

The models are trained by distillation from three encoders that were fine-tuned for this task; the student learns from the mean of their outputs. The starting points were [dragonSwing/vibert-capu](https://huggingface.co/dragonSwing/vibert-capu) and [dragonSwing/xlm-roberta-capu](https://huggingface.co/dragonSwing/xlm-roberta-capu) (both CC-BY-SA-4.0) and [jhu-clsp/mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) (MIT). Only the third one was taught with line breaks: on poems, dialogues, lists, headings and wrapped text. The encoders are not part of this release.

Training text: Vietnamese Wikipedia (CC BY-SA), FineWeb-2 Vietnamese web text (ODC-By) and a small share of synthetic chat and question text generated with Apache-2.0 language models. The text itself is not in this release.

Training rows that share eight words in a row with a test set are removed.

## Known limits

- Commas are the hardest mark on long text: F1 of base is 0.65 to 0.70. Human writers disagree on many commas too.
- `:` `?` `!` are harder than the period. F1 of base on web text that has them: `:` 0.64, `?` 0.85, `!` 0.46.
- There is no own label for `;` and `…`: the model writes `,` where a `;` would be, and keeps a `;` or `…` that is already there.
- Text typed without diacritics loses many cues: punctuation F1 0.65, with diacritics 0.72.
- The model reads the line breaks and decides if a sentence ends there. Poems and songs are still the hardest: punctuation F1 0.52 and 0.53. If you know that lines were wrapped in the middle of a sentence, pass `join_lines=True`.
- A short single line can be a heading, so about 5% of short complete sentences come back without their period. If the input is always complete sentences, pass `ensure_final_period=True`.
- Confidence scores are not calibrated. CDATA and HTML are not protected.

## Folders

```
models/     the models, vocab.json, manifest.json
rust/       the library, the program, C header; rust/core runs the network
src/        the Python package, a thin layer over rust/
examples/   Python, web and Node.js, C#, Java
docs/       integration, ONNX contract, benchmark, comparison, model card
tests/      texts with the right output, tests of the Python package
```

## License

Author: **Nguyễn Trung Nhẫn** ([nhannt201](https://github.com/nhannt201), Cún Research).

Use is free of charge, also for commercial purposes. If others can see or use what you make with CunCAPU (a product, service, repository, model, dataset or paper), you must declare it: name CunCAPU, its author and the link, and say whether you changed it. One line is enough:

> This product uses CunCAPU by Nguyễn Trung Nhẫn (Cún Research),
> https://github.com/cun-research/CunCAPU

- Code: Apache License 2.0 with Attribution Condition, see `LICENSE`. The declaration is a condition of this license.
- Weights: CC BY-SA 4.0, the license of the teachers, see `MODEL_LICENSE.md`. If you share the weights or a model made from them, credit the author, say what you changed and keep the license.
- Versions up to 1.1.0 keep the licenses that came with them. Work of others: `NOTICE.md`.

## Citation

Please cite CunCAPU and the three models its teachers started from. `CITATION.cff` holds the same data for GitHub and reference managers.

```bibtex
@misc{cuncapu2026,
  title        = {CunCAPU: lightweight Vietnamese capitalization and punctuation restoration (ONNX)},
  author       = {Nguyễn, Trung Nhẫn and {Cún Research}},
  year         = {2026},
  howpublished = {GitHub: https://github.com/cun-research/CunCAPU; Hugging Face: https://huggingface.co/cun-research/CunCAPU}
}

@misc{vibertcapu,
  title        = {viBERT-CAPU: Vietnamese capitalization and punctuation model},
  author       = {dragonSwing},
  year         = {2026},
  howpublished = {Hugging Face: https://huggingface.co/dragonSwing/vibert-capu},
  note         = {CC-BY-SA-4.0 teacher}
}

@misc{xlmrcapu,
  title        = {XLM-RoBERTa-CAPU: Vietnamese capitalization and punctuation model},
  author       = {dragonSwing},
  howpublished = {Hugging Face: https://huggingface.co/dragonSwing/xlm-roberta-capu},
  note         = {CC-BY-SA-4.0 teacher}
}

@misc{marone2025mmbert,
  title         = {mmBERT: A Modern Multilingual Encoder with Annealed Language Learning},
  author        = {Marc Marone and Orion Weller and William Fleshman and Eugene Yang and Dawn Lawrie and Benjamin Van Durme},
  year          = {2025},
  eprint        = {2509.06888},
  archivePrefix = {arXiv},
  note          = {MIT, starting point of the third teacher}
}
```

Benchmark datasets (not redistributed here; attribute them in your own work):
UD Vietnamese-VTB and UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022), Vietnamese Wikipedia (CC BY-SA 4.0) and FineWeb-2 (ODC-By, <https://huggingface.co/datasets/HuggingFaceFW/fineweb-2>).

GitHub: https://github.com/cun-research/CunCAPU · Hugging Face: https://huggingface.co/cun-research/CunCAPU
