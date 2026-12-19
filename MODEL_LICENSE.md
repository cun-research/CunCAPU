# Model license — CunCAPU weights (`models/cun-capu.onnx`, `models/vocab.json`)

The distributed **model weights** are licensed under the Creative Commons
Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0):
https://creativecommons.org/licenses/by-sa/4.0/

This applies to the weights only. The inference wrapper **code** in `src/`
is Apache-2.0 (see LICENSE).

## Attribution (CC BY-SA 4.0 §3 requires it; also recorded in NOTICE.md)

- Teacher model: **dragonSwing/vibert-capu** (Hugging Face),
  https://huggingface.co/dragonSwing/vibert-capu — CC-BY-SA-4.0.
- ONNX ports consulted during development:
  welcomyou/vibert-capu-onnx and nhannt201/vibert-capu-onnx (Hugging Face).
- Gold training text: Vietnamese Wikipedia contributors (CC BY-SA 4.0);
  the text itself is not redistributed with this model.

## Changes made (CC BY-SA §3(a)(1)(B))

The weights are an independently implemented student model (syllable
embedding + character CNN + dilated TCN, a few million parameters) trained
during development with supervision derived from the teacher above and from
CC BY-SA gold text. No teacher weights are included in this repository.
If you redistribute these weights or an adaptation of them, license them
under CC BY-SA 4.0 (or a compatible license) with the attribution above.
