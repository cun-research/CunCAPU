# Attribution and licensing

## Code
The Python wrapper in `src/` is Apache-2.0 (see LICENSE), Copyright 2026
cun-research contributors.

## Model weights — CC BY-SA 4.0
See MODEL_LICENSE.md. Summary: all `models/*.onnx` weights are CC BY-SA 4.0.
They were trained by distillation from an encoder that was fine-tuned from
dragonSwing/vibert-capu (CC-BY-SA-4.0).
Training text: Vietnamese Wikipedia contributors (CC BY-SA 4.0), FineWeb-2
Vietnamese web text by Hugging Face (ODC-By 1.0) and a small share of
synthetic chat and question text generated with an Apache-2.0 language model.
ONNX ports consulted: welcomyou/vibert-capu-onnx and
nhannt201/vibert-capu-onnx. No teacher weights and no training text are
included.

## What is NOT in this repository
Training/distillation code, datasets and teacher assets are not part of this
public distribution and are not needed for inference. Training
reproducibility from this repo alone is not claimed; runtime behavior is
fully specified by docs/ONNX_CONTRACT.md and tests/golden.json.
Safetensors are not distributed; ONNX is the canonical inference artifact.
