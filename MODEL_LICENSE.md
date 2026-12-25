# Model license: CunCAPU weights (`models/*.onnx`, `models/vocab.json`)

Author: **Nguyễn Trung Nhẫn** ([nhannt201](https://github.com/nhannt201)), Cún Research.

The model weights are licensed under the Creative Commons
Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0):
https://creativecommons.org/licenses/by-sa/4.0/

Two of the teachers have this license, so the weights must have it too, without
extra conditions. The **code** in `rust/`, `src/` and `examples/` is under the Apache
License 2.0 with Attribution Condition (see LICENSE).

## What you must do when you share the weights

Commercial use is allowed. When you share the weights, or a model made from
them, CC BY-SA 4.0 requires that you credit the author, link to the source
and the license, say what you changed, and keep the same license. Please use
this line:

> CunCAPU by Nguyễn Trung Nhẫn (Cún Research),
> https://github.com/cun-research/CunCAPU, CC BY-SA 4.0

If you use the weights in a product or service without sharing the files, we
ask you to show the same line there. If you also use the code of this
repository, LICENSE makes this declaration a condition.

## Attribution to others (CC BY-SA 4.0, section 3)

- Starting points of the first two teacher encoders, both CC BY-SA 4.0:
  **dragonSwing/vibert-capu**, https://huggingface.co/dragonSwing/vibert-capu,
  and **dragonSwing/xlm-roberta-capu**,
  https://huggingface.co/dragonSwing/xlm-roberta-capu. The second one is based
  on XLM-RoBERTa base by Meta AI (MIT).
- Starting point of the third teacher encoder: **jhu-clsp/mmBERT-base**,
  https://huggingface.co/jhu-clsp/mmBERT-base, by Marc Marone, Orion Weller and
  others, Johns Hopkins University (MIT).
- ONNX ports consulted during development:
  welcomyou/vibert-capu-onnx and nhannt201/vibert-capu-onnx (Hugging Face).
- Training text: Vietnamese Wikipedia contributors (CC BY-SA 4.0) and
  FineWeb-2 by Hugging Face (ODC-By 1.0),
  https://huggingface.co/datasets/HuggingFaceFW/fineweb-2. A small share is
  synthetic chat and question text generated with Apache-2.0 language models.
  None of this text is redistributed with the model.

## Changes made (CC BY-SA 4.0, section 3(a)(1)(B))

The weights are an independently implemented student model (syllable
embedding, character CNN, dilated TCN, a few million parameters) trained by
distillation: the three checkpoints above were fine-tuned for this task, and
the student learned from the mean of their outputs and from the
punctuation and capital letters of the training text. No teacher weights are
included in this repository.
