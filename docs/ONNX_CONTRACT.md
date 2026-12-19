# CunCAPU inference contract (language-neutral)

Any runtime implementing this document reproduces the reference
(`src/cuncapu/features.py` + `infer.py`) from `cun-capu.onnx` + `vocab.json`.

## Deployment format decision

- **A. Standard ONNX + small adapter (chosen).** Graph consumes ids/masks;
  text processing is ~120 lines per language, specified exactly below.
- **B. Self-contained graph.** Not practical: no standard ONNX op for
  blake2b OOV hashing or arbitrary dictionary lookup.
- **C. ORT Extensions/custom ops.** Its tokenizers target BPE/WordPiece,
  not this syllable+hash scheme, and would lock consumers to one runtime
  build. Rejected.
- **D. Native runtime + ONNX.** Unneeded complexity here.

No custom operators. Pre/post-processing are **not** in the graph.
Consumer footprint: ONNX Runtime + cun-capu.onnx (static INT8) or
cun-capu-max.onnx (FP32) + vocab.json. Safetensors are not distributed (ONNX is canonical for
consumers; see NOTICE.md).

## Inputs

| name | dtype | shape | meaning |
|---|---|---|---|
| syll_ids | int64 | [batch, seq] | 0=PAD; 1..N vocab.json.syll (NFC-lowercase lookup); ≥N+1 hash bucket |
| char_ids | int64 | [batch, seq, 16] | NFC-lowercase chars, vocab.json.chars ids, 0=pad/unknown, ≤16 |
| char_mask | float32 | [batch, seq, 16] | 1 for real char positions |
| feats | float32 | [batch, seq, 4] | [has_digit, has_non_alnum, is_titlecase, is_upper] on raw syllable |
| mask | float32 | [batch, seq, 1] | 1 real syllable, 0 pad |

Dynamic: batch, seq. Hash: `N+1 + blake2b(utf8(lower), digest_size=8) LE u64 mod hash_buckets`.

## Text → syllables

1. NFC-normalize. 2. Split on whitespace. 3. Strip leading chars
`([{"'`«` and trailing chars `.,;:?!)]}%"»` from each token (punctuation
runs dropped entirely; standalone punctuation tokens dropped). Internal
punctuation (hyphens, decimal points) is kept. 4. Lowercase for ids/chars;
feats use the raw surface. Numbers, dates, times, versions and paths ARE model
syllables (context for punctuation), but their text is never re-cased. Long
text: process per line (blank lines preserved); see "Long inputs" below.

## Outputs

- `punct_logits` float32 [B,T,6]: [NONE, ",", ".", ":", "?", "!"] — mark after the syllable.
- `case_logits` float32 [B,T,5]: [lower, capital, upper, capital_1, upper_-1].

Reconstruction: apply case to the lowercased syllable
(capital=all-lower with first letter upper; upper=all upper;
capital_1=first char kept + rest capitalized; upper_-1=all but last char
upper), attach punct with no preceding space, join syllables with single
spaces.

**Mandatory post-rule (part of the contract):** the case head predicts
*intrinsic* case only (proper names, acronyms); a sentence-initial common
word is predicted `lower`. Uppercase the first letter of the text and of the
syllable after every `. ? !` (predicted or already present). Do NOT uppercase
after `,` or `:`. This is what keeps "..., tôi" lowercase after a comma.
`ensure_final_period` is an application option, not a model behavior.

## Long inputs

One ONNX call (batch=1) covers up to 512 syllables. Longer sequences use
windows of 512 syllables advancing by 256; from each window keep only the
labels at local positions [128, 384) (first window from 0, last window to its
end). Every kept label then has ≥128 syllables of context on both sides
(≥ the TCN receptive field), so the result equals a single full-length pass.
Reference: `features.window_plan` / `predict_windows`.

## Golden vectors

`tests/golden.json`: {text, syllables, tags[{syllable,punct,case}], restored}
generated from the shipped artifact at release time. Note `restored` in
golden vectors uses model labels + the reference sentence-cap post-rule.

## Span-preserving reconstruction and modes (wrapper contract)

The ONNX graph consumes syllable ids only; text reconstruction is defined
by the reference wrapper (`src/cuncapu/infer.py`) as edits on the original
text spans so existing content is never destroyed:

- Protected spans (code fences/inline code, URLs, emails) are copied
  verbatim and not sent to the model; number/date/time/version/path-shaped
  tokens are sent to the model (context) but copied verbatim.
- For each prose syllable, case edits replace the core span; a predicted
  punctuation mark is inserted after the token's closing characters
  (`2%.`, `(bạn).`) **only if** the syllable carries no existing sentence
  punctuation (`. , ; : ? !` in its trailing run).
- Modes: `restore` (model case everywhere + sentence caps),
  `preserve` (case edits only on all-lowercase syllables; never lowercases
  existing capitals; sentence caps), `stream` (preserve semantics, never
  inserts a mark on the last syllable and does not capitalize the first one
  unless `capitalize_first=True`). `ensure_final_period` is ignored in
  stream mode.
- Lines: by default every line is restored on its own (blank lines kept).
  `join_lines=True` treats single newlines as soft wraps (subtitles, ASR
  segments, wrapped text): each blank-line-separated paragraph is one model
  context and the newlines stay exactly where they were.
- Already-punctuated input: if a line already contains any of `. , ; : ? !`
  after a word, a new mark is inserted only where its logit exceeds the
  `NONE` logit by at least 1.5 (`PUNCTUATED_MIN_MARGIN`). Hand-written text
  keeps its own punctuation and `restore(restore(x))` equals `restore(x)` in
  ~95% of paragraphs.
- Long inputs: 512-syllable windows with 128 syllables of context per side
  (see "Long inputs"); one window per session call. The INT8 artifact is
  statically quantized (fixed activation scales), so batching is also safe.
- Integrity check: lexical cores (lowercased) and protected spans of the
  output must match the input in order; otherwise the wrapper returns the
  input unchanged (with first-letter capitalization in restore mode)
  instead of corrupted text.
