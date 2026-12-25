# CunCAPU model card

- **Author**: Nguyễn Trung Nhẫn ([nhannt201](https://github.com/nhannt201)), Cún Research.
- **License**: weights CC BY-SA 4.0, code Apache-2.0 with Attribution Condition.
  Commercial use is allowed; public use must name CunCAPU, its author and the
  link (LICENSE, MODEL_LICENSE.md, CITATION.cff).
- **Task**: Vietnamese capitalization + punctuation restoration from plain
  (lowercase, unpunctuated) text, ASR-style; already-punctuated text is
  preserved span-by-span (see modes below).
- **Language**: Vietnamese (NFC Unicode).
- **Format**: ONNX (opset 17), CPU. `cun-capu.onnx` (base, recommended),
  `cun-capu-lite.onnx` (smaller and faster) and `cun-capu-max.onnx` (larger).
  INT8 files are static QDQ, per channel, calibrated on held-out dev text.
  Precision, size, parameters and SHA-256 of each file: `manifest.json`.
- **Architecture**: syllable embedding (shared vocabulary + 4,096 hash
  buckets), character CNN (≤16 characters) and a stack of dilated
  convolutions, with a punctuation head (6 labels) and a case head (5 labels).
  Hidden size, blocks and dilations of each file: `network` in
  `manifest.json`. The case head predicts *intrinsic* case (names, acronyms).
  Sentence-initial capitals come from a rule after `. ? !`, so the rule never
  puts a capital after a comma. One ONNX pass covers ≤2,048 syllables; longer
  input uses windows of 2,048 with 128 syllables of context per side.
- **Restoration modes**: `restore` (full model edits + sentence caps),
  `preserve` (only fills lowercase syllables / missing punctuation; never
  lowers existing capitals), `stream` (preserve semantics, no mark on the
  last syllable, first syllable not capitalized unless asked). Protected
  spans (code fences/inline code, URLs, emails, literal straight quotes) are copied verbatim;
  number/date/path-shaped tokens are model context but never re-cased; existing sentence
  punctuation always wins over insertion. A post-reconstruction integrity
  check falls back to the untouched input rather than returning corrupted
  text.
- **Training**: distillation from the mean of three encoders that were
  fine-tuned for this task, starting from dragonSwing/vibert-capu and
  dragonSwing/xlm-roberta-capu (CC BY-SA 4.0) and jhu-clsp/mmBERT-base (MIT);
  they are not bundled. Only the third one was taught with line breaks, on
  poems, dialogues, lists, headings and wrapped text. Text: Vietnamese Wikipedia
  (CC BY-SA, test articles held out by article id), FineWeb-2 Vietnamese web
  text (ODC-By) and a small share of synthetic chat and question text
  generated with Apache-2.0 language models. See NOTICE.md and
  MODEL_LICENSE.md (weights: CC BY-SA 4.0).
- **Results**: [BENCHMARK.md](BENCHMARK.md) has every test set for this and
  the previous version, [COMPARISON.md](COMPARISON.md) adds other models.
- **Intended use**: formatting ASR/TTS-adjacent text, display formatting of
  lowercase model output, and transcript readability.
- **Out of scope**: spelling correction, translation, token deletion or
  replacement (the student never rewrites lexical content by design),
  languages other than Vietnamese.
- **Limitations**: commas are the least certain marks;
  complete-looking fragments may still receive a final period from the
  model itself (stream mode only suppresses *forced* periods), and about 5%
  of short complete sentences get none because they look like a heading
  (`ensure_final_period=True` always writes it); rare proper
  names may stay lowercase.
