# CunCAPU v1.3.0: comparison

Two comparisons: with other public models that work on Vietnamese, and with the previous version. Same machine, same input (reference text in lowercase without punctuation), same scorer, CPU, 1 thread.

## Other models: speed, size and memory

| Model | File size | Cold start | Short sentence (median) | Paragraph | Throughput | Peak RAM |
|---|---:|---:|---:|---:|---:|---:|
| CunCAPU base (INT8) | 10.43 MB | 0.01 s | 0.23 ms | 2.1 ms | 47,511 syll/s | 53 MB |
| CunCAPU lite (INT8) | 3.36 MB | 0.01 s | 0.07 ms | 0.7 ms | 149,750 syll/s | 38 MB |
| CunCAPU max (INT8) | 19.20 MB | 0.03 s | 0.63 ms | 5.8 ms | 17,451 syll/s | 69 MB |
| viBERT-CAPU INT8 | 115.71 MB | 1.04 s | 24.28 ms | 151.7 ms | 669 syll/s | 261 MB |
| viBERT-CAPU FP32 | 459.45 MB | 3.12 s | 72.41 ms | 436.2 ms | 232 syll/s | 628 MB |

## Other models: accuracy on unseen text

Cells: word acc / punctuation F1 / comma F1.

| Model | hand-written sentences | essays | Wikipedia paragraphs | web paragraphs |
|---|---:|---:|---:|---:|
| CunCAPU base (INT8) | 0.988 / 0.936 / 1.000 | 0.935 / 0.691 / 0.703 | 0.936 / 0.744 / 0.665 | 0.935 / 0.705 / 0.651 |
| CunCAPU lite (INT8) | 0.984 / 0.939 / 1.000 | 0.926 / 0.644 / 0.649 | 0.922 / 0.693 / 0.608 | 0.923 / 0.647 / 0.596 |
| CunCAPU max (INT8) | 0.988 / 0.939 / 1.000 | 0.938 / 0.698 / 0.699 | 0.937 / 0.741 / 0.658 | 0.937 / 0.713 / 0.652 |
| viBERT-CAPU INT8 | 0.971 / 0.875 / 0.800 | 0.927 / 0.663 / 0.740 | 0.880 / 0.611 / 0.608 | 0.917 / 0.592 / 0.617 |
| viBERT-CAPU FP32 | 0.959 / 0.833 / 0.800 | 0.930 / 0.673 / 0.765 | 0.902 / 0.625 / 0.618 | 0.922 / 0.612 / 0.631 |

## Where CunCAPU is ahead

- CunCAPU base (INT8) against viBERT-CAPU INT8: file 11x smaller, paragraph 72x faster, 4.9x less RAM.
- CunCAPU base (INT8) against viBERT-CAPU FP32: file 44x smaller, paragraph 208x faster, 11.8x less RAM.
- CunCAPU base (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.988 against 0.971; punctuation F1 0.936 against 0.875; comma F1 1.000 against 0.800.
- CunCAPU base (INT8) and viBERT-CAPU FP32, essays: punctuation F1 0.691 against 0.673.
- CunCAPU base (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.936 against 0.902; punctuation F1 0.744 against 0.625; comma F1 0.665 against 0.618.
- CunCAPU base (INT8) and viBERT-CAPU FP32, web paragraphs: word acc 0.935 against 0.922; punctuation F1 0.705 against 0.612; comma F1 0.651 against 0.631.
- CunCAPU lite (INT8) against viBERT-CAPU INT8: file 34x smaller, paragraph 217x faster, 6.9x less RAM.
- CunCAPU lite (INT8) against viBERT-CAPU FP32: file 137x smaller, paragraph 623x faster, 16.5x less RAM.
- CunCAPU lite (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.984 against 0.971; punctuation F1 0.939 against 0.875; comma F1 1.000 against 0.800.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.922 against 0.902; punctuation F1 0.693 against 0.625.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, web paragraphs: punctuation F1 0.647 against 0.612.
- CunCAPU max (INT8) against viBERT-CAPU INT8: file 6x smaller, paragraph 26x faster, 3.8x less RAM.
- CunCAPU max (INT8) against viBERT-CAPU FP32: file 24x smaller, paragraph 75x faster, 9.1x less RAM.
- CunCAPU max (INT8) and viBERT-CAPU INT8, hand-written sentences: word acc 0.988 against 0.971; punctuation F1 0.939 against 0.875; comma F1 1.000 against 0.800.
- CunCAPU max (INT8) and viBERT-CAPU FP32, essays: word acc 0.938 against 0.930; punctuation F1 0.698 against 0.673.
- CunCAPU max (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: word acc 0.937 against 0.902; punctuation F1 0.741 against 0.625; comma F1 0.658 against 0.618.
- CunCAPU max (INT8) and viBERT-CAPU FP32, web paragraphs: word acc 0.937 against 0.922; punctuation F1 0.713 against 0.612; comma F1 0.652 against 0.631.
- It runs offline on a CPU without a server and without other libraries: Windows, Android, browser, Python, Rust, C# and Java.

## Where other models are ahead

- CunCAPU base (INT8) and viBERT-CAPU FP32, essays: comma F1 0.703 against 0.765.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, essays: punctuation F1 0.644 against 0.673; comma F1 0.649 against 0.765.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, Wikipedia paragraphs: comma F1 0.608 against 0.618.
- CunCAPU lite (INT8) and viBERT-CAPU FP32, web paragraphs: comma F1 0.596 against 0.631.
- CunCAPU max (INT8) and viBERT-CAPU FP32, essays: comma F1 0.699 against 0.765.

## Known limits

- Commas are the hardest mark on long text: F1 of base is 0.65 to 0.70. Human writers disagree on many commas too.
- `:` `?` `!` are harder than the period. F1 of base on web text that has them: `:` 0.64, `?` 0.85, `!` 0.46.
- There is no own label for `;` and `…`: the model writes `,` where a `;` would be, and keeps a `;` or `…` that is already there.
- Text typed without diacritics loses many cues: punctuation F1 0.65, with diacritics 0.72.
- The model reads the line breaks and decides if a sentence ends there. Poems and songs are still the hardest: punctuation F1 0.52 and 0.53. If you know that lines were wrapped in the middle of a sentence, pass `join_lines=True`.
- A short single line can be a heading, so about 5% of short complete sentences come back without their period. If the input is always complete sentences, pass `ensure_final_period=True`.
- Confidence scores are not calibrated. CDATA and HTML are not protected.

## v1.3.0 compared with v1.2.0

The v1.2.0 and v1.3.0 columns were measured on the same machine with the same scorer, CPU, 1 thread. v1.2.0 was measured again for this comparison. A number that got worse is shown as it is.

### End to end: `restore()` on unseen text

Input is the reference text in lowercase without punctuation. The output is compared token by token (case and mark). Cells: word acc / punctuation F1 / comma F1.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| hand-written sentences (25) | 0.992 / 1.000 / 1.000 | 0.988 / 0.936 / 1.000 | 0.984 / 0.880 / 1.000 | 0.984 / 0.939 / 1.000 | 0.992 / 1.000 / 1.000 | 0.988 / 0.939 / 1.000 |
| hard sentences, set 1 (31) | 0.952 / 0.792 / 0.621 | 0.896 / 0.735 / 0.667 | 0.961 / 0.831 / 0.581 | 0.925 / 0.771 / 0.643 | 0.953 / 0.792 / 0.621 | 0.884 / 0.704 / 0.625 |
| hard sentences, set 3 (46) | 0.953 / 0.847 / 0.714 | 0.958 / 0.857 / 0.772 | 0.948 / 0.809 / 0.704 | 0.949 / 0.821 / 0.679 | 0.953 / 0.847 / 0.714 | 0.936 / 0.791 / 0.690 |
| hard sentences, set 4 (32) | 0.980 / 0.891 / 0.846 | 0.963 / 0.804 / 0.643 | 0.968 / 0.836 / 0.593 | 0.975 / 0.877 / 0.759 | 0.980 / 0.891 / 0.846 | 0.977 / 0.883 / 0.800 |
| 6 essays, paragraphs (28) | 0.941 / 0.711 / 0.698 | 0.935 / 0.691 / 0.703 | 0.925 / 0.628 / 0.635 | 0.926 / 0.644 / 0.649 | 0.939 / 0.704 / 0.693 | 0.938 / 0.698 / 0.699 |
| Wikipedia, held-out articles, paragraphs (300) | 0.936 / 0.737 / 0.649 | 0.936 / 0.744 / 0.665 | 0.923 / 0.685 / 0.594 | 0.922 / 0.693 / 0.608 | 0.937 / 0.740 / 0.652 | 0.937 / 0.741 / 0.658 |
| web, FineWeb-2 test split, paragraphs (300) | 0.937 / 0.707 / 0.643 | 0.935 / 0.705 / 0.651 | 0.925 / 0.645 / 0.586 | 0.923 / 0.647 / 0.596 | 0.937 / 0.704 / 0.641 | 0.937 / 0.713 / 0.652 |

### Hard and unusual input

Held-out web, Wikipedia and essay paragraphs, changed the way real users send them. Cells: word acc / punctuation F1.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| lowercase, no punctuation | 0.938 / 0.717 | 0.935 / 0.717 | 0.923 / 0.651 | 0.924 / 0.664 | 0.938 / 0.715 | 0.938 / 0.723 |
| typed without diacritics | 0.923 / 0.655 | 0.921 / 0.654 | 0.905 / 0.569 | 0.904 / 0.570 | 0.923 / 0.653 | 0.922 / 0.659 |
| ALL CAPS | 0.938 / 0.715 | 0.936 / 0.715 | 0.924 / 0.655 | 0.924 / 0.664 | 0.938 / 0.716 | 0.937 / 0.722 |
| Title Case Every Word | 0.938 / 0.717 | 0.936 / 0.718 | 0.923 / 0.654 | 0.924 / 0.666 | 0.938 / 0.714 | 0.937 / 0.721 |
| half of the punctuation already present | 0.955 / 0.820 | 0.955 / 0.824 | 0.948 / 0.796 | 0.949 / 0.802 | 0.955 / 0.821 | 0.956 / 0.824 |
| arbitrary line breaks, default call | 0.933 / 0.703 | 0.921 / 0.666 | 0.916 / 0.628 | 0.899 / 0.584 | 0.933 / 0.700 | 0.920 / 0.661 |
| arbitrary line breaks, `join_lines=True` | 0.938 / 0.717 | 0.935 / 0.717 | 0.923 / 0.651 | 0.924 / 0.664 | 0.938 / 0.715 | 0.938 / 0.723 |
| ASR fillers (ờ, à, ừm) | 0.930 / 0.677 | 0.929 / 0.689 | 0.917 / 0.618 | 0.917 / 0.626 | 0.930 / 0.677 | 0.930 / 0.683 |
| English words mixed in | 0.927 / 0.666 | 0.926 / 0.675 | 0.914 / 0.601 | 0.915 / 0.618 | 0.927 / 0.664 | 0.928 / 0.673 |
| teencode / typos | 0.928 / 0.692 | 0.924 / 0.691 | 0.914 / 0.633 | 0.913 / 0.639 | 0.927 / 0.688 | 0.926 / 0.695 |
| 10 paragraphs in one 2,000+ syllable line | 0.930 / 0.679 | 0.928 / 0.685 | 0.913 / 0.603 | 0.912 / 0.609 | 0.930 / 0.681 | 0.929 / 0.686 |
| correct human text stays unchanged (share of paragraphs) | 0.789 | 0.748 | 0.783 | 0.774 | 0.783 | 0.767 |
| a second `restore()` changes nothing (share of paragraphs) | 1.000 | 1.000 | 1.000 | 0.993 | 1.000 | 1.000 |

### Label level, all test sets

The models alone, both versions with the same surrounding code. Cells: joint acc (mark and case both right) / punctuation macro-F1 / sentence exact. On paragraphs an exact match is rare.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| gold: hand-written sentences | 0.992 / 1.000 / 0.913 | 0.988 / 0.958 / 0.870 | 0.984 / 0.962 / 0.826 | 0.984 / 0.974 / 0.826 | 0.992 / 1.000 / 0.913 | 0.988 / 0.974 / 0.870 |
| silver: held-out sentences labelled by viBERT-CAPU | 0.981 / 0.801 / 0.777 | 0.981 / 0.802 / 0.775 | 0.978 / 0.759 / 0.736 | 0.977 / 0.745 / 0.736 | 0.981 / 0.797 / 0.775 | 0.981 / 0.803 / 0.778 |
| wiki: Wikipedia sentences, set 1 | 0.934 / 0.749 / 0.370 | 0.934 / 0.749 / 0.360 | 0.925 / 0.711 / 0.318 | 0.925 / 0.728 / 0.335 | 0.934 / 0.743 / 0.370 | 0.934 / 0.752 / 0.372 |
| wiki2: Wikipedia sentences, set 2 | 0.920 / 0.793 / 0.351 | 0.921 / 0.817 / 0.358 | 0.909 / 0.742 / 0.317 | 0.906 / 0.750 / 0.294 | 0.920 / 0.796 / 0.355 | 0.922 / 0.805 / 0.354 |
| long: paragraphs labelled by viBERT-CAPU | 0.933 / 0.817 / 0.572 | 0.929 / 0.797 / 0.543 | 0.928 / 0.775 / 0.526 | 0.929 / 0.789 / 0.546 | 0.932 / 0.814 / 0.578 | 0.931 / 0.806 / 0.557 |
| frozen: hard sentences, set 1 | 0.946 / 0.940 / 0.400 | 0.889 / 0.863 / 0.500 | 0.955 / 0.954 / 0.433 | 0.917 / 0.892 / 0.533 | 0.947 / 0.940 / 0.433 | 0.878 / 0.854 / 0.467 |
| frozen3: hard sentences, set 3 | 0.953 / 0.892 / 0.523 | 0.958 / 0.908 / 0.568 | 0.948 / 0.874 / 0.523 | 0.949 / 0.875 / 0.568 | 0.953 / 0.892 / 0.523 | 0.936 / 0.857 / 0.409 |
| frozen4: hard sentences, set 4 | 0.980 / 0.955 / 0.688 | 0.963 / 0.945 / 0.562 | 0.968 / 0.955 / 0.625 | 0.975 / 0.961 / 0.656 | 0.980 / 0.955 / 0.688 | 0.977 / 0.956 / 0.688 |
| wikibig: Wikipedia, held-out articles, sentences | 0.949 / 0.814 / 0.388 | 0.947 / 0.814 / 0.363 | 0.941 / 0.794 / 0.333 | 0.939 / 0.789 / 0.320 | 0.949 / 0.815 / 0.383 | 0.948 / 0.815 / 0.376 |
| wikipara: Wikipedia, held-out articles, paragraphs | 0.937 / 0.800 / 0.085 | 0.936 / 0.797 / 0.066 | 0.925 / 0.751 / 0.057 | 0.923 / 0.762 / 0.069 | 0.938 / 0.802 / 0.083 | 0.937 / 0.795 / 0.087 |
| webtest: web, FineWeb-2 test split, sentences | 0.952 / 0.727 / 0.410 | 0.950 / 0.720 / 0.398 | 0.945 / 0.691 / 0.375 | 0.944 / 0.698 / 0.362 | 0.952 / 0.726 / 0.410 | 0.950 / 0.725 / 0.410 |
| webpara: web, FineWeb-2 test split, paragraphs | 0.938 / 0.657 / 0.039 | 0.937 / 0.663 / 0.043 | 0.927 / 0.609 / 0.025 | 0.926 / 0.592 / 0.019 | 0.938 / 0.655 / 0.039 | 0.939 / 0.660 / 0.058 |
| webmarks: web text with `?` `!` `:` | 0.925 / 0.722 / 0.256 | 0.924 / 0.717 / 0.248 | 0.915 / 0.684 / 0.227 | 0.912 / 0.672 / 0.220 | 0.926 / 0.723 / 0.256 | 0.926 / 0.718 / 0.255 |
| headings: Wikipedia headings (no final mark) | 0.911 / 0.671 / 0.706 | 0.890 / 0.674 / 0.608 | 0.888 / 0.598 / 0.626 | 0.866 / 0.633 / 0.517 | 0.910 / 0.664 / 0.709 | 0.894 / 0.692 / 0.631 |
| webheadings: web headings (no final mark) | 0.886 / 0.705 / 0.472 | 0.875 / 0.738 / 0.394 | 0.869 / 0.644 / 0.378 | 0.860 / 0.710 / 0.303 | 0.886 / 0.703 / 0.473 | 0.877 / 0.732 / 0.405 |
| unfinished: unfinished sentences (no final mark) | 0.920 / 0.561 / 0.262 | 0.918 / 0.560 / 0.245 | 0.907 / 0.485 / 0.198 | 0.906 / 0.494 / 0.195 | 0.920 / 0.565 / 0.264 | 0.920 / 0.574 / 0.252 |

### Each mark on web text with `?` `!` `:` (webmarks)

Cells: F1 of the mark.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| `,` | 0.621 | 0.623 | 0.562 | 0.563 | 0.621 | 0.627 |
| `.` | 0.736 | 0.739 | 0.701 | 0.692 | 0.738 | 0.737 |
| `:` | 0.630 | 0.642 | 0.572 | 0.586 | 0.633 | 0.650 |
| `?` | 0.854 | 0.851 | 0.822 | 0.814 | 0.852 | 0.851 |
| `!` | 0.505 | 0.464 | 0.465 | 0.400 | 0.507 | 0.459 |

### Independent public test sets

Human references, never used for training. Cells: punctuation micro-F1 / joint acc. VietPunc has no capital letters, so its joint acc counts punctuation only.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| UD Vietnamese-VTB test | 0.751 / 0.941 | 0.762 / 0.942 | 0.717 / 0.932 | 0.724 / 0.930 | 0.749 / 0.940 | 0.766 / 0.942 |
| UD Vietnamese-TueCL test | 0.743 / 0.950 | 0.732 / 0.946 | 0.701 / 0.944 | 0.722 / 0.945 | 0.741 / 0.950 | 0.728 / 0.949 |
| VietPunc News (first 2000) | 0.784 / 0.837 | 0.778 / 0.835 | 0.756 / 0.835 | 0.750 / 0.832 | 0.785 / 0.838 | 0.785 / 0.836 |
| VietPunc Novels (first 2000) | 0.643 / 0.854 | 0.643 / 0.849 | 0.621 / 0.854 | 0.624 / 0.849 | 0.642 / 0.854 | 0.639 / 0.851 |
| JointCapPunc test (first 2000) | 0.669 / 0.921 | 0.671 / 0.917 | 0.638 / 0.916 | 0.646 / 0.912 | 0.669 / 0.921 | 0.668 / 0.919 |

### Text from other domains

26 sets, 6,727 texts from sources that are not in the training data, chosen before training and never used for training. One setting, how readily a single line ends without a mark, was fitted on development data and fitted again after a first look at these results. The texts are not published because some sources have no clear license. Cells: word acc / punctuation F1. In headings and unfinished sentences the right answer has no final mark.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| mean of the 26 sets | 0.913 / 0.629 | 0.914 / 0.645 | 0.902 / 0.577 | 0.902 / 0.600 | 0.913 / 0.628 | 0.915 / 0.646 |
| bible: Bible | 0.888 / 0.573 | 0.887 / 0.585 | 0.868 / 0.486 | 0.869 / 0.505 | 0.888 / 0.572 | 0.890 / 0.587 |
| court: court rulings | 0.925 / 0.680 | 0.922 / 0.682 | 0.914 / 0.632 | 0.911 / 0.638 | 0.925 / 0.679 | 0.923 / 0.678 |
| law: statutes | 0.966 / 0.816 | 0.963 / 0.806 | 0.950 / 0.722 | 0.949 / 0.736 | 0.966 / 0.811 | 0.966 / 0.819 |
| health: health questions and answers | 0.946 / 0.722 | 0.945 / 0.733 | 0.935 / 0.656 | 0.934 / 0.673 | 0.947 / 0.722 | 0.947 / 0.740 |
| medspeech: medical speech transcripts | 0.948 / 0.750 | 0.947 / 0.754 | 0.942 / 0.729 | 0.940 / 0.737 | 0.949 / 0.749 | 0.947 / 0.754 |
| spoken: spoken language | 0.935 / 0.665 | 0.932 / 0.671 | 0.930 / 0.644 | 0.928 / 0.644 | 0.935 / 0.666 | 0.933 / 0.663 |
| speech: read speech | 0.948 / 0.717 | 0.946 / 0.722 | 0.939 / 0.669 | 0.940 / 0.691 | 0.948 / 0.721 | 0.946 / 0.722 |
| talks: talks | 0.918 / 0.610 | 0.917 / 0.610 | 0.908 / 0.558 | 0.908 / 0.568 | 0.919 / 0.611 | 0.921 / 0.626 |
| dialog: dialogue in novels, dashes kept | 0.847 / 0.480 | 0.857 / 0.528 | 0.837 / 0.449 | 0.843 / 0.490 | 0.846 / 0.475 | 0.857 / 0.524 |
| quotes: novels, quotes kept | 0.908 / 0.585 | 0.909 / 0.597 | 0.894 / 0.520 | 0.895 / 0.549 | 0.908 / 0.584 | 0.908 / 0.595 |
| novel: novels | 0.882 / 0.547 | 0.884 / 0.570 | 0.868 / 0.474 | 0.864 / 0.495 | 0.883 / 0.552 | 0.885 / 0.571 |
| long: long chapters | 0.898 / 0.565 | 0.899 / 0.575 | 0.881 / 0.483 | 0.882 / 0.503 | 0.898 / 0.567 | 0.898 / 0.570 |
| verse: poems | 0.816 / 0.261 | 0.878 / 0.532 | 0.807 / 0.236 | 0.870 / 0.487 | 0.818 / 0.261 | 0.880 / 0.528 |
| school: school essays and lessons | 0.892 / 0.612 | 0.895 / 0.631 | 0.873 / 0.543 | 0.877 / 0.562 | 0.892 / 0.612 | 0.899 / 0.642 |
| comments: product comments | 0.853 / 0.565 | 0.846 / 0.554 | 0.842 / 0.525 | 0.839 / 0.529 | 0.852 / 0.563 | 0.852 / 0.570 |
| codeswitch: English words mixed in | 0.923 / 0.678 | 0.921 / 0.680 | 0.917 / 0.654 | 0.914 / 0.669 | 0.922 / 0.675 | 0.920 / 0.683 |
| mixedcase: names such as iPhone | 0.912 / 0.720 | 0.911 / 0.721 | 0.906 / 0.683 | 0.904 / 0.695 | 0.913 / 0.716 | 0.911 / 0.715 |
| numbers: many numbers | 0.934 / 0.710 | 0.934 / 0.724 | 0.930 / 0.690 | 0.928 / 0.700 | 0.935 / 0.707 | 0.934 / 0.715 |
| questions: questions | 0.968 / 0.884 | 0.969 / 0.888 | 0.963 / 0.851 | 0.962 / 0.847 | 0.969 / 0.889 | 0.970 / 0.889 |
| tatoeba: short everyday sentences | 0.976 / 0.871 | 0.974 / 0.855 | 0.976 / 0.877 | 0.975 / 0.872 | 0.975 / 0.861 | 0.974 / 0.861 |
| enumeration: enumerations | 0.899 / 0.733 | 0.898 / 0.740 | 0.887 / 0.680 | 0.885 / 0.696 | 0.899 / 0.733 | 0.900 / 0.743 |
| bullets: lists, markers kept | 0.939 / 0.687 | 0.939 / 0.711 | 0.928 / 0.620 | 0.924 / 0.653 | 0.939 / 0.685 | 0.942 / 0.711 |
| headings: headings (no final mark) | 0.926 / 0.369 | 0.890 / 0.268 | 0.904 / 0.245 | 0.872 / 0.218 | 0.922 / 0.351 | 0.891 / 0.265 |
| unfinished: unfinished sentences (no final mark) | 0.901 / 0.437 | 0.906 / 0.483 | 0.890 / 0.384 | 0.890 / 0.429 | 0.902 / 0.439 | 0.908 / 0.483 |
| wrapped: wrapped lines, default call | 0.892 / 0.552 | 0.896 / 0.579 | 0.878 / 0.480 | 0.876 / 0.494 | 0.892 / 0.551 | 0.895 / 0.572 |
| wrapped_join: wrapped lines, `join_lines=True` | 0.899 / 0.572 | 0.899 / 0.587 | 0.886 / 0.503 | 0.884 / 0.526 | 0.899 / 0.572 | 0.899 / 0.581 |

### The hard set of v1.3.0

New in v1.3.0: 18 kinds of difficult text, 2,158 texts for development and 2,143 for the test, no document in both. The numbers are of the test half, which was not used to train or to choose anything. The input keeps the line breaks. Not published because some sources have no clear license. A list item may end with a full stop or without one; the last row scores that place too: there 87% of the reference items have a full stop. Cells: word acc / punctuation F1.

| Test set | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| mean of the 18 kinds | 0.908 / 0.589 | 0.919 / 0.647 | 0.900 / 0.550 | 0.909 / 0.598 | 0.908 / 0.588 | 0.920 / 0.640 |
| poems | 0.801 / 0.200 | 0.885 / 0.520 | 0.792 / 0.214 | 0.874 / 0.475 | 0.802 / 0.202 | 0.884 / 0.511 |
| verses in the form of songs | 0.773 / 0.194 | 0.857 / 0.530 | 0.766 / 0.187 | 0.832 / 0.448 | 0.772 / 0.188 | 0.849 / 0.474 |
| dialogue, one speaker per line | 0.889 / 0.609 | 0.923 / 0.738 | 0.885 / 0.596 | 0.911 / 0.719 | 0.889 / 0.611 | 0.929 / 0.757 |
| questions with short answers | 0.857 / 0.427 | 0.846 / 0.473 | 0.853 / 0.420 | 0.843 / 0.482 | 0.857 / 0.417 | 0.860 / 0.487 |
| lists with their markers | 0.978 / 0.480 | 0.977 / 0.524 | 0.975 / 0.362 | 0.970 / 0.418 | 0.978 / 0.475 | 0.975 / 0.440 |
| headings with their text | 0.950 / 0.746 | 0.951 / 0.753 | 0.938 / 0.680 | 0.938 / 0.690 | 0.950 / 0.743 | 0.953 / 0.760 |
| long chapters | 0.881 / 0.528 | 0.885 / 0.550 | 0.870 / 0.481 | 0.869 / 0.494 | 0.882 / 0.532 | 0.882 / 0.542 |
| short everyday sentences | 0.904 / 0.594 | 0.927 / 0.713 | 0.904 / 0.616 | 0.911 / 0.665 | 0.905 / 0.596 | 0.927 / 0.697 |
| chat | 0.923 / 0.627 | 0.924 / 0.635 | 0.912 / 0.568 | 0.912 / 0.574 | 0.923 / 0.629 | 0.924 / 0.630 |
| comments | 0.886 / 0.511 | 0.886 / 0.532 | 0.885 / 0.499 | 0.880 / 0.507 | 0.887 / 0.517 | 0.892 / 0.557 |
| transcribed speech | 0.927 / 0.633 | 0.923 / 0.632 | 0.914 / 0.575 | 0.915 / 0.588 | 0.928 / 0.639 | 0.927 / 0.644 |
| quotes kept | 0.930 / 0.679 | 0.928 / 0.680 | 0.920 / 0.627 | 0.919 / 0.633 | 0.930 / 0.677 | 0.928 / 0.676 |
| sentences with many commas | 0.931 / 0.773 | 0.935 / 0.789 | 0.922 / 0.727 | 0.924 / 0.750 | 0.931 / 0.773 | 0.929 / 0.769 |
| names | 0.956 / 0.808 | 0.956 / 0.813 | 0.952 / 0.783 | 0.951 / 0.779 | 0.956 / 0.801 | 0.956 / 0.810 |
| numbers and units | 0.965 / 0.821 | 0.964 / 0.824 | 0.960 / 0.788 | 0.958 / 0.791 | 0.964 / 0.818 | 0.962 / 0.809 |
| text in capitals | 0.947 / 0.725 | 0.940 / 0.698 | 0.935 / 0.669 | 0.934 / 0.675 | 0.947 / 0.724 | 0.943 / 0.710 |
| filler words and typing errors | 0.929 / 0.644 | 0.925 / 0.624 | 0.918 / 0.585 | 0.917 / 0.573 | 0.930 / 0.647 | 0.927 / 0.641 |
| no diacritics, wrapped lines | 0.915 / 0.602 | 0.918 / 0.619 | 0.903 / 0.530 | 0.898 / 0.506 | 0.915 / 0.602 | 0.918 / 0.611 |
| lists, the end of an item scored too | 0.903 / 0.259 | 0.899 / 0.295 | 0.901 / 0.238 | 0.893 / 0.254 | 0.904 / 0.261 | 0.897 / 0.264 |

Odd input (emoji, URLs, code, HTML, Chinese characters, digits only, empty, one phrase repeated 600 times), crashes / changed content: v1.2.0 base 0/0, lite 0/0, max 0/0; v1.3.0 base 0/0, lite 0/0, max 0/0.

### Size, parameters, speed and memory

The complete `restore()` call, each model in a fresh process.

|  | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| file size (MB) | 7.25 | 10.43 | 2.30 | 3.36 | 28.27 | 19.20 |
| precision | INT8 | INT8 | INT8 | INT8 | FP32 | INT8 |
| parameters | 7,070,763 | 10,244,643 | 2,191,867 | 3,248,899 | 7,070,763 | 18,928,675 |
| short sentence, median (ms) | 0.50 | 0.23 | 0.23 | 0.07 | 1.43 | 0.63 |
| web paragraph (ms) | 3.0 | 2.1 | 1.3 | 0.7 | 8.4 | 5.8 |
| syllables per second | 33,912 | 47,511 | 79,662 | 149,750 | 11,905 | 17,451 |
| cold start (s) | 0.06 | 0.01 | 0.04 | 0.01 | 0.06 | 0.03 |
| peak RAM (MB) | 89 | 53 | 74 | 38 | 134 | 69 |

### Numbers that got worse

Counted at three decimals. Size, speed and RAM count when the difference is more than 5%.

257 of the 624 compared numbers are worse in v1.3.0 than in v1.2.0:

- lite, file size (MB): 2.30, now 3.36
- base, file size (MB): 7.25, now 10.43
- base, headings: headings (no final mark), punctuation F1: 0.369, now 0.268
- max, headings: headings (no final mark), punctuation F1: 0.351, now 0.265
- base, hard sentences, set 4 (32), comma F1: 0.846, now 0.643
- base, wikipara: Wikipedia, held-out articles, paragraphs, exact: 0.085, now 0.066
- max, frozen3: hard sentences, set 3, exact: 0.523, now 0.409
- lite, webpara: web, FineWeb-2 test split, paragraphs, exact: 0.025, now 0.019
- lite, webheadings: web headings (no final mark), exact: 0.378, now 0.303
- base, frozen4: hard sentences, set 4, exact: 0.688, now 0.562
- lite, headings: Wikipedia headings (no final mark), exact: 0.626, now 0.517
- base, webheadings: web headings (no final mark), exact: 0.472, now 0.394
- max, webheadings: web headings (no final mark), exact: 0.473, now 0.405
- lite, `!`, F1: 0.465, now 0.400
- base, headings: Wikipedia headings (no final mark), exact: 0.706, now 0.608
- max, hard sentences, set 1 (31), punctuation F1: 0.792, now 0.704
- max, headings: Wikipedia headings (no final mark), exact: 0.709, now 0.631
- lite, headings: headings (no final mark), punctuation F1: 0.245, now 0.218
- base, hard sentences, set 4 (32), punctuation F1: 0.891, now 0.804
- max, `!`, F1: 0.507, now 0.459
- max, frozen: hard sentences, set 1, punctuation macro-F1: 0.940, now 0.854
- base, frozen: hard sentences, set 1, punctuation macro-F1: 0.940, now 0.863
- base, `!`, F1: 0.505, now 0.464
- max, lists with their markers, punctuation F1: 0.475, now 0.440
- max, frozen: hard sentences, set 1, joint acc: 0.947, now 0.878
- base, hard sentences, set 1 (31), punctuation F1: 0.792, now 0.735
- max, hard sentences, set 1 (31), word acc: 0.953, now 0.884
- lite, hard sentences, set 1 (31), punctuation F1: 0.831, now 0.771
- lite, wiki2: Wikipedia sentences, set 2, exact: 0.317, now 0.294
- lite, arbitrary line breaks, default call, punctuation F1: 0.628, now 0.584
- max, hard sentences, set 3 (46), punctuation F1: 0.847, now 0.791
- lite, frozen: hard sentences, set 1, punctuation macro-F1: 0.954, now 0.892
- base, unfinished: unfinished sentences (no final mark), exact: 0.262, now 0.245
- base, hand-written sentences (25), punctuation F1: 1.000, now 0.936
- base, wikibig: Wikipedia, held-out articles, sentences, exact: 0.388, now 0.363
- max, hand-written sentences (25), punctuation F1: 1.000, now 0.939
- base, frozen: hard sentences, set 1, joint acc: 0.946, now 0.889
- base, hard sentences, set 1 (31), word acc: 0.952, now 0.896
- max, arbitrary line breaks, default call, punctuation F1: 0.700, now 0.661
- max, hard sentences, set 4 (32), comma F1: 0.846, now 0.800
- base, correct human text stays unchanged (share of paragraphs), word acc: 0.789, now 0.748
- base, arbitrary line breaks, default call, punctuation F1: 0.703, now 0.666
- base, long: paragraphs labelled by viBERT-CAPU, exact: 0.572, now 0.543
- max, gold: hand-written sentences, exact: 0.913, now 0.870
- base, gold: hand-written sentences, exact: 0.913, now 0.870
- lite, no diacritics, wrapped lines, punctuation F1: 0.530, now 0.506
- max, unfinished: unfinished sentences (no final mark), exact: 0.264, now 0.252
- base, gold: hand-written sentences, punctuation macro-F1: 1.000, now 0.958
- max, frozen3: hard sentences, set 3, punctuation macro-F1: 0.892, now 0.857
- lite, frozen: hard sentences, set 1, joint acc: 0.955, now 0.917
- base, headings: headings (no final mark), word acc: 0.926, now 0.890
- lite, hard sentences, set 1 (31), word acc: 0.961, now 0.925
- base, text in capitals, punctuation F1: 0.725, now 0.698
- lite, wikibig: Wikipedia, held-out articles, sentences, exact: 0.333, now 0.320
- lite, hard sentences, set 3 (46), comma F1: 0.704, now 0.679
- lite, headings: headings (no final mark), word acc: 0.904, now 0.872
- max, long: paragraphs labelled by viBERT-CAPU, exact: 0.578, now 0.557
- max, hard sentences, set 3 (46), comma F1: 0.714, now 0.690
- lite, webtest: web, FineWeb-2 test split, sentences, exact: 0.375, now 0.362
- max, headings: headings (no final mark), word acc: 0.922, now 0.891
- base, filler words and typing errors, punctuation F1: 0.644, now 0.624
- lite, webmarks: web text with `?` `!` `:`, exact: 0.227, now 0.220
- base, webmarks: web text with `?` `!` `:`, exact: 0.256, now 0.248
- base, webtest: web, FineWeb-2 test split, sentences, exact: 0.410, now 0.398
- base, 6 essays, paragraphs (28), punctuation F1: 0.711, now 0.691
- lite, webpara: web, FineWeb-2 test split, paragraphs, punctuation macro-F1: 0.609, now 0.592
- base, wiki: Wikipedia sentences, set 1, exact: 0.370, now 0.360
- max, gold: hand-written sentences, punctuation macro-F1: 1.000, now 0.974
- base, long: paragraphs labelled by viBERT-CAPU, punctuation macro-F1: 0.817, now 0.797
- lite, headings: Wikipedia headings (no final mark), joint acc: 0.888, now 0.866
- base, headings: Wikipedia headings (no final mark), joint acc: 0.911, now 0.890
- lite, filler words and typing errors, punctuation F1: 0.585, now 0.573
- max, correct human text stays unchanged (share of paragraphs), word acc: 0.783, now 0.767
- max, wikibig: Wikipedia, held-out articles, sentences, exact: 0.383, now 0.376
- base, comments: product comments, punctuation F1: 0.565, now 0.554
- max, text in capitals, punctuation F1: 0.724, now 0.710
- lite, arbitrary line breaks, default call, word acc: 0.916, now 0.899
- max, headings: Wikipedia headings (no final mark), joint acc: 0.910, now 0.894
- lite, silver: held-out sentences labelled by viBERT-CAPU, punctuation macro-F1: 0.759, now 0.745
- max, hard sentences, set 3 (46), word acc: 0.953, now 0.936
- max, frozen3: hard sentences, set 3, joint acc: 0.953, now 0.936
- base, tatoeba: short everyday sentences, punctuation F1: 0.871, now 0.855
- max, UD Vietnamese-TueCL test, punctuation micro-F1: 0.741, now 0.728
- base, hard sentences, set 4 (32), word acc: 0.980, now 0.963
- base, frozen4: hard sentences, set 4, joint acc: 0.980, now 0.963
- lite, webmarks: web text with `?` `!` `:`, punctuation macro-F1: 0.684, now 0.672
- base, UD Vietnamese-TueCL test, punctuation micro-F1: 0.743, now 0.732
- max, arbitrary line breaks, default call, word acc: 0.933, now 0.920
- base, questions with short answers, word acc: 0.857, now 0.846
- lite, `.`, F1: 0.701, now 0.692
- base, arbitrary line breaks, default call, word acc: 0.933, now 0.921
- lite, unfinished: unfinished sentences (no final mark), exact: 0.198, now 0.195
- base, law: statutes, punctuation F1: 0.816, now 0.806
- lite, questions with short answers, word acc: 0.853, now 0.843
- lite, correct human text stays unchanged (share of paragraphs), word acc: 0.783, now 0.774
- base, webheadings: web headings (no final mark), joint acc: 0.886, now 0.875
- max, numbers and units, punctuation F1: 0.818, now 0.809
- lite, webheadings: web headings (no final mark), joint acc: 0.869, now 0.860
- base, frozen4: hard sentences, set 4, punctuation macro-F1: 0.955, now 0.945
- max, webheadings: web headings (no final mark), joint acc: 0.886, now 0.877
- lite, `?`, F1: 0.822, now 0.814
- max, long: paragraphs labelled by viBERT-CAPU, punctuation macro-F1: 0.814, now 0.806
- base, webtest: web, FineWeb-2 test split, sentences, punctuation macro-F1: 0.727, now 0.720
- max, 6 essays, paragraphs (28), punctuation F1: 0.704, now 0.698
- max, filler words and typing errors, punctuation F1: 0.647, now 0.641
- lite, lists, the end of an item scored too, word acc: 0.901, now 0.893
- max, wikipara: Wikipedia, held-out articles, paragraphs, punctuation macro-F1: 0.802, now 0.795
- max, hard sentences, set 4 (32), punctuation F1: 0.891, now 0.883
- base, comments: product comments, word acc: 0.853, now 0.846
- max, lists, the end of an item scored too, word acc: 0.904, now 0.897
- base, text in capitals, word acc: 0.947, now 0.940
- lite, VietPunc News (first 2000), punctuation micro-F1: 0.756, now 0.750
- base, VietPunc News (first 2000), punctuation micro-F1: 0.784, now 0.778
- lite, a second `restore()` changes nothing (share of paragraphs), word acc: 1.000, now 0.993
- max, webmarks: web text with `?` `!` `:`, punctuation macro-F1: 0.723, now 0.718
- base, webmarks: web text with `?` `!` `:`, punctuation macro-F1: 0.722, now 0.717
- lite, VietPunc Novels (first 2000), joint acc: 0.854, now 0.849
- base, VietPunc Novels (first 2000), joint acc: 0.854, now 0.849
- base, 6 essays, paragraphs (28), word acc: 0.941, now 0.935
- lite, wikibig: Wikipedia, held-out articles, sentences, punctuation macro-F1: 0.794, now 0.789
- lite, comments, word acc: 0.885, now 0.880
- lite, no diacritics, wrapped lines, word acc: 0.903, now 0.898
- lite, tatoeba: short everyday sentences, punctuation F1: 0.877, now 0.872
- max, sentences with many commas, punctuation F1: 0.773, now 0.769
- max, VietPunc Novels (first 2000), punctuation micro-F1: 0.642, now 0.639
- base, filler words and typing errors, word acc: 0.929, now 0.925
- lite, questions: questions, punctuation F1: 0.851, now 0.847
- lite, names, punctuation F1: 0.783, now 0.779
- base, lists, the end of an item scored too, word acc: 0.903, now 0.899
- lite, novel: novels, word acc: 0.868, now 0.864
- base, `?`, F1: 0.854, now 0.851
- max, text in capitals, word acc: 0.947, now 0.943
- lite, lists with their markers, word acc: 0.975, now 0.970
- max, webmarks: web text with `?` `!` `:`, exact: 0.256, now 0.255
- max, wiki2: Wikipedia sentences, set 2, exact: 0.355, now 0.354
- max, hand-written sentences (25), word acc: 0.992, now 0.988
- max, gold: hand-written sentences, joint acc: 0.992, now 0.988
- base, hand-written sentences (25), word acc: 0.992, now 0.988
- base, gold: hand-written sentences, joint acc: 0.992, now 0.988
- base, UD Vietnamese-TueCL test, joint acc: 0.950, now 0.946
- max, lists with their markers, word acc: 0.978, now 0.975
- lite, comments: product comments, word acc: 0.842, now 0.839
- base, JointCapPunc test (first 2000), joint acc: 0.921, now 0.917
- max, spoken: spoken language, punctuation F1: 0.666, now 0.663
- lite, bullets: lists, markers kept, word acc: 0.928, now 0.924
- base, long: paragraphs labelled by viBERT-CAPU, joint acc: 0.933, now 0.929
- base, transcribed speech, word acc: 0.927, now 0.923
- base, wikipara: Wikipedia, held-out articles, paragraphs, punctuation macro-F1: 0.800, now 0.797
- base, silver: held-out sentences labelled by viBERT-CAPU, exact: 0.777, now 0.775
- base, teencode / typos, word acc: 0.928, now 0.924
- base, law: statutes, word acc: 0.966, now 0.963
- lite, JointCapPunc test (first 2000), joint acc: 0.916, now 0.912
- lite, codeswitch: English words mixed in, word acc: 0.917, now 0.914
- max, hard sentences, set 4 (32), word acc: 0.980, now 0.977
- max, frozen4: hard sentences, set 4, joint acc: 0.980, now 0.977
- lite, VietPunc News (first 2000), joint acc: 0.835, now 0.832
- max, filler words and typing errors, word acc: 0.930, now 0.927
- base, web, FineWeb-2 test split, paragraphs (300), punctuation F1: 0.707, now 0.705
- max, VietPunc Novels (first 2000), joint acc: 0.854, now 0.851
- lite, court: court rulings, word acc: 0.914, now 0.911
- lite, webmarks: web text with `?` `!` `:`, joint acc: 0.915, now 0.912
- base, court: court rulings, word acc: 0.925, now 0.922
- base, spoken: spoken language, word acc: 0.935, now 0.932
- base, web, FineWeb-2 test split, paragraphs (300), word acc: 0.937, now 0.935
- base, lowercase, no punctuation, word acc: 0.938, now 0.935
- base, arbitrary line breaks, `join_lines=True`, word acc: 0.938, now 0.935
- base, unfinished: unfinished sentences (no final mark), joint acc: 0.920, now 0.918
- base, typed without diacritics, word acc: 0.923, now 0.921
- lite, wiki2: Wikipedia sentences, set 2, joint acc: 0.909, now 0.906
- max, JointCapPunc test (first 2000), joint acc: 0.921, now 0.919
- max, codeswitch: English words mixed in, word acc: 0.922, now 0.920
- max, numbers and units, word acc: 0.964, now 0.962
- lite, spoken: spoken language, word acc: 0.930, now 0.928
- lite, enumeration: enumerations, word acc: 0.887, now 0.885
- base, VietPunc News (first 2000), joint acc: 0.837, now 0.835
- max, sentences with many commas, word acc: 0.931, now 0.929
- base, wikibig: Wikipedia, held-out articles, sentences, joint acc: 0.949, now 0.947
- max, mixedcase: names such as iPhone, word acc: 0.913, now 0.911
- lite, numbers and units, word acc: 0.960, now 0.958
- max, court: court rulings, word acc: 0.925, now 0.923
- base, 10 paragraphs in one 2,000+ syllable line, word acc: 0.930, now 0.928
- max, speech: read speech, word acc: 0.948, now 0.946
- lite, web, FineWeb-2 test split, paragraphs (300), word acc: 0.925, now 0.923
- lite, wikipara: Wikipedia, held-out articles, paragraphs, joint acc: 0.925, now 0.923
- base, unfinished: unfinished sentences (no final mark), punctuation macro-F1: 0.561, now 0.560
- base, ALL CAPS, word acc: 0.938, now 0.936
- lite, medspeech: medical speech transcripts, word acc: 0.942, now 0.940
- lite, numbers: many numbers, word acc: 0.930, now 0.928
- base, quotes kept, word acc: 0.930, now 0.928
- lite, wrapped_join: wrapped lines, `join_lines=True`, word acc: 0.886, now 0.884
- lite, wikibig: Wikipedia, held-out articles, sentences, joint acc: 0.941, now 0.939
- base, speech: read speech, word acc: 0.948, now 0.946
- base, webtest: web, FineWeb-2 test split, sentences, joint acc: 0.952, now 0.950
- lite, mixedcase: names such as iPhone, word acc: 0.906, now 0.904
- lite, wrapped: wrapped lines, default call, word acc: 0.878, now 0.876
- lite, UD Vietnamese-VTB test, joint acc: 0.932, now 0.930
- max, long: paragraphs labelled by viBERT-CAPU, joint acc: 0.932, now 0.931
- max, spoken: spoken language, word acc: 0.935, now 0.933
- max, `.`, F1: 0.738, now 0.737
- base, wikipara: Wikipedia, held-out articles, paragraphs, joint acc: 0.937, now 0.936
- lite, unfinished: unfinished sentences (no final mark), joint acc: 0.907, now 0.906
- base, Title Case Every Word, word acc: 0.938, now 0.936
- base, mixedcase: names such as iPhone, word acc: 0.912, now 0.911
- base, codeswitch: English words mixed in, word acc: 0.923, now 0.921
- lite, long chapters, word acc: 0.870, now 0.869
- max, UD Vietnamese-TueCL test, joint acc: 0.950, now 0.949
- lite, questions: questions, word acc: 0.963, now 0.962
- max, VietPunc News (first 2000), joint acc: 0.838, now 0.836
- max, typed without diacritics, word acc: 0.923, now 0.922
- max, quotes kept, punctuation F1: 0.677, now 0.676
- max, 10 paragraphs in one 2,000+ syllable line, word acc: 0.930, now 0.929
- lite, webtest: web, FineWeb-2 test split, sentences, joint acc: 0.945, now 0.944
- max, webtest: web, FineWeb-2 test split, sentences, joint acc: 0.952, now 0.950
- base, talks: talks, word acc: 0.918, now 0.917
- max, quotes kept, word acc: 0.930, now 0.928
- max, `?`, F1: 0.852, now 0.851
- base, webpara: web, FineWeb-2 test split, paragraphs, joint acc: 0.938, now 0.937
- base, medspeech: medical speech transcripts, word acc: 0.948, now 0.947
- max, medspeech: medical speech transcripts, word acc: 0.949, now 0.947
- base, numbers and units, word acc: 0.965, now 0.964
- base, tatoeba: short everyday sentences, word acc: 0.976, now 0.974
- base, lists with their markers, word acc: 0.978, now 0.977
- base, typed without diacritics, punctuation F1: 0.655, now 0.654
- lite, quotes kept, word acc: 0.920, now 0.919
- base, webmarks: web text with `?` `!` `:`, joint acc: 0.925, now 0.924
- lite, webpara: web, FineWeb-2 test split, paragraphs, joint acc: 0.927, now 0.926
- lite, typed without diacritics, word acc: 0.905, now 0.904
- max, court: court rulings, punctuation F1: 0.679, now 0.678
- base, teencode / typos, punctuation F1: 0.692, now 0.691
- base, enumeration: enumerations, word acc: 0.899, now 0.898
- lite, 10 paragraphs in one 2,000+ syllable line, word acc: 0.913, now 0.912
- max, mixedcase: names such as iPhone, punctuation F1: 0.716, now 0.715
- max, teencode / typos, word acc: 0.927, now 0.926
- max, numbers: many numbers, word acc: 0.935, now 0.934
- max, wikipara: Wikipedia, held-out articles, paragraphs, joint acc: 0.938, now 0.937
- base, health: health questions and answers, word acc: 0.946, now 0.945
- lite, silver: held-out sentences labelled by viBERT-CAPU, joint acc: 0.978, now 0.977
- max, transcribed speech, word acc: 0.928, now 0.927
- max, tatoeba: short everyday sentences, word acc: 0.975, now 0.974
- lite, tatoeba: short everyday sentences, word acc: 0.976, now 0.975
- lite, health: health questions and answers, word acc: 0.935, now 0.934
- max, wikibig: Wikipedia, held-out articles, sentences, joint acc: 0.949, now 0.948
- lite, law: statutes, word acc: 0.950, now 0.949
- max, webtest: web, FineWeb-2 test split, sentences, punctuation macro-F1: 0.726, now 0.725
- base, bible: Bible, word acc: 0.888, now 0.887
- lite, filler words and typing errors, word acc: 0.918, now 0.917
- lite, teencode / typos, word acc: 0.914, now 0.913
- base, English words mixed in, word acc: 0.927, now 0.926
- lite, text in capitals, word acc: 0.935, now 0.934
- max, ALL CAPS, word acc: 0.938, now 0.937
- max, 6 essays, paragraphs (28), word acc: 0.939, now 0.938
- base, ASR fillers (ờ, à, ừm), word acc: 0.930, now 0.929
- max, Title Case Every Word, word acc: 0.938, now 0.937
- lite, Wikipedia, held-out articles, paragraphs (300), word acc: 0.923, now 0.922
- base, transcribed speech, punctuation F1: 0.633, now 0.632
- lite, names, word acc: 0.952, now 0.951
- max, JointCapPunc test (first 2000), punctuation micro-F1: 0.669, now 0.668
