# CunCAPU model card

- **Task**: Vietnamese capitalization + punctuation restoration from plain
  (lowercase, unpunctuated) text, ASR-style; already-punctuated text is
  preserved span-by-span (see modes below).
- **Language**: Vietnamese (NFC Unicode).
- **Format**: ONNX (opset 17), CPU. `cun-capu.onnx` = static INT8 (QDQ,
  per-channel, calibrated on held-out dev text), `cun-capu-max.onnx` = FP32,
  `cun-capu-lite.onnx` = compact static INT8. Sizes/sha256: manifest.json.
- **Architecture**: syllable embedding (160-d, shared vocab + 4,096 hash
  buckets) + character CNN (≤16 chars) + dilated-TCN encoder (hidden 320,
  dilations 1–64, receptive field ±127 syllables) with punctuation (×6) and
  case (×5) heads; 5,958,955 parameters (lite: hidden 160, 2,154,235).
  The case head predicts *intrinsic* case (names, acronyms); sentence-initial
  capitals come from a deterministic rule after `. ? !`, so a comma is never
  followed by a spurious capital. One ONNX pass covers ≤512 syllables;
  longer input uses 512-windows with 128 syllables of context per side.
- **Restoration modes**: `restore` (full model edits + sentence caps),
  `preserve` (only fills lowercase syllables / missing punctuation; never
  lowers existing capitals), `stream` (preserve semantics, no mark on the
  last syllable, first syllable not capitalized unless asked). Protected
  spans (code fences/inline code, URLs, emails) are copied verbatim;
  number/date/path-shaped tokens are model context but never re-cased; existing sentence
  punctuation always wins over insertion. A post-reconstruction integrity
  check falls back to the untouched input rather than returning corrupted
  text.
- **Teachers/sources**: behavior learned during development from
  viBERT-CAPU (CC-BY-SA-4.0, not bundled) plus gold labels parsed from
  Vietnamese Wikipedia (CC BY-SA; ~24k articles, test articles held out
  by article id), FineWeb-2 Vietnamese web text (ODC-By) and targeted synthetic data. See
  NOTICE.md and MODEL_LICENSE.md (weights: CC BY-SA 4.0).
- **Intended use**: formatting ASR/TTS-adjacent text, display formatting of
  lowercase model output, transcript readability, CunLM output restoration
  (display layer only; raw generation remains available upstream).
- **Out of scope**: spelling correction, translation, token deletion or
  replacement (the student never rewrites lexical content by design),
  languages other than Vietnamese.
- **Limitations**: commas are the least certain marks;
  complete-looking fragments may still receive a final period from the
  model itself (stream mode only suppresses *forced* periods); rare proper
  names may stay lowercase; `!` is learned from gold text only (teacher
  never emits it). No Transformers/PyTorch needed at inference — ONNX
  Runtime only.
