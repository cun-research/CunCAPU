# Model license — CunCAPU weights (`models/*.onnx`, `models/vocab.json`)

The distributed **model weights** are licensed under the Creative Commons
Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0):
https://creativecommons.org/licenses/by-sa/4.0/

This applies to the weights only. The inference wrapper **code** in `src/`
is Apache-2.0 (see LICENSE).

## Attribution (CC BY-SA 4.0 §3 requires it; also recorded in NOTICE.md)

- Starting point of the teacher encoder, CC-BY-SA-4.0:
  **dragonSwing/vibert-capu**, https://huggingface.co/dragonSwing/vibert-capu.
- ONNX ports consulted during development:
  welcomyou/vibert-capu-onnx and nhannt201/vibert-capu-onnx (Hugging Face).
- Training text: Vietnamese Wikipedia contributors (CC BY-SA 4.0) and
  FineWeb-2 by Hugging Face (ODC-By 1.0),
  https://huggingface.co/datasets/HuggingFaceFW/fineweb-2. A small share is
  synthetic chat and question text generated with an Apache-2.0 language
  model. None of this text is redistributed with the model.

## Changes made (CC BY-SA §3(a)(1)(B))

The weights are an independently implemented student model (syllable
embedding + character CNN + dilated TCN, a few million parameters) trained
by distillation: the checkpoint above was fine-tuned further for this task,
and the student learned from its outputs and from the punctuation and
capital letters of the training text. No teacher weights are included in this
repository.
If you redistribute these weights or an adaptation of them, license them
under CC BY-SA 4.0 (or a compatible license) with the attribution above.
