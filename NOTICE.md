# Attribution and licensing

## Code
The Python wrapper in `src/` is Apache-2.0 (see LICENSE), Copyright 2026
cun-research contributors.

## Model weights — CC BY-SA 4.0
See MODEL_LICENSE.md. Summary: `models/cun-capu.onnx` weights are CC BY-SA 4.0
with attribution to dragonSwing/vibert-capu (teacher, CC-BY-SA-4.0),
welcomyou/vibert-capu-onnx / nhannt201/vibert-capu-onnx (ONNX ports
consulted), and Vietnamese Wikipedia contributors (CC BY-SA gold text; the
text is not redistributed here). No teacher weights are included.

## What is NOT in this repository
Training/distillation code, datasets and teacher assets are not part of this
public distribution and are not needed for inference. Training
reproducibility from this repo alone is not claimed; runtime behavior is
fully specified by docs/ONNX_CONTRACT.md and tests/golden.json.
Safetensors are not distributed; ONNX is the canonical inference artifact.
