# CunCAPU — Vietnamese NLP for Cún Research

Capitalization and punctuation restoration for Vietnamese, packaged as a compact ONNX model.

[Model on Hugging Face](https://huggingface.co/cun-research/CunCAPU) · [Tiếng Việt](README.vi.md)

## Cún Research

Cún Research builds small, offline-first Vietnamese NLP models: knowledge
distillation from strong teachers into lightweight students, ONNX as the
deployment format, and reproducible training pipelines.

## Project overview

Dilated-convolution TCN with two heads (punctuation, casing); knowledge distillation from viBERT-CAPU GECToR (CC-BY-SA-4.0) plus gold Wikipedia. Base: hidden 320, emb 160, 7 blocks (dilations 1–64). Lite: hidden 160, emb 80, 6 blocks (1–32), shared vocab.

## Key features

- Small ONNX artifacts (balanced + compact profiles), no server required.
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

| Artifact | File | Params | Size |
|---|---|---:|---:|
| Base INT8 (recommended) | `cun-capu.onnx` | 5,958,955 | 6.11 MB |
| Base FP32 (`max`) | `cun-capu-max.onnx` | 5,958,955 | 23.86 MB |
| Lite INT8 | `cun-capu-lite.onnx` | 2,154,235 | 2.25 MB |

`max` = full-precision (FP32) weights, `lite` = smaller profile, `nano` is reserved
for a future smallest tier. All artifacts share one `vocab.json`.
- Hugging Face: https://huggingface.co/cun-research/CunCAPU

## Benchmark

| Artifact | Size | Gold sentence-exact | Held-out punct+case acc | Wiki-gold punct+case acc | Wiki2 punct+case acc |
|---|---:|---:|---:|---:|---:|
| `cun-capu-max.onnx` (FP32) | 23.86 MB | 0.88 | 0.9798 | 0.9239 | 0.9186 |
| `cun-capu.onnx` (INT8) **(recommended)** | 6.11 MB | 0.88 | 0.9799 | 0.9237 | 0.9189 |
| `cun-capu-lite.onnx` (INT8) | 2.25 MB | 0.96 | 0.9776 | 0.9218 | 0.9105 |

Gold = 25 hand-written sentences; held-out = teacher-labelled unseen text;
wiki/wiki2 = real punctuated Vietnamese Wikipedia text held out. All shipped artifacts share
one `vocab.json` per release. Per-class metrics for every artifact: `models/manifest.json`.

CunCAPU is a distilled student, not a replacement for every teacher use case: it is ~20-75x smaller and ~100x faster on CPU. The lite profile is 2.7x smaller and ~2x faster than base with nearly the same accuracy.

### Results on unseen text (real `restore()` calls)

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

Conditions: same hardware, same input and scorer, held-out test sets only.

## Performance and size

| Artifact | Cold start | Warm p50 (short sentence) | Throughput | Long text | Peak RAM |
|---|---:|---:|---:|---:|---:|
| `cun-capu.onnx` (base INT8) | 0.10 s | 0.39 ms | 2,559 sent/s | 21,888 syll/s | 79 MB |
| `cun-capu-lite.onnx` (INT8) | 0.08 s | 0.24 ms | 4,249 sent/s | 47,241 syll/s | 77 MB |

Full `restore()` path (featurize + ONNX + text reconstruction), CPU, 1 thread.

## Training and reproducibility

Teacher: viBERT-CAPU GECToR ONNX (int4/fp32), not packaged in this release.

Training scripts, dataset manifests and evaluation commands live in the
research repository. Test sets are frozen and checked against training data
with `scripts/check_frozen_leak.py` before every candidate run.

## Project structure

```
models/            ONNX artifacts + vocab + manifest
src/               optional Python SDK
tests/             conformance and smoke tests
docs/              ONNX contract, model card notes
```

## Known limitations

No dedicated labels for `;` or `…` (mapped to `,` / kept verbatim); commas are the least certain mark on long unseen text; `!`/`?` in chatty text are under-predicted; CDATA/HTML are not protected spans; confidence is not calibrated.

## Roadmap

- Better class-specific confidence calibration.
- More paragraph-level distillation and long-input benchmarks.
- Further compression without quality regression.

## License

Weights: CC-BY-SA-4.0 (teacher attribution). Code: Apache-2.0. See LICENSE, NOTICE.md, MODEL_LICENSE.md.

## Citation

If you use CunCAPU, please cite it and the teacher it distils:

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
UD Vietnamese-VTB and UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022) and Vietnamese Wikipedia (CC BY-SA 4.0).

## Links

- GitHub: https://github.com/cun-research/CunCAPU
- Hugging Face: https://huggingface.co/cun-research/CunCAPU
