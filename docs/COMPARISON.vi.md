# CunCAPU v1.2.0: so sánh

Có hai phần: so với model công khai khác chạy được tiếng Việt, và so với phiên bản trước. Cùng máy, cùng input (văn bản tham chiếu viết thường, bỏ dấu câu), cùng bộ chấm, CPU 1 luồng.

## Model khác: tốc độ, dung lượng và bộ nhớ

| Model | Dung lượng file | Khởi động nguội | Câu ngắn (trung vị) | Đoạn văn | Thông lượng | RAM đỉnh |
|---|---:|---:|---:|---:|---:|---:|
| CunCAPU base (INT8) | 7.25 MB | 0.08 s | 0.44 ms | 2.8 ms | 36,019 âm tiết/s | 89 MB |
| CunCAPU lite (INT8) | 2.30 MB | 0.05 s | 0.24 ms | 1.3 ms | 78,283 âm tiết/s | 75 MB |
| CunCAPU max (FP32) | 28.27 MB | 0.11 s | 1.36 ms | 8.0 ms | 12,540 âm tiết/s | 133 MB |
| viBERT-CAPU INT8 | 115.71 MB | 1.04 s | 24.28 ms | 151.7 ms | 669 âm tiết/s | 261 MB |
| viBERT-CAPU FP32 | 459.45 MB | 3.12 s | 72.41 ms | 436.2 ms | 232 âm tiết/s | 628 MB |

## Model khác: độ chính xác trên văn bản chưa thấy

Mỗi ô: word acc / F1 dấu câu / F1 dấu phẩy.

| Model | câu viết tay | bài văn | đoạn Wikipedia | đoạn web |
|---|---:|---:|---:|---:|
| CunCAPU base (INT8) | 0.992 / 1.000 / 1.000 | 0.941 / 0.711 / 0.698 | 0.936 / 0.737 / 0.649 | 0.937 / 0.707 / 0.643 |
| CunCAPU lite (INT8) | 0.984 / 0.880 / 1.000 | 0.925 / 0.628 / 0.635 | 0.923 / 0.685 / 0.594 | 0.925 / 0.645 / 0.586 |
| CunCAPU max (FP32) | 0.992 / 1.000 / 1.000 | 0.939 / 0.704 / 0.693 | 0.937 / 0.740 / 0.652 | 0.937 / 0.704 / 0.641 |
| viBERT-CAPU INT8 | 0.971 / 0.875 / 0.800 | 0.927 / 0.663 / 0.740 | 0.880 / 0.611 / 0.608 | 0.917 / 0.592 / 0.617 |
| viBERT-CAPU FP32 | 0.959 / 0.833 / 0.800 | 0.930 / 0.673 / 0.765 | 0.902 / 0.625 / 0.618 | 0.922 / 0.612 / 0.631 |

## CunCAPU hơn ở đâu

- CunCAPU base (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 16 lần, mỗi đoạn nhanh hơn 54 lần, RAM ít hơn 2.9 lần.
- CunCAPU base (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 63 lần, mỗi đoạn nhanh hơn 156 lần, RAM ít hơn 7.1 lần.
- CunCAPU base (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.992 so với 0.971; F1 dấu câu 1.000 so với 0.875; F1 dấu phẩy 1.000 so với 0.800.
- CunCAPU base (INT8) và viBERT-CAPU FP32, bài văn: word acc 0.941 so với 0.930; F1 dấu câu 0.711 so với 0.673.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.936 so với 0.902; F1 dấu câu 0.737 so với 0.625; F1 dấu phẩy 0.649 so với 0.618.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn web: word acc 0.937 so với 0.922; F1 dấu câu 0.707 so với 0.612; F1 dấu phẩy 0.643 so với 0.631.
- CunCAPU lite (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 50 lần, mỗi đoạn nhanh hơn 117 lần, RAM ít hơn 3.5 lần.
- CunCAPU lite (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 200 lần, mỗi đoạn nhanh hơn 336 lần, RAM ít hơn 8.4 lần.
- CunCAPU lite (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.984 so với 0.971; F1 dấu câu 0.880 so với 0.875; F1 dấu phẩy 1.000 so với 0.800.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.923 so với 0.902; F1 dấu câu 0.685 so với 0.625.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu câu 0.645 so với 0.612.
- CunCAPU max (FP32) so với viBERT-CAPU INT8: file nhỏ hơn 4 lần, mỗi đoạn nhanh hơn 19 lần, RAM ít hơn 2.0 lần.
- CunCAPU max (FP32) so với viBERT-CAPU FP32: file nhỏ hơn 16 lần, mỗi đoạn nhanh hơn 55 lần, RAM ít hơn 4.7 lần.
- CunCAPU max (FP32) và viBERT-CAPU INT8, câu viết tay: word acc 0.992 so với 0.971; F1 dấu câu 1.000 so với 0.875; F1 dấu phẩy 1.000 so với 0.800.
- CunCAPU max (FP32) và viBERT-CAPU FP32, bài văn: word acc 0.939 so với 0.930; F1 dấu câu 0.704 so với 0.673.
- CunCAPU max (FP32) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.937 so với 0.902; F1 dấu câu 0.740 so với 0.625; F1 dấu phẩy 0.652 so với 0.618.
- CunCAPU max (FP32) và viBERT-CAPU FP32, đoạn web: word acc 0.937 so với 0.922; F1 dấu câu 0.704 so với 0.612; F1 dấu phẩy 0.641 so với 0.631.
- Chạy offline trên CPU, không cần server. Một file ONNX và `vocab.json` là đủ cho Python, Node, trình duyệt, Rust, C# và Java.

## Model khác hơn ở đâu

- CunCAPU base (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu phẩy 0.698 so với 0.765.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu câu 0.628 so với 0.673; F1 dấu phẩy 0.635 so với 0.765.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: F1 dấu phẩy 0.594 so với 0.618.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu phẩy 0.586 so với 0.631.
- CunCAPU max (FP32) và viBERT-CAPU FP32, bài văn: F1 dấu phẩy 0.693 so với 0.765.

## Hạn chế đã biết

- Dấu phẩy là dấu khó nhất trên văn bản dài: F1 của base từ 0.64 đến 0.70. Người viết cũng đặt dấu phẩy khác nhau.
- `:` `?` `!` khó hơn dấu chấm. F1 của base trên văn bản web có các dấu này: `:` 0.63, `?` 0.85, `!` 0.50.
- Không có nhãn riêng cho `;` và `…`: model đặt `,` ở chỗ của `;`, còn `;` và `…` có sẵn thì giữ nguyên.
- Văn bản gõ không dấu mất nhiều tín hiệu: F1 dấu câu 0.65, trong khi có dấu là 0.72.
- Mặc định, code tự nhận ra dòng bị ngắt giữa câu (phụ đề, ASR, văn bản bị wrap) và nối ngữ cảnh. Khi biết chắc, hãy truyền `join_lines=True` hoặc `False`: tự nhận có thể sai với danh sách và thơ không có dấu câu.
- Một dòng đơn, ngắn, không có dấu cuối có thể là tiêu đề, nên khoảng 5% câu ngắn trọn vẹn không được thêm dấu chấm. Nếu input luôn là câu trọn vẹn, hãy truyền `ensure_final_period=True`.
- Điểm tin cậy chưa được hiệu chỉnh. Phần CDATA và HTML không được bảo vệ.

## v1.2.0 so với v1.1.0

Cột v1.1.0 và cột v1.2.0 được đo trên cùng một máy, cùng bộ chấm, CPU 1 luồng. v1.1.0 được đo lại cho lần so sánh này. Số nào kém đi vẫn ghi nguyên như đo được.

### Dùng thật: `restore()` trên văn bản chưa từng thấy

Input là văn bản tham chiếu viết thường, bỏ dấu câu. Output được so từng từ (chữ hoa và dấu). Mỗi ô: word acc / F1 dấu câu / F1 dấu phẩy.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| câu viết tay (25) | 0.996 / 1.000 / 1.000 | 0.992 / 1.000 / 1.000 | 0.988 / 0.941 / 1.000 | 0.984 / 0.880 / 1.000 | 0.996 / 1.000 / 1.000 | 0.992 / 1.000 / 1.000 |
| câu khó, bộ 1 (31) | 0.952 / 0.792 / 0.600 | 0.952 / 0.792 / 0.621 | 0.955 / 0.818 / 0.690 | 0.961 / 0.831 / 0.581 | 0.952 / 0.792 / 0.600 | 0.953 / 0.792 / 0.621 |
| câu khó, bộ 3 (46) | 0.950 / 0.834 / 0.759 | 0.953 / 0.847 / 0.714 | 0.940 / 0.782 / 0.654 | 0.948 / 0.809 / 0.704 | 0.950 / 0.834 / 0.759 | 0.953 / 0.847 / 0.714 |
| câu khó, bộ 4 (32) | 0.978 / 0.881 / 0.815 | 0.980 / 0.891 / 0.846 | 0.965 / 0.829 / 0.667 | 0.968 / 0.836 / 0.593 | 0.975 / 0.870 / 0.815 | 0.980 / 0.891 / 0.846 |
| 6 bài văn, theo đoạn (28) | 0.938 / 0.697 / 0.705 | 0.941 / 0.711 / 0.698 | 0.928 / 0.651 / 0.654 | 0.925 / 0.628 / 0.635 | 0.938 / 0.697 / 0.705 | 0.939 / 0.704 / 0.693 |
| Wikipedia, bài không dùng để train, theo đoạn (300) | 0.935 / 0.726 / 0.634 | 0.936 / 0.737 / 0.649 | 0.921 / 0.672 / 0.573 | 0.923 / 0.685 / 0.594 | 0.935 / 0.727 / 0.634 | 0.937 / 0.740 / 0.652 |
| web, tập test FineWeb-2, theo đoạn (300) | 0.931 / 0.673 / 0.622 | 0.937 / 0.707 / 0.643 | 0.920 / 0.625 / 0.561 | 0.925 / 0.645 / 0.586 | 0.930 / 0.672 / 0.621 | 0.937 / 0.704 / 0.641 |

### Input khó và lạ

Đoạn văn web, Wikipedia và bài văn không dùng để train, biến đổi theo cách người dùng thật hay gửi. Mỗi ô: word acc / F1 dấu câu.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| chữ thường, không dấu câu | 0.933 / 0.692 | 0.938 / 0.717 | 0.921 / 0.638 | 0.923 / 0.651 | 0.933 / 0.690 | 0.938 / 0.715 |
| gõ không dấu | 0.914 / 0.609 | 0.923 / 0.655 | 0.899 / 0.530 | 0.905 / 0.569 | 0.914 / 0.612 | 0.923 / 0.653 |
| VIẾT HOA TOÀN BỘ | 0.933 / 0.692 | 0.938 / 0.715 | 0.921 / 0.636 | 0.924 / 0.655 | 0.933 / 0.690 | 0.938 / 0.716 |
| Viết Hoa Mỗi Từ | 0.933 / 0.692 | 0.938 / 0.717 | 0.921 / 0.638 | 0.923 / 0.654 | 0.933 / 0.690 | 0.938 / 0.714 |
| đã có sẵn một nửa dấu câu | 0.952 / 0.804 | 0.955 / 0.820 | 0.946 / 0.790 | 0.948 / 0.796 | 0.952 / 0.805 | 0.955 / 0.821 |
| ngắt dòng tuỳ ý, gọi mặc định | 0.788 / 0.334 | 0.933 / 0.703 | 0.779 / 0.302 | 0.916 / 0.628 | 0.788 / 0.333 | 0.933 / 0.700 |
| ngắt dòng tuỳ ý, `join_lines=True` | 0.933 / 0.692 | 0.938 / 0.717 | 0.921 / 0.638 | 0.923 / 0.651 | 0.933 / 0.690 | 0.938 / 0.715 |
| từ đệm ASR (ờ, à, ừm) | 0.911 / 0.576 | 0.930 / 0.677 | 0.897 / 0.527 | 0.917 / 0.618 | 0.911 / 0.577 | 0.930 / 0.677 |
| chen tiếng Anh | 0.921 / 0.633 | 0.927 / 0.666 | 0.911 / 0.584 | 0.914 / 0.601 | 0.921 / 0.635 | 0.927 / 0.664 |
| teencode / gõ sai | 0.924 / 0.670 | 0.928 / 0.692 | 0.910 / 0.609 | 0.914 / 0.633 | 0.924 / 0.669 | 0.927 / 0.688 |
| 10 đoạn trên một dòng 2.000+ âm tiết | 0.922 / 0.639 | 0.930 / 0.679 | 0.909 / 0.585 | 0.913 / 0.603 | 0.923 / 0.642 | 0.930 / 0.681 |
| văn bản đã đúng được giữ nguyên (tỉ lệ đoạn) | 0.764 | 0.789 | 0.774 | 0.783 | 0.764 | 0.783 |
| chạy `restore()` lần hai không đổi gì (tỉ lệ đoạn) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

### Mức nhãn, mọi bộ test

Chỉ so model, hai phiên bản dùng chung mã bao quanh. Mỗi ô: joint acc (đúng cả dấu và chữ hoa) / macro-F1 dấu câu / khớp cả câu. Với đoạn văn, khớp toàn bộ rất hiếm.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| gold: câu viết tay | 0.996 / 1.000 / 0.957 | 0.992 / 1.000 / 0.913 | 0.988 / 0.987 / 0.913 | 0.984 / 0.962 / 0.826 | 0.996 / 1.000 / 0.957 | 0.992 / 1.000 / 0.913 |
| silver: câu held-out do viBERT-CAPU gán nhãn | 0.980 / 0.768 / 0.770 | 0.981 / 0.801 / 0.777 | 0.977 / 0.731 / 0.740 | 0.978 / 0.759 / 0.736 | 0.981 / 0.769 / 0.773 | 0.981 / 0.797 / 0.775 |
| wiki: câu Wikipedia, bộ 1 | 0.931 / 0.714 / 0.330 | 0.934 / 0.749 / 0.370 | 0.923 / 0.655 / 0.291 | 0.925 / 0.711 / 0.318 | 0.931 / 0.715 / 0.330 | 0.934 / 0.743 / 0.370 |
| wiki2: câu Wikipedia, bộ 2 | 0.913 / 0.744 / 0.287 | 0.920 / 0.793 / 0.351 | 0.905 / 0.720 / 0.260 | 0.909 / 0.742 / 0.317 | 0.913 / 0.745 / 0.284 | 0.920 / 0.796 / 0.355 |
| long: đoạn văn do viBERT-CAPU gán nhãn | 0.930 / 0.791 / 0.569 | 0.933 / 0.817 / 0.572 | 0.925 / 0.762 / 0.506 | 0.928 / 0.775 / 0.526 | 0.929 / 0.790 / 0.560 | 0.932 / 0.814 / 0.578 |
| frozen: câu khó, bộ 1 | 0.949 / 0.939 / 0.400 | 0.946 / 0.940 / 0.400 | 0.950 / 0.944 / 0.467 | 0.955 / 0.954 / 0.433 | 0.949 / 0.939 / 0.400 | 0.947 / 0.940 / 0.433 |
| frozen3: câu khó, bộ 3 | 0.950 / 0.893 / 0.500 | 0.953 / 0.892 / 0.523 | 0.940 / 0.847 / 0.386 | 0.948 / 0.874 / 0.523 | 0.950 / 0.893 / 0.500 | 0.953 / 0.892 / 0.523 |
| frozen4: câu khó, bộ 4 | 0.978 / 0.947 / 0.750 | 0.980 / 0.955 / 0.688 | 0.965 / 0.953 / 0.531 | 0.968 / 0.955 / 0.625 | 0.975 / 0.946 / 0.719 | 0.980 / 0.955 / 0.688 |
| wikibig: Wikipedia, bài không dùng để train, theo câu | 0.948 / 0.803 / 0.371 | 0.949 / 0.814 / 0.388 | 0.941 / 0.790 / 0.343 | 0.941 / 0.794 / 0.333 | 0.948 / 0.804 / 0.372 | 0.949 / 0.815 / 0.383 |
| wikipara: Wikipedia, bài không dùng để train, theo đoạn | 0.935 / 0.775 / 0.066 | 0.937 / 0.800 / 0.085 | 0.923 / 0.747 / 0.058 | 0.925 / 0.751 / 0.057 | 0.935 / 0.776 / 0.067 | 0.938 / 0.802 / 0.083 |
| webtest: web, tập test FineWeb-2, theo câu | 0.951 / 0.717 / 0.411 | 0.952 / 0.727 / 0.410 | 0.946 / 0.700 / 0.380 | 0.945 / 0.691 / 0.375 | 0.951 / 0.718 / 0.410 | 0.952 / 0.726 / 0.410 |
| webpara: web, tập test FineWeb-2, theo đoạn | 0.933 / 0.630 / 0.031 | 0.938 / 0.657 / 0.039 | 0.923 / 0.583 / 0.026 | 0.927 / 0.609 / 0.025 | 0.933 / 0.632 / 0.032 | 0.938 / 0.655 / 0.039 |
| webmarks: văn bản web có `?` `!` `:` | 0.922 / 0.716 / 0.247 | 0.925 / 0.722 / 0.256 | 0.914 / 0.682 / 0.230 | 0.915 / 0.684 / 0.227 | 0.922 / 0.713 / 0.246 | 0.926 / 0.723 / 0.256 |
| headings: tiêu đề Wikipedia (không có dấu cuối) | 0.766 / 0.585 / 0.018 | 0.911 / 0.671 / 0.706 | 0.759 / 0.515 / 0.000 | 0.888 / 0.598 / 0.626 | 0.766 / 0.591 / 0.020 | 0.910 / 0.664 / 0.709 |
| webheadings: tiêu đề web (không có dấu cuối) | 0.813 / 0.738 / 0.006 | 0.886 / 0.705 / 0.472 | 0.808 / 0.690 / 0.001 | 0.869 / 0.644 / 0.378 | 0.813 / 0.732 / 0.007 | 0.886 / 0.703 / 0.473 |
| unfinished: câu bỏ dở (không có dấu cuối) | 0.899 / 0.499 / 0.030 | 0.920 / 0.561 / 0.262 | 0.891 / 0.470 / 0.010 | 0.907 / 0.485 / 0.198 | 0.899 / 0.498 / 0.029 | 0.920 / 0.565 / 0.264 |

### Từng dấu trên văn bản web có `?` `!` `:` (webmarks)

Mỗi ô: F1 của dấu đó.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| `,` | 0.595 | 0.621 | 0.543 | 0.562 | 0.592 | 0.621 |
| `.` | 0.730 | 0.736 | 0.693 | 0.701 | 0.729 | 0.738 |
| `:` | 0.616 | 0.630 | 0.550 | 0.572 | 0.609 | 0.633 |
| `?` | 0.846 | 0.854 | 0.832 | 0.822 | 0.846 | 0.852 |
| `!` | 0.526 | 0.505 | 0.492 | 0.465 | 0.523 | 0.507 |

### Bộ test công khai độc lập

Nhãn do người làm, không dùng để train. Mỗi ô: micro-F1 dấu câu / joint acc. VietPunc không có chữ hoa nên joint acc ở đó chỉ tính dấu câu.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| UD Vietnamese-VTB test | 0.766 / 0.943 | 0.751 / 0.941 | 0.737 / 0.938 | 0.717 / 0.932 | 0.767 / 0.943 | 0.749 / 0.940 |
| UD Vietnamese-TueCL test | 0.734 / 0.948 | 0.743 / 0.950 | 0.725 / 0.949 | 0.701 / 0.944 | 0.738 / 0.948 | 0.741 / 0.950 |
| VietPunc News (first 2000) | 0.788 / 0.838 | 0.784 / 0.837 | 0.757 / 0.836 | 0.756 / 0.835 | 0.788 / 0.838 | 0.785 / 0.838 |
| VietPunc Novels (first 2000) | 0.673 / 0.858 | 0.643 / 0.854 | 0.642 / 0.856 | 0.621 / 0.854 | 0.674 / 0.858 | 0.642 / 0.854 |
| JointCapPunc test (first 2000) | 0.662 / 0.922 | 0.669 / 0.921 | 0.624 / 0.917 | 0.638 / 0.916 | 0.661 / 0.922 | 0.669 / 0.921 |

### Văn bản ngoài miền

26 bộ, 6.727 văn bản từ các nguồn không có trong dữ liệu train, chọn trước khi train và không dùng để train. Một tham số, mức dễ để trống cuối của một dòng đơn, được chỉnh trên dữ liệu dev và được chỉnh lại sau khi xem kết quả lần đầu. Không công bố văn bản vì một số nguồn không ghi rõ giấy phép. Mỗi ô: word acc / F1 dấu câu. Ở tiêu đề và câu bỏ dở, đáp án đúng là không có dấu cuối.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| trung bình 26 bộ | 0.897 / 0.589 | 0.913 / 0.629 | 0.889 / 0.550 | 0.902 / 0.577 | 0.897 / 0.589 | 0.913 / 0.628 |
| bible: Kinh Thánh | 0.878 / 0.514 | 0.888 / 0.573 | 0.862 / 0.441 | 0.868 / 0.486 | 0.878 / 0.515 | 0.888 / 0.572 |
| court: bản án | 0.878 / 0.569 | 0.925 / 0.680 | 0.862 / 0.508 | 0.914 / 0.632 | 0.878 / 0.571 | 0.925 / 0.679 |
| law: văn bản luật | 0.957 / 0.765 | 0.966 / 0.816 | 0.948 / 0.704 | 0.950 / 0.722 | 0.957 / 0.771 | 0.966 / 0.811 |
| health: hỏi đáp sức khoẻ | 0.941 / 0.692 | 0.946 / 0.722 | 0.932 / 0.647 | 0.935 / 0.656 | 0.941 / 0.692 | 0.947 / 0.722 |
| medspeech: lời nói y khoa | 0.950 / 0.766 | 0.948 / 0.750 | 0.942 / 0.735 | 0.942 / 0.729 | 0.949 / 0.760 | 0.949 / 0.749 |
| spoken: văn nói | 0.934 / 0.674 | 0.935 / 0.665 | 0.929 / 0.649 | 0.930 / 0.644 | 0.933 / 0.672 | 0.935 / 0.666 |
| speech: câu đọc | 0.943 / 0.703 | 0.948 / 0.717 | 0.938 / 0.657 | 0.939 / 0.669 | 0.943 / 0.705 | 0.948 / 0.721 |
| talks: diễn thuyết | 0.915 / 0.593 | 0.918 / 0.610 | 0.907 / 0.550 | 0.908 / 0.558 | 0.915 / 0.590 | 0.919 / 0.611 |
| dialog: đối thoại trong truyện, giữ gạch đầu dòng | 0.845 / 0.466 | 0.847 / 0.480 | 0.839 / 0.446 | 0.837 / 0.449 | 0.846 / 0.466 | 0.846 / 0.475 |
| quotes: truyện, giữ ngoặc kép | 0.899 / 0.553 | 0.908 / 0.585 | 0.891 / 0.525 | 0.894 / 0.520 | 0.899 / 0.555 | 0.908 / 0.584 |
| novel: tiểu thuyết | 0.876 / 0.532 | 0.882 / 0.547 | 0.864 / 0.479 | 0.868 / 0.474 | 0.875 / 0.529 | 0.883 / 0.552 |
| long: chương truyện dài | 0.889 / 0.519 | 0.898 / 0.565 | 0.877 / 0.460 | 0.881 / 0.483 | 0.889 / 0.518 | 0.898 / 0.567 |
| verse: thơ | 0.842 / 0.379 | 0.816 / 0.261 | 0.838 / 0.357 | 0.807 / 0.236 | 0.842 / 0.381 | 0.818 / 0.261 |
| school: bài học, bài văn | 0.884 / 0.580 | 0.892 / 0.612 | 0.875 / 0.558 | 0.873 / 0.543 | 0.885 / 0.584 | 0.892 / 0.612 |
| comments: bình luận sản phẩm | 0.842 / 0.526 | 0.853 / 0.565 | 0.838 / 0.506 | 0.842 / 0.525 | 0.841 / 0.523 | 0.852 / 0.563 |
| codeswitch: chen tiếng Anh | 0.919 / 0.665 | 0.923 / 0.678 | 0.912 / 0.633 | 0.917 / 0.654 | 0.919 / 0.660 | 0.922 / 0.675 |
| mixedcase: tên như iPhone | 0.911 / 0.725 | 0.912 / 0.720 | 0.907 / 0.696 | 0.906 / 0.683 | 0.911 / 0.726 | 0.913 / 0.716 |
| numbers: nhiều số | 0.922 / 0.676 | 0.934 / 0.710 | 0.915 / 0.655 | 0.930 / 0.690 | 0.922 / 0.677 | 0.935 / 0.707 |
| questions: câu hỏi | 0.968 / 0.885 | 0.968 / 0.884 | 0.960 / 0.851 | 0.963 / 0.851 | 0.967 / 0.880 | 0.969 / 0.889 |
| tatoeba: câu ngắn thường ngày | 0.987 / 0.942 | 0.976 / 0.871 | 0.979 / 0.897 | 0.976 / 0.877 | 0.987 / 0.945 | 0.975 / 0.861 |
| enumeration: liệt kê | 0.890 / 0.697 | 0.899 / 0.733 | 0.875 / 0.632 | 0.887 / 0.680 | 0.889 / 0.694 | 0.899 / 0.733 |
| bullets: danh sách, giữ dấu đầu dòng | 0.929 / 0.651 | 0.939 / 0.687 | 0.920 / 0.598 | 0.928 / 0.620 | 0.929 / 0.652 | 0.939 / 0.685 |
| headings: tiêu đề (không có dấu cuối) | 0.820 / 0.121 | 0.926 / 0.369 | 0.818 / 0.105 | 0.904 / 0.245 | 0.821 / 0.121 | 0.922 / 0.351 |
| unfinished: câu bỏ dở (không có dấu cuối) | 0.855 / 0.321 | 0.901 / 0.437 | 0.849 / 0.287 | 0.890 / 0.384 | 0.856 / 0.325 | 0.902 / 0.439 |
| wrapped: ngắt dòng, gọi mặc định | 0.766 / 0.277 | 0.892 / 0.552 | 0.761 / 0.251 | 0.878 / 0.480 | 0.766 / 0.279 | 0.892 / 0.551 |
| wrapped_join: ngắt dòng, `join_lines=True` | 0.876 / 0.514 | 0.899 / 0.572 | 0.869 / 0.477 | 0.886 / 0.503 | 0.877 / 0.517 | 0.899 / 0.572 |

Input lạ (emoji, URL, mã, HTML, chữ Hán, toàn số, rỗng, một từ lặp 600 lần), số lần lỗi / số lần nội dung bị đổi: v1.1.0 base 0/0, lite 0/0, max 0/0; v1.2.0 base 0/0, lite 0/0, max 0/0.

### Dung lượng, tham số, tốc độ và bộ nhớ

Toàn bộ lệnh `restore()`, mỗi model chạy trong một tiến trình mới.

|  | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| dung lượng file (MB) | 7.25 | 7.25 | 2.30 | 2.30 | 28.27 | 28.27 |
| kiểu số | INT8 | INT8 | INT8 | INT8 | FP32 | FP32 |
| tham số | 7,070,763 | 7,070,763 | 2,191,867 | 2,191,867 | 7,070,763 | 7,070,763 |
| câu ngắn, trung vị (ms) | 0.41 | 0.44 | 0.23 | 0.24 | 1.51 | 1.36 |
| đoạn văn web (ms) | 2.8 | 2.8 | 1.2 | 1.3 | 8.0 | 8.0 |
| âm tiết mỗi giây | 36,108 | 36,019 | 80,863 | 78,283 | 12,492 | 12,540 |
| khởi động nguội (s) | 0.09 | 0.08 | 0.07 | 0.05 | 0.08 | 0.11 |
| RAM đỉnh (MB) | 89 | 89 | 74 | 75 | 133 | 133 |

### Những số kém đi

Tính ở ba chữ số thập phân. Dung lượng, tốc độ và RAM được tính khi chênh hơn 5%.

Trong 504 số được so sánh, 97 số của v1.2.0 kém hơn v1.1.0:

- max, khởi động nguội (s): 0.08, nay 0.11
- lite, verse: thơ, F1 dấu câu: 0.357, nay 0.236
- max, verse: thơ, F1 dấu câu: 0.381, nay 0.261
- base, verse: thơ, F1 dấu câu: 0.379, nay 0.261
- lite, câu khó, bộ 1 (31), F1 dấu phẩy: 0.690, nay 0.581
- lite, câu khó, bộ 4 (32), F1 dấu phẩy: 0.667, nay 0.593
- lite, gold: câu viết tay, khớp cả câu: 0.913, nay 0.826
- max, tatoeba: câu ngắn thường ngày, F1 dấu câu: 0.945, nay 0.861
- lite, đoạn văn web (ms): 1.2, nay 1.3
- base, frozen4: câu khó, bộ 4, khớp cả câu: 0.750, nay 0.688
- base, tatoeba: câu ngắn thường ngày, F1 dấu câu: 0.942, nay 0.871
- base, câu ngắn, trung vị (ms): 0.41, nay 0.44
- lite, frozen: câu khó, bộ 1, khớp cả câu: 0.467, nay 0.433
- lite, webheadings: tiêu đề web (không có dấu cuối), macro-F1 dấu câu: 0.690, nay 0.644
- lite, câu viết tay (25), F1 dấu câu: 0.941, nay 0.880
- max, câu khó, bộ 3 (46), F1 dấu phẩy: 0.759, nay 0.714
- base, câu khó, bộ 3 (46), F1 dấu phẩy: 0.759, nay 0.714
- lite, `!`, F1: 0.492, nay 0.465
- lite, webpara: web, tập test FineWeb-2, theo đoạn, khớp cả câu: 0.026, nay 0.025
- max, VietPunc Novels (first 2000), micro-F1 dấu câu: 0.674, nay 0.642
- max, gold: câu viết tay, khớp cả câu: 0.957, nay 0.913
- base, gold: câu viết tay, khớp cả câu: 0.957, nay 0.913
- base, VietPunc Novels (first 2000), micro-F1 dấu câu: 0.673, nay 0.643
- base, webheadings: tiêu đề web (không có dấu cuối), macro-F1 dấu câu: 0.738, nay 0.705
- max, frozen4: câu khó, bộ 4, khớp cả câu: 0.719, nay 0.688
- base, `!`, F1: 0.526, nay 0.505
- max, webheadings: tiêu đề web (không có dấu cuối), macro-F1 dấu câu: 0.732, nay 0.703
- lite, verse: thơ, word acc: 0.838, nay 0.807
- lite, 6 bài văn, theo đoạn (28), F1 dấu câu: 0.651, nay 0.628
- lite, VietPunc Novels (first 2000), micro-F1 dấu câu: 0.642, nay 0.621
- lite, UD Vietnamese-TueCL test, micro-F1 dấu câu: 0.725, nay 0.701
- lite, wikipara: Wikipedia, bài không dùng để train, theo đoạn, khớp cả câu: 0.058, nay 0.057
- base, verse: thơ, word acc: 0.842, nay 0.816
- max, `!`, F1: 0.523, nay 0.507
- lite, 6 bài văn, theo đoạn (28), F1 dấu phẩy: 0.654, nay 0.635
- lite, wikibig: Wikipedia, bài không dùng để train, theo câu, khớp cả câu: 0.343, nay 0.333
- max, verse: thơ, word acc: 0.842, nay 0.818
- lite, school: bài học, bài văn, F1 dấu câu: 0.558, nay 0.543
- lite, UD Vietnamese-VTB test, micro-F1 dấu câu: 0.737, nay 0.717
- lite, gold: câu viết tay, macro-F1 dấu câu: 0.987, nay 0.962
- max, UD Vietnamese-VTB test, micro-F1 dấu câu: 0.767, nay 0.749
- lite, tatoeba: câu ngắn thường ngày, F1 dấu câu: 0.897, nay 0.877
- base, medspeech: lời nói y khoa, F1 dấu câu: 0.766, nay 0.750
- base, UD Vietnamese-VTB test, micro-F1 dấu câu: 0.766, nay 0.751
- lite, mixedcase: tên như iPhone, F1 dấu câu: 0.696, nay 0.683
- max, 6 bài văn, theo đoạn (28), F1 dấu phẩy: 0.705, nay 0.693
- max, mixedcase: tên như iPhone, F1 dấu câu: 0.726, nay 0.716
- max, medspeech: lời nói y khoa, F1 dấu câu: 0.760, nay 0.749
- lite, webmarks: văn bản web có `?` `!` `:`, khớp cả câu: 0.230, nay 0.227
- lite, webtest: web, tập test FineWeb-2, theo câu, khớp cả câu: 0.380, nay 0.375
- base, spoken: văn nói, F1 dấu câu: 0.674, nay 0.665
- max, tatoeba: câu ngắn thường ngày, word acc: 0.987, nay 0.975
- lite, webtest: web, tập test FineWeb-2, theo câu, macro-F1 dấu câu: 0.700, nay 0.691
- lite, `?`, F1: 0.832, nay 0.822
- base, tatoeba: câu ngắn thường ngày, word acc: 0.987, nay 0.976
- lite, quotes: truyện, giữ ngoặc kép, F1 dấu câu: 0.525, nay 0.520
- base, 6 bài văn, theo đoạn (28), F1 dấu phẩy: 0.705, nay 0.698
- max, spoken: văn nói, F1 dấu câu: 0.672, nay 0.666
- lite, novel: tiểu thuyết, F1 dấu câu: 0.479, nay 0.474
- lite, medspeech: lời nói y khoa, F1 dấu câu: 0.735, nay 0.729
- lite, spoken: văn nói, F1 dấu câu: 0.649, nay 0.644
- base, mixedcase: tên như iPhone, F1 dấu câu: 0.725, nay 0.720
- lite, UD Vietnamese-VTB test, joint acc: 0.938, nay 0.932
- base, VietPunc News (first 2000), micro-F1 dấu câu: 0.788, nay 0.784
- lite, UD Vietnamese-TueCL test, joint acc: 0.949, nay 0.944
- lite, silver: câu held-out do viBERT-CAPU gán nhãn, khớp cả câu: 0.740, nay 0.736
- max, VietPunc Novels (first 2000), joint acc: 0.858, nay 0.854
- base, VietPunc Novels (first 2000), joint acc: 0.858, nay 0.854
- max, gold: câu viết tay, joint acc: 0.996, nay 0.992
- max, câu viết tay (25), word acc: 0.996, nay 0.992
- base, gold: câu viết tay, joint acc: 0.996, nay 0.992
- base, câu viết tay (25), word acc: 0.996, nay 0.992
- lite, gold: câu viết tay, joint acc: 0.988, nay 0.984
- lite, câu viết tay (25), word acc: 0.988, nay 0.984
- max, VietPunc News (first 2000), micro-F1 dấu câu: 0.788, nay 0.785
- lite, tatoeba: câu ngắn thường ngày, word acc: 0.979, nay 0.976
- base, frozen: câu khó, bộ 1, joint acc: 0.949, nay 0.946
- lite, 6 bài văn, theo đoạn (28), word acc: 0.928, nay 0.925
- max, UD Vietnamese-VTB test, joint acc: 0.943, nay 0.940
- base, UD Vietnamese-VTB test, joint acc: 0.943, nay 0.941
- lite, VietPunc Novels (first 2000), joint acc: 0.856, nay 0.854
- base, webtest: web, tập test FineWeb-2, theo câu, khớp cả câu: 0.411, nay 0.410
- lite, dialog: đối thoại trong truyện, giữ gạch đầu dòng, word acc: 0.839, nay 0.837
- lite, school: bài học, bài văn, word acc: 0.875, nay 0.873
- base, medspeech: lời nói y khoa, word acc: 0.950, nay 0.948
- lite, VietPunc News (first 2000), micro-F1 dấu câu: 0.757, nay 0.756
- max, frozen: câu khó, bộ 1, joint acc: 0.949, nay 0.947
- base, JointCapPunc test (first 2000), joint acc: 0.922, nay 0.921
- lite, JointCapPunc test (first 2000), joint acc: 0.917, nay 0.916
- max, JointCapPunc test (first 2000), joint acc: 0.922, nay 0.921
- lite, VietPunc News (first 2000), joint acc: 0.836, nay 0.835
- base, VietPunc News (first 2000), joint acc: 0.838, nay 0.837
- base, questions: câu hỏi, F1 dấu câu: 0.885, nay 0.884
- lite, mixedcase: tên như iPhone, word acc: 0.907, nay 0.906
- max, frozen3: câu khó, bộ 3, macro-F1 dấu câu: 0.893, nay 0.892
- base, frozen3: câu khó, bộ 3, macro-F1 dấu câu: 0.893, nay 0.892
- lite, webtest: web, tập test FineWeb-2, theo câu, joint acc: 0.946, nay 0.945
