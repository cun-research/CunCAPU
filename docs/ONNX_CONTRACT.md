# CunCAPU inference contract (language-neutral)

Any runtime implementing this document reproduces the reference
(`src/cuncapu/features.py` + `infer.py`) from `cun-capu.onnx` + `vocab.json`.
Complete ports: `examples/node/cuncapu.mjs`, `examples/java/CunCapu.java`,
`examples/csharp/CunCapu.cs`, `examples/rust/src/cuncapu.rs`.

## Deployment format decision

- **A. Standard ONNX + small adapter (chosen).** Graph consumes ids/masks;
  text processing is 300 to 400 lines per language, specified exactly below.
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

1. NFC-normalize. 2. Split on whitespace. 3. Strip leading and trailing
characters from each token with the two sets below (punctuation runs dropped
entirely; tokens without a letter or digit dropped). Internal punctuation
(hyphens, decimal points) is kept. 4. Lowercase for ids/chars; feats use the
raw surface. Numbers, dates, times, versions and paths ARE model
syllables (context for punctuation), but their text is never re-cased. A text
of several lines is first split into units; see "Lines and paragraphs" below.

Character classes are those of Python. Whitespace is U+0009 to U+000D, U+001C
to U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F,
U+205F and U+3000. A letter is Unicode category L, a number is category N, a
word character (`\w`) is a letter, a number or `_`, and `\d` is category Nd only.
Combining marks are none of these. `has_digit` is true for Nd and for
superscript, subscript and circled digits. Upper and lower case follow the
Unicode properties Uppercase and Lowercase. The regular expressions below use the
same classes.

The strip sets are exact; a missing character gives different syllables.
Opening brackets and quotes are leading, closing ones and sentence marks and `%`
are trailing. `"` (U+0022) is in both sets; `'` (U+0027) and the backtick
(U+0060) are only leading.

- Leading (`_LEAD_STRIP`):
  U+0022 U+0027 U+0028 U+005B U+0060 U+007B U+00AB U+2018 U+201A U+201C
  U+201E U+2039 U+300A U+300C U+300E U+3010 U+301D
- Trailing (`_TRAIL_STRIP`):
  U+0021 U+0022 U+0025 U+0029 U+002C U+002E U+003A U+003B U+003F U+005D
  U+007D U+00BB U+2019 U+201D U+203A U+300B U+300D U+300F U+3011 U+301E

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
word is predicted `lower`. Uppercase the first letter of every unit (a line or a
block of joined lines, see below) and of the syllable after every `. ? !` (predicted or already present). Do NOT uppercase
after `,` or `:`. This is what keeps "..., tôi" lowercase after a comma.
Two kinds of token are exempt (new in v1.1.0): a token whose first letter
comes directly after a digit (`50kg`, `8h30`, `1,5kg`; but `1.mở` becomes
`1.Mở`), and a token kept for its inner capitals (`iPhone`, see below). A
letter whose uppercase form does not lowercase back to it (`ß`, `µ`) also stays.
`ensure_final_period` is an application option, not a model behavior.

## Long inputs

One ONNX call (batch=1) covers up to 512 syllables. Longer sequences use
windows of 512 syllables advancing by 256; from each window keep only the
labels at local positions [128, 384) (first window from 0, last window to its
end). Every kept label then has ≥128 syllables of context on both sides
(≥ the TCN receptive field), so the result equals a single full-length pass.
Reference: `features.window_plan` / `predict_windows`.

## Lines and paragraphs (new in v1.2.0)

Up to v1.1.0 every line was restored on its own. Now a line break can be a soft
wrap (subtitles, speech recognition, wrapped e-mail). A **unit** is one line, or
one block of lines that belong together. Each unit is one model context. Line
breaks stay exactly where they were.

1. Split the text at these separators, first match from the left, and copy the
   separators unchanged. `^` is the start of a line.
   - A fenced code block: ``^[ \t]*```[^`\n]*\n(?s:.*?\n)?[ \t]*```[^\n]*``
   - A subtitle time line, with the number line above it:
     `^(?:[0-9]+[ \t\r]*\n)?[ \t]*[0-9:.,]+ --> [^\n]*`
   - A blank line: `\n[ \t\r]*\n`
2. Decide for each block between them whether it is **joined** (one unit) or
   not (each line is a unit). `join_lines=True` joins every block,
   `join_lines=False` joins none. The default (`None`) detects it with the test
   below, except in `stream` mode, where it means `False`.
3. If the text has more than one unit that is not blank, add
   `LINE_END_NONE_BIAS` = 1.75 to the `NONE` logit of the last syllable of every
   unit, before the argmax and before the margin of already punctuated input.
   Headings and list items then keep their bare end. If the text also has a mark
   somewhere outside the separators (`\w[.,;:?!]` before whitespace or the end),
   add 2.5 more (`PUNCTUATED_MIN_MARGIN`) for a unit whose first character after
   whitespace is upper case: in finished text such a line is a heading.
   A text with one unit gets no bias.

**Test for a soft-wrapped block.** Remove line breaks at both ends of the block
and split it at `\n`. It is not joined when one of these is true:

- It has fewer than 2 lines.
- It is verse: at least 4 lines, and either all have the same number of
  whitespace tokens, 4 to 8, or the numbers alternate 6, 8, 6, 8 or 8, 6, 8, 6.
- List items: the lines after the first one that match this pattern (ignore case)
  are at least a tenth of all lines of the block.
  `^\s*(?:[-–—•*+·▪►✓>|#]|\(?(?:\d{1,3}|[a-zđ]|[ivx]{1,4})[.)/]\s|(?:bước|bài|chương|điều|phần|câu)\s+\d+\b)`
- No open line end. A line end is open when another line follows and the line,
  without whitespace at its end, does not end with one of `. ? ! : ; … ” "`.
- The block is cased (it has an upper-case character, and not every line is
  completely upper case) and fewer than half of the lines after an open end
  start with a lower-case character or a digit.

If none is true, ask the model. Take the syllables of the lines in order, at most
the first 200, and run them as one input. For each line end inside them (the last
syllable of a line with syllables, when another syllable follows in the input)
take P(`NONE`) = softmax of the 6 punctuation logits at `NONE`. The block is joined
when the sum of (P(`NONE`) - centre) over these line ends is at least the
minimum. There must be at least one such line end.

| Block | centre | minimum |
|---|---|---|
| not cased | 0.70 | 0.27 |
| cased | 0.50 | -0.20 |

A joined block with at most 200 syllables needs the same model input again, so
the logits can be used twice.

**Hesitation sounds.** `ờ ờm ừm uhm uhmm ừmm ờờ` (compared in lower case) are
fillers, except as the first syllable of a unit or after `ậm ỡm ầm ù à`. When a
unit has 3 or more, the model reads the unit without them. The labels go back to
the remaining syllables and a filler gets `NONE` and `lower`. Then:

- A single filler between two remaining syllables gets `,` when the syllable
  before it got `.`, `?` or `!`.
- If the unit ends with fillers and the last remaining syllable got a mark, the
  mark moves to the last filler and the syllable gets `,`.

### Constants that belong to the model version

These numbers were fitted for the weights of this release and may change with new
weights. Each runtime has them in one place as named constants.

| Constant | Value |
|---|---|
| `LINE_END_NONE_BIAS` | 1.75 |
| `PUNCTUATED_MIN_MARGIN` | 2.5 |
| `CASED_MIN_MARGIN` | 3.0 |
| `_WRAP_LOWER` (centre, minimum) | 0.70, 0.27 |
| `_WRAP_CASED` (centre, minimum) | 0.50, -0.20 |
| `_WRAP_SYLLABLES` | 200 |
| `_MIN_FILLERS` | 3 |

## Golden vectors

`tests/golden.json`: {text, syllables, tags[{syllable,punct,case}], restored}
generated from the shipped artifact at release time. Note `restored` in
golden vectors uses model labels + the reference sentence-cap post-rule.

`examples/fixture.json`, list `restore`: {text, options, restored} for texts of
one and several lines in all modes. An option that is absent has its default.
`python examples/make_fixture.py texts.json big.json` writes the same list for
your own texts, and every parity program in `examples/` accepts such a file.

## Span-preserving reconstruction and modes (wrapper contract)

The ONNX graph consumes syllable ids only; text reconstruction is defined
by the reference wrapper (`src/cuncapu/infer.py`) as edits on the original
text spans so existing content is never destroyed:

- Protected spans (code fences/inline code, URLs, emails, literal straight
  quotes) are copied verbatim and not sent to the model;
  number/date/time/version/path-shaped tokens are sent to the model (context)
  but copied verbatim.
- Straight double quotes (new in v1.1.0; v1.0.0 protected all of them): a
  pair `"..."` on one line is a literal when its content is pure ASCII, or
  when, ignoring spaces, it follows `{ } [ ] =` or `":`, or is followed by
  `{ } [ ] = :`. This covers JSON, attributes, commands and button names. Any
  other pair is prose: its words go to the model.
- Quoted prose, curly (`“...”`, `‘...’`) or straight, gets case edits only.
  No mark is inserted inside the quotes or right after the closing quote
  (curly quotes as in v1.0.0, straight quotes new in v1.1.0).
- A token that runs into a protected span ends where the span starts, and no
  mark is inserted between the two (new in v1.1.0): `link:https://a.vn/x`
  gives the token `link:` and the untouched URL.
- For each prose syllable, case edits replace the core span; a predicted
  punctuation mark is inserted after the token's closing characters
  (`2%.`, `(bạn).`) **only if** the syllable carries no existing sentence
  punctuation (`. , ; : ? !` in its trailing run).
- Detached marks (new in v1.1.0): when a token is followed by whitespace
  (also a no-break space, but not a line break) and then a run of
  `. , ; : ? !` that ends at whitespace or at the end of the line, that run belongs to the token as if it were attached. `trời đẹp . tôi`
  gets no second mark and becomes `Trời đẹp . Tôi`.
- No mark is inserted when the token is followed by such whitespace and `(`,
  or by such whitespace and a standalone dash (`–`, `—` or `-` with whitespace
  or the end of the line after it) (new in v1.1.0).
- A predicted `. ? !` directly before a protected span is not inserted there.
  In `restore` mode it goes to the end of the line, before trailing whitespace,
  if the line does not already end with one of `. , ; : ? !`.
- ALL-CAPS tokens: if at least one and at most half of the tokens with a
  letter are all caps (two or more characters, `BHYT`), those tokens are
  intentional and keep their case. On a line with more of them the whole line
  is treated as caps-lock text and restored.
- Inner capitals (new in v1.1.0): a token with an uppercase letter after its
  first character and also a lowercase letter (`YouTube`, `iPhone`, `mRNA`,
  `NaCl`) keeps its case in every mode. Exception: if a line has two or more
  such tokens and they are more than half of its tokens of two or more
  characters with a letter, the line is random-case noise and is restored.
- Modes: `restore` (model case everywhere except the kept tokens above, plus
  sentence caps),
  `preserve` (case edits only on all-lowercase syllables; never lowercases
  existing capitals; sentence caps), `stream` (preserve semantics, never
  inserts a mark on the last syllable and does not capitalize the first one
  unless `capitalize_first=True`). `ensure_final_period` is ignored in
  stream mode.
- Lines: "line" in this list means one unit of "Lines and paragraphs" above.
- Already-punctuated input: if a line already contains any of `. , ; : ? !`
  after a word (attached or, since v1.1.0, detached), a new mark is inserted
  only where its logit exceeds the `NONE` logit by at least 2.5
  (`PUNCTUATED_MIN_MARGIN`; 1.5 in v1.0.0, whose models inserted fewer marks).
- Already-cased input (new in v1.1.0): the line is punctuated as above, at
  least one and at most half of its tokens with a letter contain an uppercase
  letter. The case of such a syllable changes only when the logit of the
  predicted case label exceeds the logit of the present one by at least 3.0
  (`CASED_MIN_MARGIN`). The present label is the first case label that
  reproduces the token from its lowercase form; a token with no such label has
  no margin. Sentence caps still apply afterwards.
- Long inputs: 512-syllable windows with 128 syllables of context per side
  (see "Long inputs"); one window per session call. The INT8 artifact is
  statically quantized (fixed activation scales), so batching is also safe.
- Integrity check: every edited core must equal its input core when both are
  lowercased, and the protected spans must appear in the output unchanged and
  in order; otherwise the wrapper returns the
  input unchanged (with first-letter capitalization in restore mode)
  instead of corrupted text.
