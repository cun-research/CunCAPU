# CunCAPU — Vietnamese NLP for Cún Research

Capitalization and punctuation restoration for Vietnamese, packaged as a compact ONNX model.

Version v1.1.0. What is new and how it compares with the previous version: [release notes](RELEASE_NOTES.md).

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
- Same ONNX contract used by Cún's tokenizer/display pipeline.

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
| `cun-capu.onnx` (INT8) | 7.25 MB | 0.96 | 0.9816 | 0.9305 | 0.9139 |
| `cun-capu-lite.onnx` (INT8) | 2.30 MB | 0.92 | 0.9781 | 0.9213 | 0.9054 |
| `cun-capu-max.onnx` (FP32) | 28.27 MB | 0.96 | 0.9819 | 0.9301 | 0.9144 |

Hand-written: 25 sentences. Held-out: unseen text labelled by viBERT-CAPU. Wikipedia: real text that was not used for training. Joint acc counts a syllable when both its mark and its case are right.

viBERT-CAPU (BERT-based) is 16 to 63 times larger than base and 52 to 150 times slower on a CPU. Comma F1 on web paragraphs: base 0.625, max 0.623, viBERT-CAPU 0.636. lite is 3.2 times smaller and 2.3 times faster than base.

### v1.1.0 compared with v1.0.0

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

52 of the 315 compared numbers are worse in v1.1.0 than in v1.0.0. The 5 largest changes:

- max, cold start (s): 0.09, now 0.16
- max, short sentence, median (ms): 1.06, now 1.51
- base, cold start (s): 0.08, now 0.11
- lite, long: paragraphs labelled by viBERT-CAPU, exact: 0.402, now 0.275
- max, long: paragraphs labelled by viBERT-CAPU, exact: 0.417, now 0.304

The complete list: `docs/BENCHMARK.md`.

Every test set and model: `docs/BENCHMARK.md` and `docs/COMPARISON.md`.

## Comparison with other models

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.936 / 0.700 | 0.934 / 0.727 | 0.932 / 0.677 | 0.625 | 2.9 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.922 / 0.627 | 0.920 / 0.672 | 0.923 / 0.634 | 0.572 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.935 / 0.698 | 0.935 / 0.728 | 0.932 / 0.675 | 0.623 | 8.5 |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 436.2 |

Cells: word acc / punctuation F1. Input is the reference text in lowercase without punctuation; same machine, same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of at most 128 words (512-subword limit).

Conditions: same hardware, same input and scorer, held-out test sets only.

## Performance and size

| Model | Cold start | Short sentence (median) | Paragraphs | Peak RAM |
|---|---:|---:|---:|---:|
| base | 0.11 s | 0.43 ms | 35,533 syllables/s | 88 MB |
| lite | 0.09 s | 0.23 ms | 80,819 syllables/s | 74 MB |
| max | 0.16 s | 1.51 ms | 11,939 syllables/s | 132 MB |

Complete `restore()` call, CPU, 1 thread.

## Training and reproducibility

The models are trained by distillation from an encoder that was fine-tuned for this task. The starting point was the CC-BY-SA-4.0 checkpoint [dragonSwing/vibert-capu](https://huggingface.co/dragonSwing/vibert-capu). The encoder is not part of this release.

Training text: Vietnamese Wikipedia (CC BY-SA), FineWeb-2 Vietnamese web text (ODC-By) and a small share of synthetic chat and question text generated with an Apache-2.0 language model. The text itself is not in this release.

Training code and evaluation commands live in the research repository. The
test sets are fixed. Training rows that share eight words in a row with a test set are removed. The set of web text with `?` `!` `:` was made later, so its rows that shared eight words in a row with a training row were removed from the test set instead.

## Project structure

```
models/            ONNX artifacts + vocab + manifest
src/               optional Python SDK
tests/             conformance and smoke tests
docs/              ONNX contract, model card notes
```

## Known limitations

- Commas are the hardest mark on long text: F1 of base is 0.62 to 0.71. Human writers disagree on many commas too.
- `:` `?` `!` are harder than the period. F1 of base on web text that has them: `:` 0.62, `?` 0.85, `!` 0.53.
- There is no own label for `;` and `…`: the model writes `,` where a `;` would be, and keeps a `;` or `…` that is already there.
- Text typed without diacritics loses many cues: punctuation F1 0.61, with diacritics 0.70.
- Every line is handled on its own by default. Wrapped text needs `join_lines=True`.
- Confidence scores are not calibrated. CDATA and HTML are not protected.

## Roadmap

- Better class-specific confidence calibration.
- More paragraph-level distillation and long-input benchmarks.
- Further compression without quality regression.

## License

Weights: CC-BY-SA-4.0 (teacher attribution). Code: Apache-2.0. See LICENSE, NOTICE.md, MODEL_LICENSE.md.

## Citation

If you use CunCAPU, please cite it and the model it was distilled from:

```bibtex
@misc{cuncapu2026,
  title        = {CunCAPU: lightweight Vietnamese capitalization and punctuation restoration (ONNX)},
  author       = {{C{\'u}n Research}},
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
```

Benchmark datasets (not redistributed here; attribute them in your own work):
UD Vietnamese-VTB and UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022), Vietnamese Wikipedia (CC BY-SA 4.0) and FineWeb-2 (ODC-By, <https://huggingface.co/datasets/HuggingFaceFW/fineweb-2>).

## Links

- GitHub: https://github.com/cun-research/CunCAPU
- Hugging Face: https://huggingface.co/cun-research/CunCAPU
