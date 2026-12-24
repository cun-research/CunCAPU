# CunCAPU v1.1.0: comparison

Two comparisons: with other public models that work on Vietnamese, and with the previous version. Same machine, same input (reference text in lowercase without punctuation), same scorer, CPU, 1 thread.

## Other models: speed, size and memory

| Model | File size | Cold start | Short sentence (median) | Paragraph | Throughput | Peak RAM |
|---|---:|---:|---:|---:|---:|---:|
| CunCAPU base (INT8) | 7.25 MB | 0.11 s | 0.43 ms | 2.9 ms | 35,533 syll/s | 88 MB |
| CunCAPU lite (INT8) | 2.30 MB | 0.09 s | 0.23 ms | 1.3 ms | 80,819 syll/s | 74 MB |
| CunCAPU max (FP32) | 28.27 MB | 0.16 s | 1.51 ms | 8.5 ms | 11,939 syll/s | 132 MB |
| viBERT-CAPU INT8 | 115.71 MB | 1.04 s | 24.28 ms | 151.7 ms | 669 syll/s | 261 MB |
| viBERT-CAPU FP32 | 459.45 MB | 3.12 s | 72.41 ms | 436.2 ms | 232 syll/s | 628 MB |

## Other models: accuracy on unseen text

Cells: word acc / punctuation F1 / comma F1.

| Model | hand-written sentences | essays | Wikipedia paragraphs | web paragraphs |
|---|---:|---:|---:|---:|
| CunCAPU base (INT8) | 0.996 / 1.000 / 1.000 | 0.936 / 0.700 / 0.708 | 0.934 / 0.727 / 0.635 | 0.932 / 0.677 / 0.625 |
| CunCAPU lite (INT8) | 0.989 / 0.947 / 1.000 | 0.922 / 0.627 / 0.630 | 0.920 / 0.672 / 0.572 | 0.923 / 0.634 / 0.572 |
| CunCAPU max (FP32) | 0.996 / 1.000 / 1.000 | 0.935 / 0.698 / 0.708 | 0.935 / 0.728 / 0.634 | 0.932 / 0.675 / 0.623 |
| viBERT-CAPU INT8 | 0.974 / 0.889 / 0.857 | 0.922 / 0.645 / 0.706 | 0.879 / 0.614 / 0.612 | 0.918 / 0.596 / 0.623 |
| viBERT-CAPU FP32 | 0.963 / 0.852 / 0.857 | 0.926 / 0.666 / 0.737 | 0.901 / 0.627 / 0.621 | 0.923 / 0.616 / 0.636 |

## Where CunCAPU is ahead

- CunCAPU base (INT8) against viBERT-CAPU INT8: file 16x smaller, paragraph 52x faster, 3.0x less RAM.
- CunCAPU base (INT8) against viBERT-CAPU FP32: file 63x smaller, paragraph 150x faster, 7.1x less RAM.
- CunCAPU base (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.996 against 0.974; punctuation F1 1.000 against 0.889; comma F1 1.000 against 0.857.
- CunCAPU base (INT8) and viBERT-CAPU FP32, essays: word acc 0.936 against 0.926; punctuation F1 0.700 against 0.666.
- CunCAPU base (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.934 against 0.901; punctuation F1 0.727 against 0.627; comma F1 0.635 against 0.621.
- CunCAPU base (INT8) and viBERT-CAPU FP32, web paragraphs: word acc 0.932 against 0.923; punctuation F1 0.677 against 0.616.
- CunCAPU lite (INT8) against viBERT-CAPU INT8: file 50x smaller, paragraph 117x faster, 3.5x less RAM.
- CunCAPU lite (INT8) against viBERT-CAPU FP32: file 200x smaller, paragraph 336x faster, 8.5x less RAM.
- CunCAPU lite (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.989 against 0.974; punctuation F1 0.947 against 0.889; comma F1 1.000 against 0.857.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.920 against 0.901; punctuation F1 0.672 against 0.627.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, web paragraphs: punctuation F1 0.634 against 0.616.
- CunCAPU max (FP32) against viBERT-CAPU INT8: file 4x smaller, paragraph 18x faster, 2.0x less RAM.
- CunCAPU max (FP32) against viBERT-CAPU FP32: file 16x smaller, paragraph 51x faster, 4.8x less RAM.
- CunCAPU max (FP32) and viBERT-CAPU INT8, hand-written sentences: word acc 0.996 against 0.974; punctuation F1 1.000 against 0.889; comma F1 1.000 against 0.857.
- CunCAPU max (FP32) and viBERT-CAPU FP32, essays: word acc 0.935 against 0.926; punctuation F1 0.698 against 0.666.
- CunCAPU max (FP32) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.935 against 0.901; punctuation F1 0.728 against 0.627; comma F1 0.634 against 0.621.
- CunCAPU max (FP32) and viBERT-CAPU FP32, web paragraphs: word acc 0.932 against 0.923; punctuation F1 0.675 against 0.616.
- It runs offline on a CPU without a server. One ONNX file and `vocab.json` are enough for Python, Node, browsers, Rust, C# and Java.

## Where other models are ahead

- CunCAPU base (INT8) and viBERT-CAPU FP32, essays: comma F1 0.708 against 0.737.
- CunCAPU base (INT8) and viBERT-CAPU FP32, web paragraphs: comma F1 0.625 against 0.636.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, essays: punctuation F1 0.627 against 0.666; comma F1 0.630 against 0.737.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: comma F1 0.572 against 0.621.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, web paragraphs: comma F1 0.572 against 0.636.
- CunCAPU max (FP32) and viBERT-CAPU FP32, essays: comma F1 0.708 against 0.737.
- CunCAPU max (FP32) and viBERT-CAPU FP32, web paragraphs: comma F1 0.623 against 0.636.

## Known limits

- Commas are the hardest mark on long text: F1 of base is 0.62 to 0.71. Human writers disagree on many commas too.
- `:` `?` `!` are harder than the period. F1 of base on web text that has them: `:` 0.62, `?` 0.85, `!` 0.53.
- There is no own label for `;` and `…`: the model writes `,` where a `;` would be, and keeps a `;` or `…` that is already there.
- Text typed without diacritics loses many cues: punctuation F1 0.61, with diacritics 0.70.
- Every line is handled on its own by default. Wrapped text needs `join_lines=True`.
- Confidence scores are not calibrated. CDATA and HTML are not protected.

## v1.1.0 compared with v1.0.0

The v1.0.0 and v1.1.0 columns were measured on the same machine with the same scorer, CPU, 1 thread. v1.0.0 was measured again for this comparison. A number that got worse is shown as it is.

### End to end: `restore()` on unseen text

Input is the reference text in lowercase without punctuation. The output is compared token by token (case and mark). Cells: word acc / punctuation F1 / comma F1.

| Test set | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| hand-written sentences (25) | 0.989 / 0.963 / 0.500 | 0.996 / 1.000 / 1.000 | 0.996 / 0.982 / 0.800 | 0.989 / 0.947 / 1.000 | 0.989 / 0.963 / 0.500 | 0.996 / 1.000 / 1.000 |
| hard sentences, set 1 (31) | 0.951 / 0.795 / 0.625 | 0.953 / 0.797 / 0.625 | 0.945 / 0.792 / 0.581 | 0.956 / 0.823 / 0.710 | 0.947 / 0.777 / 0.625 | 0.953 / 0.797 / 0.625 |
| hard sentences, set 3 (46) | 0.937 / 0.798 / 0.786 | 0.952 / 0.848 / 0.788 | 0.920 / 0.738 / 0.623 | 0.942 / 0.800 / 0.698 | 0.940 / 0.809 / 0.800 | 0.952 / 0.848 / 0.788 |
| hard sentences, set 4 (32) | 0.953 / 0.779 / 0.581 | 0.978 / 0.881 / 0.815 | 0.948 / 0.734 / 0.571 | 0.965 / 0.829 / 0.667 | 0.955 / 0.786 / 0.600 | 0.975 / 0.870 / 0.815 |
| 6 essays, paragraphs (28) | 0.914 / 0.542 / 0.548 | 0.936 / 0.700 / 0.708 | 0.907 / 0.511 / 0.521 | 0.922 / 0.627 / 0.630 | 0.914 / 0.535 / 0.540 | 0.935 / 0.698 / 0.708 |
| Wikipedia, held-out articles, paragraphs (300) | 0.920 / 0.659 / 0.564 | 0.934 / 0.727 / 0.635 | 0.914 / 0.638 / 0.539 | 0.920 / 0.672 / 0.572 | 0.921 / 0.660 / 0.562 | 0.935 / 0.728 / 0.634 |
| web, FineWeb-2 test split, paragraphs (300) | 0.910 / 0.548 / 0.459 | 0.932 / 0.677 / 0.625 | 0.907 / 0.537 / 0.458 | 0.923 / 0.634 / 0.572 | 0.911 / 0.556 / 0.471 | 0.932 / 0.675 / 0.623 |

### Hard and unusual input

Held-out web, Wikipedia and essay paragraphs, changed the way real users send them. Cells: word acc / punctuation F1.

| Test set | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| lowercase, no punctuation | 0.914 / 0.584 | 0.933 / 0.696 | 0.910 / 0.571 | 0.920 / 0.638 | 0.914 / 0.587 | 0.933 / 0.694 |
| typed without diacritics | 0.886 / 0.408 | 0.914 / 0.610 | 0.885 / 0.415 | 0.898 / 0.528 | 0.886 / 0.405 | 0.914 / 0.612 |
| ALL CAPS | 0.912 / 0.581 | 0.933 / 0.695 | 0.908 / 0.570 | 0.921 / 0.638 | 0.912 / 0.586 | 0.933 / 0.695 |
| Title Case Every Word | 0.913 / 0.576 | 0.933 / 0.697 | 0.909 / 0.569 | 0.920 / 0.640 | 0.913 / 0.579 | 0.933 / 0.694 |
| half of the punctuation already present | 0.943 / 0.774 | 0.951 / 0.800 | 0.941 / 0.769 | 0.945 / 0.782 | 0.943 / 0.774 | 0.951 / 0.800 |
| arbitrary line breaks, default call | 0.790 / 0.288 | 0.782 / 0.317 | 0.783 / 0.285 | 0.775 / 0.294 | 0.789 / 0.286 | 0.782 / 0.316 |
| arbitrary line breaks, `join_lines=True` | 0.914 / 0.584 | 0.933 / 0.696 | 0.910 / 0.571 | 0.920 / 0.638 | 0.914 / 0.587 | 0.933 / 0.694 |
| ASR fillers (ờ, à, ừm) | 0.901 / 0.515 | 0.911 / 0.573 | 0.898 / 0.511 | 0.897 / 0.525 | 0.902 / 0.516 | 0.911 / 0.574 |
| English words mixed in | 0.902 / 0.515 | 0.921 / 0.632 | 0.901 / 0.516 | 0.910 / 0.587 | 0.903 / 0.520 | 0.921 / 0.631 |
| teencode / typos | 0.903 / 0.558 | 0.924 / 0.673 | 0.897 / 0.551 | 0.911 / 0.612 | 0.903 / 0.562 | 0.924 / 0.674 |
| 10 paragraphs in one 2,000+ syllable line | 0.901 / 0.514 | 0.923 / 0.647 | 0.895 / 0.499 | 0.909 / 0.592 | 0.901 / 0.518 | 0.924 / 0.649 |
| correct human text stays unchanged (share of paragraphs) | 0.656 | 0.769 | 0.660 | 0.778 | 0.635 | 0.766 |
| a second `restore()` changes nothing (share of paragraphs) | 0.947 | 1.000 | 0.967 | 1.000 | 0.960 | 1.000 |

### Label level, all test sets

The models alone, both versions with the same surrounding code. Cells: joint acc (mark and case both right) / punctuation macro-F1 / sentence exact. On paragraphs an exact match is rare.

| Test set | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| gold: hand-written sentences | 0.989 / 0.874 / 0.880 | 0.996 / 1.000 / 0.960 | 0.996 / 0.950 / 0.960 | 0.989 / 0.911 / 0.920 | 0.989 / 0.874 / 0.880 | 0.996 / 1.000 / 0.960 |
| silver: held-out sentences labelled by viBERT-CAPU | 0.980 / 0.798 / 0.743 | 0.982 / 0.786 / 0.758 | 0.978 / 0.772 / 0.719 | 0.978 / 0.756 / 0.725 | 0.980 / 0.795 / 0.742 | 0.982 / 0.787 / 0.763 |
| wiki: Wikipedia sentences, set 1 | 0.924 / 0.467 / 0.328 | 0.930 / 0.638 / 0.324 | 0.922 / 0.578 / 0.301 | 0.921 / 0.472 / 0.284 | 0.924 / 0.469 / 0.321 | 0.930 / 0.638 / 0.323 |
| wiki2: Wikipedia sentences, set 2 | 0.919 / 0.520 / 0.331 | 0.914 / 0.498 / 0.267 | 0.910 / 0.506 / 0.276 | 0.905 / 0.483 / 0.235 | 0.919 / 0.521 / 0.330 | 0.914 / 0.498 / 0.265 |
| long: paragraphs labelled by viBERT-CAPU | 0.945 / 0.635 / 0.412 | 0.938 / 0.647 / 0.306 | 0.942 / 0.621 / 0.402 | 0.931 / 0.590 / 0.275 | 0.945 / 0.639 / 0.417 | 0.938 / 0.649 / 0.304 |
| frozen: hard sentences, set 1 | 0.945 / 0.637 / 0.355 | 0.948 / 0.731 / 0.387 | 0.937 / 0.715 / 0.419 | 0.950 / 0.750 / 0.452 | 0.944 / 0.625 / 0.323 | 0.948 / 0.731 / 0.387 |
| frozen3: hard sentences, set 3 | 0.937 / 0.732 / 0.348 | 0.952 / 0.756 / 0.522 | 0.920 / 0.688 / 0.304 | 0.942 / 0.745 / 0.413 | 0.940 / 0.737 / 0.370 | 0.952 / 0.756 / 0.522 |
| frozen4: hard sentences, set 4 | 0.953 / 0.786 / 0.438 | 0.978 / 0.885 / 0.750 | 0.948 / 0.704 / 0.406 | 0.965 / 0.738 / 0.531 | 0.955 / 0.790 / 0.469 | 0.975 / 0.872 / 0.719 |
| wikibig: Wikipedia, held-out articles, sentences | 0.943 / 0.580 / 0.336 | 0.948 / 0.536 / 0.370 | 0.941 / 0.532 / 0.328 | 0.941 / 0.526 / 0.341 | 0.943 / 0.580 / 0.336 | 0.948 / 0.536 / 0.372 |
| wikipara: Wikipedia, held-out articles, paragraphs | 0.921 / 0.589 / 0.027 | 0.935 / 0.618 / 0.066 | 0.915 / 0.579 / 0.020 | 0.922 / 0.596 / 0.057 | 0.921 / 0.588 / 0.025 | 0.935 / 0.619 / 0.067 |
| webtest: web, FineWeb-2 test split, sentences | 0.940 / 0.664 / 0.328 | 0.951 / 0.719 / 0.410 | 0.938 / 0.651 / 0.316 | 0.946 / 0.701 / 0.379 | 0.940 / 0.668 / 0.333 | 0.951 / 0.720 / 0.410 |
| webpara: web, FineWeb-2 test split, paragraphs | 0.911 / 0.509 / 0.010 | 0.933 / 0.632 / 0.034 | 0.908 / 0.463 / 0.013 | 0.924 / 0.586 / 0.028 | 0.912 / 0.510 / 0.013 | 0.933 / 0.635 / 0.034 |
| webmarks: web text with `?` `!` `:` | 0.887 / 0.543 / 0.143 | 0.922 / 0.716 / 0.247 | 0.881 / 0.528 / 0.132 | 0.914 / 0.682 / 0.230 | 0.887 / 0.544 / 0.144 | 0.922 / 0.713 / 0.246 |

### Each mark on web text with `?` `!` `:` (webmarks)

Cells: F1 of the mark.

| Test set | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| `,` | 0.431 | 0.595 | 0.418 | 0.543 | 0.430 | 0.592 |
| `.` | 0.582 | 0.730 | 0.559 | 0.693 | 0.584 | 0.729 |
| `:` | 0.307 | 0.616 | 0.294 | 0.550 | 0.312 | 0.609 |
| `?` | 0.635 | 0.846 | 0.563 | 0.832 | 0.638 | 0.846 |
| `!` | 0.329 | 0.526 | 0.363 | 0.492 | 0.331 | 0.523 |

### Independent public test sets

Human references, never used for training. Cells: punctuation micro-F1 / joint acc. VietPunc has no capital letters, so its joint acc counts punctuation only.

| Test set | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| UD Vietnamese-VTB test | 0.710 / 0.930 | 0.766 / 0.943 | 0.710 / 0.926 | 0.737 / 0.938 | 0.709 / 0.930 | 0.767 / 0.943 |
| UD Vietnamese-TueCL test | 0.719 / 0.949 | 0.734 / 0.948 | 0.719 / 0.949 | 0.725 / 0.949 | 0.717 / 0.948 | 0.738 / 0.948 |
| VietPunc News (first 2000) | 0.745 / 0.844 | 0.788 / 0.838 | 0.731 / 0.837 | 0.757 / 0.836 | 0.745 / 0.844 | 0.788 / 0.838 |
| VietPunc Novels (first 2000) | 0.608 / 0.869 | 0.673 / 0.858 | 0.613 / 0.861 | 0.642 / 0.856 | 0.610 / 0.869 | 0.674 / 0.858 |
| JointCapPunc test (first 2000) | 0.635 / 0.920 | 0.662 / 0.922 | 0.616 / 0.914 | 0.624 / 0.917 | 0.633 / 0.920 | 0.661 / 0.922 |

Odd input (emoji, URLs, code, HTML, Chinese characters, digits only, empty, one phrase repeated 600 times), crashes / changed content: v1.0.0 base 0/0, lite 0/0, max 0/0; v1.1.0 base 0/0, lite 0/0, max 0/0.

### Size, parameters, speed and memory

The complete `restore()` call, each model in a fresh process.

|  | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| file size (MB) | 6.11 | 7.25 | 2.25 | 2.30 | 23.86 | 28.27 |
| precision | INT8 | INT8 | INT8 | INT8 | FP32 | FP32 |
| parameters | 5,958,955 | 7,070,763 | 2,154,235 | 2,191,867 | 5,958,955 | 7,070,763 |
| short sentence, median (ms) | 0.48 | 0.43 | 0.28 | 0.23 | 1.06 | 1.51 |
| web paragraph (ms) | 3.5 | 2.9 | 1.8 | 1.3 | 7.4 | 8.5 |
| syllables per second | 29,332 | 35,533 | 57,656 | 80,819 | 13,781 | 11,939 |
| cold start (s) | 0.08 | 0.11 | 0.07 | 0.09 | 0.09 | 0.16 |
| peak RAM (MB) | 84 | 88 | 74 | 74 | 120 | 132 |

### Numbers that got worse

Counted at three decimals. Size, speed and RAM count when the difference is more than 5%.

52 of the 315 compared numbers are worse in v1.1.0 than in v1.0.0:

- max, cold start (s): 0.09, now 0.16
- max, short sentence, median (ms): 1.06, now 1.51
- base, cold start (s): 0.08, now 0.11
- lite, long: paragraphs labelled by viBERT-CAPU, exact: 0.402, now 0.275
- max, long: paragraphs labelled by viBERT-CAPU, exact: 0.417, now 0.304
- lite, cold start (s): 0.07, now 0.09
- base, long: paragraphs labelled by viBERT-CAPU, exact: 0.412, now 0.306
- max, wiki2: Wikipedia sentences, set 2, exact: 0.330, now 0.265
- base, wiki2: Wikipedia sentences, set 2, exact: 0.331, now 0.267
- base, file size (MB): 6.11, now 7.25
- max, file size (MB): 23.86, now 28.27
- lite, wiki: Wikipedia sentences, set 1, punctuation macro-F1: 0.578, now 0.472
- max, web paragraph (ms): 7.4, now 8.5
- lite, wiki2: Wikipedia sentences, set 2, exact: 0.276, now 0.235
- max, syllables per second: 13,781, now 11,939
- max, peak RAM (MB): 120, now 132
- base, wikibig: Wikipedia, held-out articles, sentences, punctuation macro-F1: 0.580, now 0.536
- max, wikibig: Wikipedia, held-out articles, sentences, punctuation macro-F1: 0.580, now 0.536
- lite, wiki: Wikipedia sentences, set 1, exact: 0.301, now 0.284
- lite, long: paragraphs labelled by viBERT-CAPU, punctuation macro-F1: 0.621, now 0.590
- lite, wiki2: Wikipedia sentences, set 2, punctuation macro-F1: 0.506, now 0.483
- max, wiki2: Wikipedia sentences, set 2, punctuation macro-F1: 0.521, now 0.498
- base, wiki2: Wikipedia sentences, set 2, punctuation macro-F1: 0.520, now 0.498
- lite, gold: hand-written sentences, exact: 0.960, now 0.920
- lite, gold: hand-written sentences, punctuation macro-F1: 0.950, now 0.911
- lite, hand-written sentences (25), punctuation F1: 0.982, now 0.947
- lite, silver: held-out sentences labelled by viBERT-CAPU, punctuation macro-F1: 0.772, now 0.756
- base, silver: held-out sentences labelled by viBERT-CAPU, punctuation macro-F1: 0.798, now 0.786
- max, hard sentences, set 3 (46), comma F1: 0.800, now 0.788
- max, VietPunc Novels (first 2000), joint acc: 0.869, now 0.858
- base, VietPunc Novels (first 2000), joint acc: 0.869, now 0.858
- lite, long: paragraphs labelled by viBERT-CAPU, joint acc: 0.942, now 0.931
- lite, wikibig: Wikipedia, held-out articles, sentences, punctuation macro-F1: 0.532, now 0.526
- max, silver: held-out sentences labelled by viBERT-CAPU, punctuation macro-F1: 0.795, now 0.787
- base, wiki: Wikipedia sentences, set 1, exact: 0.328, now 0.324
- lite, arbitrary line breaks, default call, word acc: 0.783, now 0.775
- base, arbitrary line breaks, default call, word acc: 0.790, now 0.782
- max, arbitrary line breaks, default call, word acc: 0.789, now 0.782
- max, long: paragraphs labelled by viBERT-CAPU, joint acc: 0.945, now 0.938
- base, long: paragraphs labelled by viBERT-CAPU, joint acc: 0.945, now 0.938
- lite, hand-written sentences (25), word acc: 0.996, now 0.989
- lite, gold: hand-written sentences, joint acc: 0.996, now 0.989
- base, VietPunc News (first 2000), joint acc: 0.844, now 0.838
- max, VietPunc News (first 2000), joint acc: 0.844, now 0.838
- lite, VietPunc Novels (first 2000), joint acc: 0.861, now 0.856
- lite, wiki2: Wikipedia sentences, set 2, joint acc: 0.910, now 0.905
- base, wiki2: Wikipedia sentences, set 2, joint acc: 0.919, now 0.914
- max, wiki2: Wikipedia sentences, set 2, joint acc: 0.919, now 0.914
- lite, VietPunc News (first 2000), joint acc: 0.837, now 0.836
- lite, ASR fillers (ờ, à, ừm), word acc: 0.898, now 0.897
- base, UD Vietnamese-TueCL test, joint acc: 0.949, now 0.948
- lite, wiki: Wikipedia sentences, set 1, joint acc: 0.922, now 0.921
