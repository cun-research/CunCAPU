# CunCAPU: what goes into the ONNX file and what to do with the result

You need this only to run the ONNX files in a runtime of your own. The library in `rust/` does all of it, on every
platform of [INTEGRATION.md](INTEGRATION.md), and is the reference: a program that follows this page gives the same text.
The code: `rust/src/lib.rs`.

The files are standard ONNX (opset 17) without custom operators. Text handling is not in the graph, because ONNX has
neither a dictionary for syllables nor the hash for unknown ones.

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
of several lines also has line breaks as syllables; see "Lines and paragraphs" below.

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

- Leading (`LEAD`):
  U+0022 U+0027 U+0028 U+005B U+0060 U+007B U+00AB U+2018 U+201A U+201C
  U+201E U+2039 U+300A U+300C U+300E U+3010 U+301D
- Trailing (`TRAIL`):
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
word is predicted `lower`. Uppercase the first letter of the text and of the syllable after every `. ? !` (predicted or
already present), also when a line break stands between them. Do NOT uppercase after `,` or `:`. This is what keeps "..., tôi" lowercase after a comma.
Two kinds of token are exempt (new in v1.1.0): a token whose first letter
comes directly after a digit (`50kg`, `8h30`, `1,5kg`; but `1.mở` becomes
`1.Mở`), and a token kept for its inner capitals (`iPhone`, see below). A
letter whose uppercase form does not lowercase back to it (`ß`, `µ`) also stays.
`ensure_final_period` is an application option, not a model behavior.

## Long inputs

One ONNX call (batch=1) covers up to 2,048 syllables. Longer sequences use
windows of 2,048 syllables advancing by 1,792; from each window keep only the
labels at local positions [128, 384) (first window from 0, last window to its
end). Every kept label then has ≥128 syllables of context on both sides
(≥ the receptive field), so the result equals a single full-length pass.
Reference: `predict_windows`.

## Lines and paragraphs (new in v1.3.0)

The model reads the line breaks of a text and decides for each one if a sentence ends there. So a sentence can run over a
soft wrap (subtitles, speech recognition, wrapped e-mail), and a heading, a list item or a line of a poem can stay
without a mark. Versions 1.1 and 1.2 guessed this with rules around the model. Line breaks stay exactly where they were.

1. These parts are copied and not read. First match from the left, `^` is the start of a line.
   - A fenced code block: ``^[ \t]*```[^`\n]*\n(?s:.*?\n)?[ \t]*```[^\n]*``
   - A subtitle time line, with the number line above it:
     `^(?:[0-9]+[ \t\r]*\n)?[ \t]*[0-9:.,]+ --> [^\n]*`
   - A blank line: `\n[ \t\r]*\n`
2. Split the rest at `\n`. A line without a syllable is copied too.
3. The input of the model is one sequence: the syllables of the first line, a **break**, the syllables of the second line,
   and so on. A break is a syllable of the vocabulary, with the text `\n`, `\n\n` or `\n-`, and gets its ids and
   features like every other one. Look at the text between the two lines and at the second line:
   - `\n` when a subtitle time line (`-->`) stands between them;
   - `\n-` when the second line starts with a bullet, a dash or a number:
     `^\s*(?:[-–—•*+·▪►✓]\s*|\(?(?:\d{1,2}|[a-zđ])[.)]\s+)\S`;
   - `\n\n` when more than one `\n` stands between them;
   - `\n` otherwise.
4. Run the model over the whole sequence, in windows when it is long, and drop the labels of the breaks. Then rebuild the
   text line by line. The first syllable of a line gets a capital by the post-rule only when the line before it ended with
   `. ? !`; otherwise the case label of the model decides.

`ensure_final_period` gives a line its `.` only when the next line does not start with a syllable of case `lower`.

**Every line alone.** With `join_lines=False`, and in `stream` mode, every line is a sequence of its own, without breaks. With
`join_lines=True` every part between blank lines is one, and its line breaks count as spaces. When the text has more than one
such sequence, add `LINE_END_NONE_BIAS` to the `NONE` logit of the last syllable of each, before the argmax and before
the margin of already punctuated input: headings and list items then keep their bare end. If the text also has a mark
somewhere (`\w[.,;:?!]` before whitespace or the end), add `PUNCTUATED_MIN_MARGIN` more for a sequence whose first character
after whitespace is upper case.

**Hesitation sounds.** `ờ ờm ừm uhm uhmm ừmm ờờ` (compared in lower case) are
fillers, except as the first syllable of a sequence or after `ậm ỡm ầm ù à`. When a
sequence has 3 or more, the model reads it without them. The labels go back to
the remaining syllables and a filler gets `NONE` and `lower`. Then:

- A single filler between two remaining syllables gets `,` when the syllable
  before it got `.`, `?` or `!`.
- If the sequence ends with fillers and the last remaining syllable got a mark, the
  mark moves to the last filler and the syllable gets `,`.

### Constants that belong to the model version

These numbers were fitted for the weights of this release and may change with new
weights.

| Constant | Value |
|---|---|
| `LINE_END_NONE_BIAS` | 2.25 |
| `PUNCTUATED_MIN_MARGIN` | 2.5 |
| `CASED_MIN_MARGIN` | 3.0 |
| `MIN_FILLERS` | 3 |

## Golden vectors

`tests/golden.json`: {text, syllables, tags[{syllable,punct,case}], restored}
generated from the shipped artifact at release time. Note `restored` in
golden vectors uses model labels + the reference sentence-cap post-rule.

## Rebuilding the text, and the modes

The labels are edits on the original text, so nothing else in it changes:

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
- Lines in one group: what this list says about "a line" (ALL-CAPS, inner capitals, marks, present case) counts over all
  lines that have no blank line between them, when they have at least one mark per 30 syllables and one capital
  together. Otherwise, and when every line is read alone, it counts for each line (new in v1.3.0).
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
- Long inputs: 2,048-syllable windows with 128 syllables of context per side
  (see "Long inputs"). The INT8 files are statically quantized (fixed activation scales), so batching is safe.
- Integrity check: every edited core must equal its input core when both are
  lowercased, and the protected spans must appear in the output unchanged and
  in order; otherwise the line stays as it was (with a capital at the start of a sentence).
