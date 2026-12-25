# CunCAPU — Vietnamese NLP for Cún Research

Capitalization and punctuation restoration for Vietnamese, packaged as a compact ONNX model.

Version v1.2.0. What is new and how it compares with the previous version: [release notes](RELEASE_NOTES.md).

[Model on Hugging Face](https://huggingface.co/cun-research/CunCAPU) · [Tiếng Việt](README.vi.md)

## Cún Research

Cún Research builds small, offline-first Vietnamese NLP models: knowledge
distillation from strong teachers into lightweight students, ONNX as the
deployment format, and reproducible training pipelines.

## Project overview

A convolutional network (dilated TCN) with a syllable embedding, a small character CNN and two outputs: the mark after each syllable and its case. base: hidden 288, emb 160, 12 blocks, dilations 1–32; lite: hidden 128, emb 80, 10 blocks, dilations 1–32; max: hidden 288, emb 160, 12 blocks, dilations 1–32. All files share one vocabulary.

## Key features

- Small ONNX models in several sizes, no server required.
- Vietnamese-only preprocessing and protected-span handling.
- CPU inference with ONNX Runtime; optional Python/Node wrappers.

## Installation

```bash
pip install .
```

For non-Python runtimes, copy the `models/` directory and implement the ONNX
contract documented in `docs/ONNX_CONTRACT.md`.

## Quick start

```python
# CunCAPU
from cuncapu import Restorer
m = Restorer(model_dir="models")
print(m.restore("hà nội là thủ đô của việt nam"))
```

## Model download

| Model | File | Precision | Params | Size |
|---|---|---|---:|---:|
| base (recommended) | `cun-capu.onnx` | INT8 | 7,070,763 | 7.25 MB |
| lite | `cun-capu-lite.onnx` | INT8 | 2,191,867 | 2.30 MB |
| max | `cun-capu-max.onnx` | FP32 | 7,070,763 | 28.27 MB |

`max` holds the full-precision (FP32) weights of base. All files share one `vocab.json`.

- Hugging Face: https://huggingface.co/cun-research/CunCAPU

## Benchmark

| File | Size | Hand-written, exact | Held-out, joint acc | Wikipedia 1, joint acc | Wikipedia 2, joint acc |
|---|---:|---:|---:|---:|---:|
| `cun-capu.onnx` (INT8) | 7.25 MB | 0.92 | 0.9819 | 0.9335 | 0.9189 |
| `cun-capu-lite.onnx` (INT8) | 2.30 MB | 0.84 | 0.9776 | 0.9232 | 0.9087 |
| `cun-capu-max.onnx` (FP32) | 28.27 MB | 0.92 | 0.9819 | 0.9331 | 0.9194 |

Hand-written: 25 sentences. Held-out: unseen text labelled by viBERT-CAPU. Wikipedia: real text that was not used for training. Joint acc counts a syllable when both its mark and its case are right.

viBERT-CAPU (BERT-based) is 16 to 63 times larger than base and 54 to 156 times slower on a CPU. Comma F1 on web paragraphs: base 0.643, max 0.641, viBERT-CAPU 0.631. lite is 3.2 times smaller and 2.2 times faster than base.

### v1.2.0 compared with v1.1.0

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

97 of the 504 compared numbers are worse in v1.2.0 than in v1.1.0. The 5 largest changes:

- max, cold start (s): 0.08, now 0.11
- lite, verse: poems, punctuation F1: 0.357, now 0.236
- max, verse: poems, punctuation F1: 0.381, now 0.261
- base, verse: poems, punctuation F1: 0.379, now 0.261
- lite, hard sentences, set 1 (31), comma F1: 0.690, now 0.581

The complete list: `docs/BENCHMARK.md`.

Every test set and model: `docs/BENCHMARK.md` and `docs/COMPARISON.md`.

## Comparison with other models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.941 / 0.711 | 0.936 / 0.737 | 0.937 / 0.707 | 0.643 | 2.8 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.925 / 0.628 | 0.923 / 0.685 | 0.925 / 0.645 | 0.586 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.939 / 0.704 | 0.937 / 0.740 | 0.937 / 0.704 | 0.641 | 8.0 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Cells: word acc / punctuation F1. Input is the reference text in lowercase without punctuation; same machine, same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of at most 128 words (512-subword limit).

Conditions: same hardware, same input and scorer, held-out test sets only.

## Performance and size

| Model | Cold start | Short sentence (median) | Paragraphs | Peak RAM |
|---|---:|---:|---:|---:|
| base | 0.08 s | 0.44 ms | 36,019 syllables/s | 89 MB |
| lite | 0.05 s | 0.24 ms | 78,283 syllables/s | 75 MB |
| max | 0.11 s | 1.36 ms | 12,540 syllables/s | 133 MB |

Complete `restore()` call, CPU, 1 thread.

## Training and reproducibility

The models are trained by distillation from two encoders that were fine-tuned for this task; the student learns from the average of both. The starting points were the CC-BY-SA-4.0 checkpoints [dragonSwing/vibert-capu](https://huggingface.co/dragonSwing/vibert-capu) and [dragonSwing/xlm-roberta-capu](https://huggingface.co/dragonSwing/xlm-roberta-capu). The encoders are not part of this release.

Training text: Vietnamese Wikipedia (CC BY-SA), FineWeb-2 Vietnamese web text (ODC-By) and a small share of synthetic chat and question text generated with Apache-2.0 language models. The text itself is not in this release.

The
test sets are fixed. Training rows that share eight words in a row with a test set are removed. **Correction:** the v1.1.0 documents said this too, but it was not true for all sets: part of the older test rows shared eight words with v1.1.0 training text (78% of `long`, 46% of `silver`, 11 of 35 essay paragraphs, 19% of `wiki2`, at most 8% of each other set). Those test rows are now left out for every version, so the v1.1.0 numbers here differ a little from the ones published with v1.1.0.

## Project structure

```
models/            ONNX artifacts + vocab + manifest
src/               optional Python SDK
tests/             conformance and smoke tests
docs/              ONNX contract, model card notes
```

## Known limitations

- Commas are the hardest mark on long text: F1 of base is 0.64 to 0.70. Human writers disagree on many commas too.
- `:` `?` `!` are harder than the period. F1 of base on web text that has them: `:` 0.63, `?` 0.85, `!` 0.50.
- There is no own label for `;` and `…`: the model writes `,` where a `;` would be, and keeps a `;` or `…` that is already there.
- Text typed without diacritics loses many cues: punctuation F1 0.65, with diacritics 0.72.
- By default the code detects lines that were wrapped in the middle of a sentence (subtitles, speech recognition, wrapped text) and reads them together. If you know the layout, pass `join_lines=True` or `False`: the detection can be wrong on lists and poems without marks.
- A short single line can be a heading, so about 5% of short complete sentences come back without their period. If the input is always complete sentences, pass `ensure_final_period=True`.
- Confidence scores are not calibrated. CDATA and HTML are not protected.

## Roadmap

- Better class-specific confidence calibration.
- More paragraph-level distillation and long-input benchmarks.
- Further compression without quality regression.

## License

Author: **Nguyễn Trung Nhẫn** ([nhannt201](https://github.com/nhannt201), Cún Research).

Use is free of charge, also for commercial purposes. If others can see or use what you make with CunCAPU (a product, service, repository, model, dataset or paper), you must declare it: name CunCAPU, its author and the link, and say whether you changed it. One line is enough:

> This product uses CunCAPU by Nguyễn Trung Nhẫn (Cún Research),
> https://github.com/cun-research/CunCAPU

- Code: Apache License 2.0 with Attribution Condition, see `LICENSE`. The declaration is a condition of this license.
- Weights: CC BY-SA 4.0, the license of the teachers, see `MODEL_LICENSE.md`. If you share the weights or a model made from them, credit the author, say what you changed and keep the license.
- Versions up to 1.1.0 keep the licenses that came with them. Work of others: `NOTICE.md`.

## Citation

Please cite CunCAPU and the two models its teachers started from. `CITATION.cff` holds the same data for GitHub and reference managers.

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
```

Benchmark datasets (not redistributed here; attribute them in your own work):
UD Vietnamese-VTB and UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022), Vietnamese Wikipedia (CC BY-SA 4.0) and FineWeb-2 (ODC-By, <https://huggingface.co/datasets/HuggingFaceFW/fineweb-2>).

## Links

- GitHub: https://github.com/cun-research/CunCAPU
- Hugging Face: https://huggingface.co/cun-research/CunCAPU
