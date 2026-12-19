# CunCAPU v1.0.0 — benchmark

All numbers were measured on the released files with the released Python wrapper, CPU, 1 thread.
No test set was used for training, checkpoint selection or calibration (calibration uses dev
splits only); every training row containing an 8-gram of any test set below was removed.

## Real-world test: `restore()` on unseen text

Input = the reference text lowercased with punctuation removed; output compared token by
token (case + attached mark). word acc / punctuation F1 (micro, marks only) / comma F1:

| Test set | base INT8 | lite INT8 | max FP32 |
|---|---:|---:|---:|
| hand-written sentences (25) | 0.989 / 0.963 / 0.500 | 0.996 / 0.982 / 0.800 | 0.989 / 0.963 / 0.500 |
| frozen hard cases (46) | 0.937 / 0.798 / 0.786 | 0.920 / 0.738 / 0.623 | 0.941 / 0.814 / 0.800 |
| 6 essays, paragraphs | 0.914 / 0.537 / 0.548 | 0.907 / 0.511 / 0.521 | 0.913 / 0.530 / 0.540 |
| Wikipedia, held-out articles (paragraphs) | 0.920 / 0.659 / 0.564 | 0.914 / 0.638 / 0.539 | 0.921 / 0.660 / 0.562 |
| **web, out-of-domain** (FineWeb-2 test split, paragraphs) | 0.910 / 0.549 / 0.458 | 0.907 / 0.537 / 0.458 | 0.911 / 0.556 / 0.470 |

## Comparison with other models (same input, same scorer)

| Model | Size | Essays | Wikipedia paragraphs | Web paragraphs | Comma F1 (web) | ms / paragraph |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | **6.11 MB** | **0.914 / 0.537** | **0.920 / 0.659** | **0.910 / 0.549** | **0.458** | **4.0** |
| **CunCAPU lite (INT8)** | **2.25 MB** | **0.907 / 0.511** | **0.914 / 0.638** | **0.907 / 0.537** | **0.458** | **2.1** |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 130.1 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 374.9 |

Cells = word acc / punct F1. Input = the reference text lowercased with punctuation removed; same scorer, CPU, 1 thread. viBERT-CAPU runs 2 iterations on chunks of ≤128 words (512-subword limit).

## Hard and unusual inputs (`eval_stress.py`)

Held-out web/Wikipedia/essay paragraphs, transformed the way real users send them;
reference = the original text. word acc / punctuation F1:

| Input variant | base INT8 | lite INT8 |
|---|---:|---:|
| lowercase, no punctuation | 0.914 / 0.583 | 0.910 / 0.571 |
| typed without diacritics | 0.886 / 0.408 | 0.885 / 0.415 |
| ALL CAPS | 0.912 / 0.580 | 0.908 / 0.570 |
| Title Case Every Word | 0.913 / 0.574 | 0.909 / 0.569 |
| half of the punctuation already present | 0.943 / 0.774 | 0.941 / 0.769 |
| arbitrary line breaks, `join_lines=True` | 0.914 / 0.583 | 0.910 / 0.571 |
| ASR fillers (ờ, à, ừm) | 0.901 / 0.514 | 0.898 / 0.511 |
| English words mixed in | 0.902 / 0.515 | 0.901 / 0.516 |
| teencode / typos | 0.903 / 0.559 | 0.897 / 0.551 |
| 10 paragraphs in one 2,000+ syllable line | 0.901 / 0.513 | 0.895 / 0.499 |

- Already-correct human text passed through `restore()` stays unchanged in 65% of paragraphs; `restore(restore(x)) == restore(x)` in 95%.
- Odd inputs (emoji, URLs, code, HTML, CJK, digits only, empty, 3,000 repeated syllables): crashes 0, content changed 0.

## Label-level suites (`eval_compare.py`)

Composite = 0.35·joint acc + 0.25·punct macro-F1 + 0.15·case macro-F1 + 0.25·sentence exact.
On multi-sentence paragraphs sentence-exact is ~0, so the composite there is capped near 0.75;
joint (punct+case) token accuracy is shown alongside.

| Suite | base INT8 (composite / joint acc) | lite INT8 |
|---|---:|---:|
| gold | 0.9337 / 0.9888 | 0.9761 / 0.9963 |
| silver | 0.8237 / 0.9800 | 0.8126 / 0.9776 |
| wiki | 0.6577 / 0.9239 | 0.6476 / 0.9218 |
| wiki2 | 0.6713 / 0.9191 | 0.6204 / 0.9105 |
| long | 0.7147 / 0.9450 | 0.7205 / 0.9423 |
| frozen | 0.7168 / 0.9440 | 0.7514 / 0.9366 |
| frozen3 | 0.7397 / 0.9369 | 0.7116 / 0.9202 |
| frozen4 | 0.7688 / 0.9514 | 0.7536 / 0.9481 |
| wikibig | 0.6786 / 0.9431 | 0.6484 / 0.9405 |
| wikipara | 0.5946 / 0.9208 | 0.5736 / 0.9152 |
| webtest | 0.7094 / 0.9404 | 0.6764 / 0.9377 |
| webpara | 0.5632 / 0.9113 | 0.5385 / 0.9084 |

gold = 25 hand-written sentences; silver = teacher-labelled held-out; wiki/wiki2 = Wikipedia
gold; long = teacher-labelled paragraphs; frozen* = frozen hard cases; wikibig/wikipara =
24k-article Wikipedia build, held-out articles; webtest/webpara = FineWeb-2 official test split.

## Independent public test sets (human references, never trained on)

| Dataset | punct micro-F1 | joint acc |
|---|---:|---:|
| UD Vietnamese-VTB test | 0.7103 | 0.9305 |
| UD Vietnamese-TueCL test | 0.7212 | 0.9493 |
| VietPunc News (first 2000) | 0.7451 | 0.8439 |
| VietPunc Novels (first 2000) | 0.6086 | 0.8688 |
| JointCapPunc test (first 2000) | 0.6371 | 0.9213 |

VietPunc labels are punctuation-only (uncased); joint acc there counts punctuation only.

## Speed (CPU, 1 thread, full `restore()` incl. text reconstruction)

| Artifact | syllables/s |
|---|---:|
| base INT8 `cun-capu.onnx` | 23,089 |
| lite INT8 `cun-capu-lite.onnx` | 45,778 |

Short-sentence latency and cold start: README runtime table / `manifest.json`.

## Honest limits

- Commas are the least certain mark on long unseen text; human writers disagree on many
  Vietnamese commas, so 0.95 is not a realistic target for them.
- `!` and `?` inside chatty text are under-predicted; `;` is mapped to `,`.
- Text typed without diacritics loses most punctuation cues (see the stress table).
