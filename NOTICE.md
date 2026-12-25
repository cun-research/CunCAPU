# Attribution and licensing

CunCAPU. Copyright 2026 **Nguyễn Trung Nhẫn**
([nhannt201](https://github.com/nhannt201)), Cún Research.

## If you use CunCAPU

You may use it for any purpose, also commercially. If others can see or use
what you make with it, declare the use, for example with this line:

> This product uses CunCAPU by Nguyễn Trung Nhẫn (Cún Research),
> https://github.com/cun-research/CunCAPU

For the code this is a condition of the license, see LICENSE. For the weights
the terms of CC BY-SA 4.0 apply, see MODEL_LICENSE.md. For papers, use
CITATION.cff.

## Code: Apache-2.0 with Attribution Condition

The code in `rust/`, `src/` and `examples/` is under the terms in LICENSE.
The programs, wheels and the `.wasm` file contain Rust crates under the MIT,
BSD and Unicode licenses, listed in `rust/THIRD_PARTY.md`.

## Model weights: CC BY-SA 4.0

All `models/*.onnx` weights and `models/vocab.json` are CC BY-SA 4.0. They
were trained by distillation from three encoders that were fine-tuned from
dragonSwing/vibert-capu and dragonSwing/xlm-roberta-capu (both CC BY-SA 4.0)
and jhu-clsp/mmBERT-base (MIT).
Training text: Vietnamese Wikipedia contributors (CC BY-SA 4.0), FineWeb-2
Vietnamese web text by Hugging Face (ODC-By 1.0) and a small share of
synthetic chat and question text generated with Apache-2.0 language models.
ONNX ports consulted: welcomyou/vibert-capu-onnx and
nhannt201/vibert-capu-onnx. No teacher weights and no training text are
included.

## What is not in this repository

Training code, datasets and teacher assets are not part of this public
distribution and are not needed for inference. This repository does not claim
that training can be reproduced from it alone. Runtime behavior is fully
specified by docs/ONNX_CONTRACT.md and tests/golden.json. Safetensors are not
distributed; ONNX is the canonical inference artifact.
