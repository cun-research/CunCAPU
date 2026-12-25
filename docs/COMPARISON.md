# CunCAPU v1.2.0: comparison

Two comparisons: with other public models that work on Vietnamese, and with the previous version. Same machine, same input (reference text in lowercase without punctuation), same scorer, CPU, 1 thread.

## Other models: speed, size and memory

| Model | File size | Cold start | Short sentence (median) | Paragraph | Throughput | Peak RAM |
|---|---:|---:|---:|---:|---:|---:|
| CunCAPU base (INT8) | 7.25 MB | 0.08 s | 0.44 ms | 2.8 ms | 36,019 syll/s | 89 MB |
| CunCAPU lite (INT8) | 2.30 MB | 0.05 s | 0.24 ms | 1.3 ms | 78,283 syll/s | 75 MB |
| CunCAPU max (FP32) | 28.27 MB | 0.11 s | 1.36 ms | 8.0 ms | 12,540 syll/s | 133 MB |
| viBERT-CAPU INT8 | 115.71 MB | 1.04 s | 24.28 ms | 151.7 ms | 669 syll/s | 261 MB |
| viBERT-CAPU FP32 | 459.45 MB | 3.12 s | 72.41 ms | 436.2 ms | 232 syll/s | 628 MB |

## Other models: accuracy on unseen text

Cells: word acc / punctuation F1 / comma F1.

| Model | hand-written sentences | essays | Wikipedia paragraphs | web paragraphs |
|---|---:|---:|---:|---:|
| CunCAPU base (INT8) | 0.992 / 1.000 / 1.000 | 0.941 / 0.711 / 0.698 | 0.936 / 0.737 / 0.649 | 0.937 / 0.707 / 0.643 |
| CunCAPU lite (INT8) | 0.984 / 0.880 / 1.000 | 0.925 / 0.628 / 0.635 | 0.923 / 0.685 / 0.594 | 0.925 / 0.645 / 0.586 |
| CunCAPU max (FP32) | 0.992 / 1.000 / 1.000 | 0.939 / 0.704 / 0.693 | 0.937 / 0.740 / 0.652 | 0.937 / 0.704 / 0.641 |
| viBERT-CAPU INT8 | 0.971 / 0.875 / 0.800 | 0.927 / 0.663 / 0.740 | 0.880 / 0.611 / 0.608 | 0.917 / 0.592 / 0.617 |
| viBERT-CAPU FP32 | 0.959 / 0.833 / 0.800 | 0.930 / 0.673 / 0.765 | 0.902 / 0.625 / 0.618 | 0.922 / 0.612 / 0.631 |

## Where CunCAPU is ahead

- CunCAPU base (INT8) against viBERT-CAPU INT8: file 16x smaller, paragraph 54x faster, 2.9x less RAM.
- CunCAPU base (INT8) against viBERT-CAPU FP32: file 63x smaller, paragraph 156x faster, 7.1x less RAM.
- CunCAPU base (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.992 against 0.971; punctuation F1 1.000 against 0.875; comma F1 1.000 against 0.800.
- CunCAPU base (INT8) and viBERT-CAPU FP32, essays: word acc 0.941 against 0.930; punctuation F1 0.711 against 0.673.
- CunCAPU base (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.936 against 0.902; punctuation F1 0.737 against 0.625; comma F1 0.649 against 0.618.
- CunCAPU base (INT8) and viBERT-CAPU FP32, web paragraphs: word acc 0.937 against 0.922; punctuation F1 0.707 against 0.612; comma F1 0.643 against 0.631.
- CunCAPU lite (INT8) against viBERT-CAPU INT8: file 50x smaller, paragraph 117x faster, 3.5x less RAM.
- CunCAPU lite (INT8) against viBERT-CAPU FP32: file 200x smaller, paragraph 336x faster, 8.4x less RAM.
- CunCAPU lite (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.984 against 0.971; punctuation F1 0.880 against 0.875; comma F1 1.000 against 0.800.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.923 against 0.902; punctuation F1 0.685 against 0.625.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, web paragraphs: punctuation F1 0.645 against 0.612.
- CunCAPU max (FP32) against viBERT-CAPU INT8: file 4x smaller, paragraph 19x faster, 2.0x less RAM.
- CunCAPU max (FP32) against viBERT-CAPU FP32: file 16x smaller, paragraph 55x faster, 4.7x less RAM.
- CunCAPU max (FP32) and viBERT-CAPU INT8, hand-written sentences: word acc 0.992 against 0.971; punctuation F1 1.000 against 0.875; comma F1 1.000 against 0.800.
- CunCAPU max (FP32) and viBERT-CAPU FP32, essays: word acc 0.939 against 0.930; punctuation F1 0.704 against 0.673.
- CunCAPU max (FP32) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.937 against 0.902; punctuation F1 0.740 against 0.625; comma F1 0.652 against 0.618.
- CunCAPU max (FP32) and viBERT-CAPU FP32, web paragraphs: word acc 0.937 against 0.922; punctuation F1 0.704 against 0.612; comma F1 0.641 against 0.631.
- It runs offline on a CPU without a server. One ONNX file and `vocab.json` are enough for Python, Node, browsers, Rust, C# and Java.

## Where other models are ahead

- CunCAPU base (INT8) and viBERT-CAPU FP32, essays: comma F1 0.698 against 0.765.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, essays: punctuation F1 0.628 against 0.673; comma F1 0.635 against 0.765.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: comma F1 0.594 against 0.618.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, web paragraphs: comma F1 0.586 against 0.631.
- CunCAPU max (FP32) and viBERT-CAPU FP32, essays: comma F1 0.693 against 0.765.

## Known limits

- Commas are the hardest mark on long text: F1 of base is 0.64 to 0.70. Human writers disagree on many commas too.
- `:` `?` `!` are harder than the period. F1 of base on web text that has them: `:` 0.63, `?` 0.85, `!` 0.50.
- There is no own label for `;` and `…`: the model writes `,` where a `;` would be, and keeps a `;` or `…` that is already there.
- Text typed without diacritics loses many cues: punctuation F1 0.65, with diacritics 0.72.
- By default the code detects lines that were wrapped in the middle of a sentence (subtitles, speech recognition, wrapped text) and reads them together. If you know the layout, pass `join_lines=True` or `False`: the detection can be wrong on lists and poems without marks.
- A short single line can be a heading, so about 5% of short complete sentences come back without their period. If the input is always complete sentences, pass `ensure_final_period=True`.
- Confidence scores are not calibrated. CDATA and HTML are not protected.

## v1.2.0 compared with v1.1.0

The v1.1.0 and v1.2.0 columns were measured on the same machine with the same scorer, CPU, 1 thread. v1.1.0 was measured again for this comparison. A number that got worse is shown as it is.

### End to end: `restore()` on unseen text

Input is the reference text in lowercase without punctuation. The output is compared token by token (case and mark). Cells: word acc / punctuation F1 / comma F1.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| hand-written sentences (25) | 0.996 / 1.000 / 1.000 | 0.992 / 1.000 / 1.000 | 0.988 / 0.941 / 1.000 | 0.984 / 0.880 / 1.000 | 0.996 / 1.000 / 1.000 | 0.992 / 1.000 / 1.000 |
| hard sentences, set 1 (31) | 0.952 / 0.792 / 0.600 | 0.952 / 0.792 / 0.621 | 0.955 / 0.818 / 0.690 | 0.961 / 0.831 / 0.581 | 0.952 / 0.792 / 0.600 | 0.953 / 0.792 / 0.621 |
| hard sentences, set 3 (46) | 0.950 / 0.834 / 0.759 | 0.953 / 0.847 / 0.714 | 0.940 / 0.782 / 0.654 | 0.948 / 0.809 / 0.704 | 0.950 / 0.834 / 0.759 | 0.953 / 0.847 / 0.714 |
| hard sentences, set 4 (32) | 0.978 / 0.881 / 0.815 | 0.980 / 0.891 / 0.846 | 0.965 / 0.829 / 0.667 | 0.968 / 0.836 / 0.593 | 0.975 / 0.870 / 0.815 | 0.980 / 0.891 / 0.846 |
| 6 essays, paragraphs (28) | 0.938 / 0.697 / 0.705 | 0.941 / 0.711 / 0.698 | 0.928 / 0.651 / 0.654 | 0.925 / 0.628 / 0.635 | 0.938 / 0.697 / 0.705 | 0.939 / 0.704 / 0.693 |
| Wikipedia, held-out articles, paragraphs (300) | 0.935 / 0.726 / 0.634 | 0.936 / 0.737 / 0.649 | 0.921 / 0.672 / 0.573 | 0.923 / 0.685 / 0.594 | 0.935 / 0.727 / 0.634 | 0.937 / 0.740 / 0.652 |
| web, FineWeb-2 test split, paragraphs (300) | 0.931 / 0.673 / 0.622 | 0.937 / 0.707 / 0.643 | 0.920 / 0.625 / 0.561 | 0.925 / 0.645 / 0.586 | 0.930 / 0.672 / 0.621 | 0.937 / 0.704 / 0.641 |

### Hard and unusual input

Held-out web, Wikipedia and essay paragraphs, changed the way real users send them. Cells: word acc / punctuation F1.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| lowercase, no punctuation | 0.933 / 0.692 | 0.938 / 0.717 | 0.921 / 0.638 | 0.923 / 0.651 | 0.933 / 0.690 | 0.938 / 0.715 |
| typed without diacritics | 0.914 / 0.609 | 0.923 / 0.655 | 0.899 / 0.530 | 0.905 / 0.569 | 0.914 / 0.612 | 0.923 / 0.653 |
| ALL CAPS | 0.933 / 0.692 | 0.938 / 0.715 | 0.921 / 0.636 | 0.924 / 0.655 | 0.933 / 0.690 | 0.938 / 0.716 |
| Title Case Every Word | 0.933 / 0.692 | 0.938 / 0.717 | 0.921 / 0.638 | 0.923 / 0.654 | 0.933 / 0.690 | 0.938 / 0.714 |
| half of the punctuation already present | 0.952 / 0.804 | 0.955 / 0.820 | 0.946 / 0.790 | 0.948 / 0.796 | 0.952 / 0.805 | 0.955 / 0.821 |
| arbitrary line breaks, default call | 0.788 / 0.334 | 0.933 / 0.703 | 0.779 / 0.302 | 0.916 / 0.628 | 0.788 / 0.333 | 0.933 / 0.700 |
| arbitrary line breaks, `join_lines=True` | 0.933 / 0.692 | 0.938 / 0.717 | 0.921 / 0.638 | 0.923 / 0.651 | 0.933 / 0.690 | 0.938 / 0.715 |
| ASR fillers (ờ, à, ừm) | 0.911 / 0.576 | 0.930 / 0.677 | 0.897 / 0.527 | 0.917 / 0.618 | 0.911 / 0.577 | 0.930 / 0.677 |
| English words mixed in | 0.921 / 0.633 | 0.927 / 0.666 | 0.911 / 0.584 | 0.914 / 0.601 | 0.921 / 0.635 | 0.927 / 0.664 |
| teencode / typos | 0.924 / 0.670 | 0.928 / 0.692 | 0.910 / 0.609 | 0.914 / 0.633 | 0.924 / 0.669 | 0.927 / 0.688 |
| 10 paragraphs in one 2,000+ syllable line | 0.922 / 0.639 | 0.930 / 0.679 | 0.909 / 0.585 | 0.913 / 0.603 | 0.923 / 0.642 | 0.930 / 0.681 |
| correct human text stays unchanged (share of paragraphs) | 0.764 | 0.789 | 0.774 | 0.783 | 0.764 | 0.783 |
| a second `restore()` changes nothing (share of paragraphs) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

### Label level, all test sets

The models alone, both versions with the same surrounding code. Cells: joint acc (mark and case both right) / punctuation macro-F1 / sentence exact. On paragraphs an exact match is rare.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| gold: hand-written sentences | 0.996 / 1.000 / 0.957 | 0.992 / 1.000 / 0.913 | 0.988 / 0.987 / 0.913 | 0.984 / 0.962 / 0.826 | 0.996 / 1.000 / 0.957 | 0.992 / 1.000 / 0.913 |
| silver: held-out sentences labelled by viBERT-CAPU | 0.980 / 0.768 / 0.770 | 0.981 / 0.801 / 0.777 | 0.977 / 0.731 / 0.740 | 0.978 / 0.759 / 0.736 | 0.981 / 0.769 / 0.773 | 0.981 / 0.797 / 0.775 |
| wiki: Wikipedia sentences, set 1 | 0.931 / 0.714 / 0.330 | 0.934 / 0.749 / 0.370 | 0.923 / 0.655 / 0.291 | 0.925 / 0.711 / 0.318 | 0.931 / 0.715 / 0.330 | 0.934 / 0.743 / 0.370 |
| wiki2: Wikipedia sentences, set 2 | 0.913 / 0.744 / 0.287 | 0.920 / 0.793 / 0.351 | 0.905 / 0.720 / 0.260 | 0.909 / 0.742 / 0.317 | 0.913 / 0.745 / 0.284 | 0.920 / 0.796 / 0.355 |
| long: paragraphs labelled by viBERT-CAPU | 0.930 / 0.791 / 0.569 | 0.933 / 0.817 / 0.572 | 0.925 / 0.762 / 0.506 | 0.928 / 0.775 / 0.526 | 0.929 / 0.790 / 0.560 | 0.932 / 0.814 / 0.578 |
| frozen: hard sentences, set 1 | 0.949 / 0.939 / 0.400 | 0.946 / 0.940 / 0.400 | 0.950 / 0.944 / 0.467 | 0.955 / 0.954 / 0.433 | 0.949 / 0.939 / 0.400 | 0.947 / 0.940 / 0.433 |
| frozen3: hard sentences, set 3 | 0.950 / 0.893 / 0.500 | 0.953 / 0.892 / 0.523 | 0.940 / 0.847 / 0.386 | 0.948 / 0.874 / 0.523 | 0.950 / 0.893 / 0.500 | 0.953 / 0.892 / 0.523 |
| frozen4: hard sentences, set 4 | 0.978 / 0.947 / 0.750 | 0.980 / 0.955 / 0.688 | 0.965 / 0.953 / 0.531 | 0.968 / 0.955 / 0.625 | 0.975 / 0.946 / 0.719 | 0.980 / 0.955 / 0.688 |
| wikibig: Wikipedia, held-out articles, sentences | 0.948 / 0.803 / 0.371 | 0.949 / 0.814 / 0.388 | 0.941 / 0.790 / 0.343 | 0.941 / 0.794 / 0.333 | 0.948 / 0.804 / 0.372 | 0.949 / 0.815 / 0.383 |
| wikipara: Wikipedia, held-out articles, paragraphs | 0.935 / 0.775 / 0.066 | 0.937 / 0.800 / 0.085 | 0.923 / 0.747 / 0.058 | 0.925 / 0.751 / 0.057 | 0.935 / 0.776 / 0.067 | 0.938 / 0.802 / 0.083 |
| webtest: web, FineWeb-2 test split, sentences | 0.951 / 0.717 / 0.411 | 0.952 / 0.727 / 0.410 | 0.946 / 0.700 / 0.380 | 0.945 / 0.691 / 0.375 | 0.951 / 0.718 / 0.410 | 0.952 / 0.726 / 0.410 |
| webpara: web, FineWeb-2 test split, paragraphs | 0.933 / 0.630 / 0.031 | 0.938 / 0.657 / 0.039 | 0.923 / 0.583 / 0.026 | 0.927 / 0.609 / 0.025 | 0.933 / 0.632 / 0.032 | 0.938 / 0.655 / 0.039 |
| webmarks: web text with `?` `!` `:` | 0.922 / 0.716 / 0.247 | 0.925 / 0.722 / 0.256 | 0.914 / 0.682 / 0.230 | 0.915 / 0.684 / 0.227 | 0.922 / 0.713 / 0.246 | 0.926 / 0.723 / 0.256 |
| headings: Wikipedia headings (no final mark) | 0.766 / 0.585 / 0.018 | 0.911 / 0.671 / 0.706 | 0.759 / 0.515 / 0.000 | 0.888 / 0.598 / 0.626 | 0.766 / 0.591 / 0.020 | 0.910 / 0.664 / 0.709 |
| webheadings: web headings (no final mark) | 0.813 / 0.738 / 0.006 | 0.886 / 0.705 / 0.472 | 0.808 / 0.690 / 0.001 | 0.869 / 0.644 / 0.378 | 0.813 / 0.732 / 0.007 | 0.886 / 0.703 / 0.473 |
| unfinished: unfinished sentences (no final mark) | 0.899 / 0.499 / 0.030 | 0.920 / 0.561 / 0.262 | 0.891 / 0.470 / 0.010 | 0.907 / 0.485 / 0.198 | 0.899 / 0.498 / 0.029 | 0.920 / 0.565 / 0.264 |

### Each mark on web text with `?` `!` `:` (webmarks)

Cells: F1 of the mark.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| `,` | 0.595 | 0.621 | 0.543 | 0.562 | 0.592 | 0.621 |
| `.` | 0.730 | 0.736 | 0.693 | 0.701 | 0.729 | 0.738 |
| `:` | 0.616 | 0.630 | 0.550 | 0.572 | 0.609 | 0.633 |
| `?` | 0.846 | 0.854 | 0.832 | 0.822 | 0.846 | 0.852 |
| `!` | 0.526 | 0.505 | 0.492 | 0.465 | 0.523 | 0.507 |

### Independent public test sets

Human references, never used for training. Cells: punctuation micro-F1 / joint acc. VietPunc has no capital letters, so its joint acc counts punctuation only.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| UD Vietnamese-VTB test | 0.766 / 0.943 | 0.751 / 0.941 | 0.737 / 0.938 | 0.717 / 0.932 | 0.767 / 0.943 | 0.749 / 0.940 |
| UD Vietnamese-TueCL test | 0.734 / 0.948 | 0.743 / 0.950 | 0.725 / 0.949 | 0.701 / 0.944 | 0.738 / 0.948 | 0.741 / 0.950 |
| VietPunc News (first 2000) | 0.788 / 0.838 | 0.784 / 0.837 | 0.757 / 0.836 | 0.756 / 0.835 | 0.788 / 0.838 | 0.785 / 0.838 |
| VietPunc Novels (first 2000) | 0.673 / 0.858 | 0.643 / 0.854 | 0.642 / 0.856 | 0.621 / 0.854 | 0.674 / 0.858 | 0.642 / 0.854 |
| JointCapPunc test (first 2000) | 0.662 / 0.922 | 0.669 / 0.921 | 0.624 / 0.917 | 0.638 / 0.916 | 0.661 / 0.922 | 0.669 / 0.921 |

### Text from other domains

26 sets, 6,727 texts from sources that are not in the training data, chosen before training and never used for training. One setting, how readily a single line ends without a mark, was fitted on development data and fitted again after a first look at these results. The texts are not published because some sources have no clear license. Cells: word acc / punctuation F1. In headings and unfinished sentences the right answer has no final mark.

| Test set | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| mean of the 26 sets | 0.897 / 0.589 | 0.913 / 0.629 | 0.889 / 0.550 | 0.902 / 0.577 | 0.897 / 0.589 | 0.913 / 0.628 |
| bible: Bible | 0.878 / 0.514 | 0.888 / 0.573 | 0.862 / 0.441 | 0.868 / 0.486 | 0.878 / 0.515 | 0.888 / 0.572 |
| court: court rulings | 0.878 / 0.569 | 0.925 / 0.680 | 0.862 / 0.508 | 0.914 / 0.632 | 0.878 / 0.571 | 0.925 / 0.679 |
| law: statutes | 0.957 / 0.765 | 0.966 / 0.816 | 0.948 / 0.704 | 0.950 / 0.722 | 0.957 / 0.771 | 0.966 / 0.811 |
| health: health questions and answers | 0.941 / 0.692 | 0.946 / 0.722 | 0.932 / 0.647 | 0.935 / 0.656 | 0.941 / 0.692 | 0.947 / 0.722 |
| medspeech: medical speech transcripts | 0.950 / 0.766 | 0.948 / 0.750 | 0.942 / 0.735 | 0.942 / 0.729 | 0.949 / 0.760 | 0.949 / 0.749 |
| spoken: spoken language | 0.934 / 0.674 | 0.935 / 0.665 | 0.929 / 0.649 | 0.930 / 0.644 | 0.933 / 0.672 | 0.935 / 0.666 |
| speech: read speech | 0.943 / 0.703 | 0.948 / 0.717 | 0.938 / 0.657 | 0.939 / 0.669 | 0.943 / 0.705 | 0.948 / 0.721 |
| talks: talks | 0.915 / 0.593 | 0.918 / 0.610 | 0.907 / 0.550 | 0.908 / 0.558 | 0.915 / 0.590 | 0.919 / 0.611 |
| dialog: dialogue in novels, dashes kept | 0.845 / 0.466 | 0.847 / 0.480 | 0.839 / 0.446 | 0.837 / 0.449 | 0.846 / 0.466 | 0.846 / 0.475 |
| quotes: novels, quotes kept | 0.899 / 0.553 | 0.908 / 0.585 | 0.891 / 0.525 | 0.894 / 0.520 | 0.899 / 0.555 | 0.908 / 0.584 |
| novel: novels | 0.876 / 0.532 | 0.882 / 0.547 | 0.864 / 0.479 | 0.868 / 0.474 | 0.875 / 0.529 | 0.883 / 0.552 |
| long: long chapters | 0.889 / 0.519 | 0.898 / 0.565 | 0.877 / 0.460 | 0.881 / 0.483 | 0.889 / 0.518 | 0.898 / 0.567 |
| verse: poems | 0.842 / 0.379 | 0.816 / 0.261 | 0.838 / 0.357 | 0.807 / 0.236 | 0.842 / 0.381 | 0.818 / 0.261 |
| school: school essays and lessons | 0.884 / 0.580 | 0.892 / 0.612 | 0.875 / 0.558 | 0.873 / 0.543 | 0.885 / 0.584 | 0.892 / 0.612 |
| comments: product comments | 0.842 / 0.526 | 0.853 / 0.565 | 0.838 / 0.506 | 0.842 / 0.525 | 0.841 / 0.523 | 0.852 / 0.563 |
| codeswitch: English words mixed in | 0.919 / 0.665 | 0.923 / 0.678 | 0.912 / 0.633 | 0.917 / 0.654 | 0.919 / 0.660 | 0.922 / 0.675 |
| mixedcase: names such as iPhone | 0.911 / 0.725 | 0.912 / 0.720 | 0.907 / 0.696 | 0.906 / 0.683 | 0.911 / 0.726 | 0.913 / 0.716 |
| numbers: many numbers | 0.922 / 0.676 | 0.934 / 0.710 | 0.915 / 0.655 | 0.930 / 0.690 | 0.922 / 0.677 | 0.935 / 0.707 |
| questions: questions | 0.968 / 0.885 | 0.968 / 0.884 | 0.960 / 0.851 | 0.963 / 0.851 | 0.967 / 0.880 | 0.969 / 0.889 |
| tatoeba: short everyday sentences | 0.987 / 0.942 | 0.976 / 0.871 | 0.979 / 0.897 | 0.976 / 0.877 | 0.987 / 0.945 | 0.975 / 0.861 |
| enumeration: enumerations | 0.890 / 0.697 | 0.899 / 0.733 | 0.875 / 0.632 | 0.887 / 0.680 | 0.889 / 0.694 | 0.899 / 0.733 |
| bullets: lists, markers kept | 0.929 / 0.651 | 0.939 / 0.687 | 0.920 / 0.598 | 0.928 / 0.620 | 0.929 / 0.652 | 0.939 / 0.685 |
| headings: headings (no final mark) | 0.820 / 0.121 | 0.926 / 0.369 | 0.818 / 0.105 | 0.904 / 0.245 | 0.821 / 0.121 | 0.922 / 0.351 |
| unfinished: unfinished sentences (no final mark) | 0.855 / 0.321 | 0.901 / 0.437 | 0.849 / 0.287 | 0.890 / 0.384 | 0.856 / 0.325 | 0.902 / 0.439 |
| wrapped: wrapped lines, default call | 0.766 / 0.277 | 0.892 / 0.552 | 0.761 / 0.251 | 0.878 / 0.480 | 0.766 / 0.279 | 0.892 / 0.551 |
| wrapped_join: wrapped lines, `join_lines=True` | 0.876 / 0.514 | 0.899 / 0.572 | 0.869 / 0.477 | 0.886 / 0.503 | 0.877 / 0.517 | 0.899 / 0.572 |

Odd input (emoji, URLs, code, HTML, Chinese characters, digits only, empty, one phrase repeated 600 times), crashes / changed content: v1.1.0 base 0/0, lite 0/0, max 0/0; v1.2.0 base 0/0, lite 0/0, max 0/0.

### Size, parameters, speed and memory

The complete `restore()` call, each model in a fresh process.

|  | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| file size (MB) | 7.25 | 7.25 | 2.30 | 2.30 | 28.27 | 28.27 |
| precision | INT8 | INT8 | INT8 | INT8 | FP32 | FP32 |
| parameters | 7,070,763 | 7,070,763 | 2,191,867 | 2,191,867 | 7,070,763 | 7,070,763 |
| short sentence, median (ms) | 0.41 | 0.44 | 0.23 | 0.24 | 1.51 | 1.36 |
| web paragraph (ms) | 2.8 | 2.8 | 1.2 | 1.3 | 8.0 | 8.0 |
| syllables per second | 36,108 | 36,019 | 80,863 | 78,283 | 12,492 | 12,540 |
| cold start (s) | 0.09 | 0.08 | 0.07 | 0.05 | 0.08 | 0.11 |
| peak RAM (MB) | 89 | 89 | 74 | 75 | 133 | 133 |

### Numbers that got worse

Counted at three decimals. Size, speed and RAM count when the difference is more than 5%.

97 of the 504 compared numbers are worse in v1.2.0 than in v1.1.0:

- max, cold start (s): 0.08, now 0.11
- lite, verse: poems, punctuation F1: 0.357, now 0.236
- max, verse: poems, punctuation F1: 0.381, now 0.261
- base, verse: poems, punctuation F1: 0.379, now 0.261
- lite, hard sentences, set 1 (31), comma F1: 0.690, now 0.581
- lite, hard sentences, set 4 (32), comma F1: 0.667, now 0.593
- lite, gold: hand-written sentences, exact: 0.913, now 0.826
- max, tatoeba: short everyday sentences, punctuation F1: 0.945, now 0.861
- lite, web paragraph (ms): 1.2, now 1.3
- base, frozen4: hard sentences, set 4, exact: 0.750, now 0.688
- base, tatoeba: short everyday sentences, punctuation F1: 0.942, now 0.871
- base, short sentence, median (ms): 0.41, now 0.44
- lite, frozen: hard sentences, set 1, exact: 0.467, now 0.433
- lite, webheadings: web headings (no final mark), punctuation macro-F1: 0.690, now 0.644
- lite, hand-written sentences (25), punctuation F1: 0.941, now 0.880
- max, hard sentences, set 3 (46), comma F1: 0.759, now 0.714
- base, hard sentences, set 3 (46), comma F1: 0.759, now 0.714
- lite, `!`, F1: 0.492, now 0.465
- lite, webpara: web, FineWeb-2 test split, paragraphs, exact: 0.026, now 0.025
- max, VietPunc Novels (first 2000), punctuation micro-F1: 0.674, now 0.642
- max, gold: hand-written sentences, exact: 0.957, now 0.913
- base, gold: hand-written sentences, exact: 0.957, now 0.913
- base, VietPunc Novels (first 2000), punctuation micro-F1: 0.673, now 0.643
- base, webheadings: web headings (no final mark), punctuation macro-F1: 0.738, now 0.705
- max, frozen4: hard sentences, set 4, exact: 0.719, now 0.688
- base, `!`, F1: 0.526, now 0.505
- max, webheadings: web headings (no final mark), punctuation macro-F1: 0.732, now 0.703
- lite, verse: poems, word acc: 0.838, now 0.807
- lite, 6 essays, paragraphs (28), punctuation F1: 0.651, now 0.628
- lite, VietPunc Novels (first 2000), punctuation micro-F1: 0.642, now 0.621
- lite, UD Vietnamese-TueCL test, punctuation micro-F1: 0.725, now 0.701
- lite, wikipara: Wikipedia, held-out articles, paragraphs, exact: 0.058, now 0.057
- base, verse: poems, word acc: 0.842, now 0.816
- max, `!`, F1: 0.523, now 0.507
- lite, 6 essays, paragraphs (28), comma F1: 0.654, now 0.635
- lite, wikibig: Wikipedia, held-out articles, sentences, exact: 0.343, now 0.333
- max, verse: poems, word acc: 0.842, now 0.818
- lite, school: school essays and lessons, punctuation F1: 0.558, now 0.543
- lite, UD Vietnamese-VTB test, punctuation micro-F1: 0.737, now 0.717
- lite, gold: hand-written sentences, punctuation macro-F1: 0.987, now 0.962
- max, UD Vietnamese-VTB test, punctuation micro-F1: 0.767, now 0.749
- lite, tatoeba: short everyday sentences, punctuation F1: 0.897, now 0.877
- base, medspeech: medical speech transcripts, punctuation F1: 0.766, now 0.750
- base, UD Vietnamese-VTB test, punctuation micro-F1: 0.766, now 0.751
- lite, mixedcase: names such as iPhone, punctuation F1: 0.696, now 0.683
- max, 6 essays, paragraphs (28), comma F1: 0.705, now 0.693
- max, mixedcase: names such as iPhone, punctuation F1: 0.726, now 0.716
- max, medspeech: medical speech transcripts, punctuation F1: 0.760, now 0.749
- lite, webmarks: web text with `?` `!` `:`, exact: 0.230, now 0.227
- lite, webtest: web, FineWeb-2 test split, sentences, exact: 0.380, now 0.375
- base, spoken: spoken language, punctuation F1: 0.674, now 0.665
- max, tatoeba: short everyday sentences, word acc: 0.987, now 0.975
- lite, webtest: web, FineWeb-2 test split, sentences, punctuation macro-F1: 0.700, now 0.691
- lite, `?`, F1: 0.832, now 0.822
- base, tatoeba: short everyday sentences, word acc: 0.987, now 0.976
- lite, quotes: novels, quotes kept, punctuation F1: 0.525, now 0.520
- base, 6 essays, paragraphs (28), comma F1: 0.705, now 0.698
- max, spoken: spoken language, punctuation F1: 0.672, now 0.666
- lite, novel: novels, punctuation F1: 0.479, now 0.474
- lite, medspeech: medical speech transcripts, punctuation F1: 0.735, now 0.729
- lite, spoken: spoken language, punctuation F1: 0.649, now 0.644
- base, mixedcase: names such as iPhone, punctuation F1: 0.725, now 0.720
- lite, UD Vietnamese-VTB test, joint acc: 0.938, now 0.932
- base, VietPunc News (first 2000), punctuation micro-F1: 0.788, now 0.784
- lite, UD Vietnamese-TueCL test, joint acc: 0.949, now 0.944
- lite, silver: held-out sentences labelled by viBERT-CAPU, exact: 0.740, now 0.736
- max, VietPunc Novels (first 2000), joint acc: 0.858, now 0.854
- base, VietPunc Novels (first 2000), joint acc: 0.858, now 0.854
- max, hand-written sentences (25), word acc: 0.996, now 0.992
- max, gold: hand-written sentences, joint acc: 0.996, now 0.992
- base, hand-written sentences (25), word acc: 0.996, now 0.992
- base, gold: hand-written sentences, joint acc: 0.996, now 0.992
- lite, hand-written sentences (25), word acc: 0.988, now 0.984
- lite, gold: hand-written sentences, joint acc: 0.988, now 0.984
- max, VietPunc News (first 2000), punctuation micro-F1: 0.788, now 0.785
- lite, tatoeba: short everyday sentences, word acc: 0.979, now 0.976
- base, frozen: hard sentences, set 1, joint acc: 0.949, now 0.946
- lite, 6 essays, paragraphs (28), word acc: 0.928, now 0.925
- max, UD Vietnamese-VTB test, joint acc: 0.943, now 0.940
- base, UD Vietnamese-VTB test, joint acc: 0.943, now 0.941
- lite, VietPunc Novels (first 2000), joint acc: 0.856, now 0.854
- base, webtest: web, FineWeb-2 test split, sentences, exact: 0.411, now 0.410
- lite, dialog: dialogue in novels, dashes kept, word acc: 0.839, now 0.837
- lite, school: school essays and lessons, word acc: 0.875, now 0.873
- base, medspeech: medical speech transcripts, word acc: 0.950, now 0.948
- lite, VietPunc News (first 2000), punctuation micro-F1: 0.757, now 0.756
- max, frozen: hard sentences, set 1, joint acc: 0.949, now 0.947
- base, JointCapPunc test (first 2000), joint acc: 0.922, now 0.921
- lite, JointCapPunc test (first 2000), joint acc: 0.917, now 0.916
- max, JointCapPunc test (first 2000), joint acc: 0.922, now 0.921
- lite, VietPunc News (first 2000), joint acc: 0.836, now 0.835
- base, VietPunc News (first 2000), joint acc: 0.838, now 0.837
- base, questions: questions, punctuation F1: 0.885, now 0.884
- lite, mixedcase: names such as iPhone, word acc: 0.907, now 0.906
- max, frozen3: hard sentences, set 3, punctuation macro-F1: 0.893, now 0.892
- base, frozen3: hard sentences, set 3, punctuation macro-F1: 0.893, now 0.892
- lite, webtest: web, FineWeb-2 test split, sentences, joint acc: 0.946, now 0.945
