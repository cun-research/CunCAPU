# CunCAPU v1.1.0: so sánh

Có hai phần: so với model công khai khác chạy được tiếng Việt, và so với phiên bản trước. Cùng máy, cùng input (văn bản tham chiếu viết thường, bỏ dấu câu), cùng bộ chấm, CPU 1 luồng.

## Model khác: tốc độ, dung lượng và bộ nhớ

| Model | Dung lượng file | Khởi động nguội | Câu ngắn (trung vị) | Đoạn văn | Thông lượng | RAM đỉnh |
|---|---:|---:|---:|---:|---:|---:|
| CunCAPU base (INT8) | 7.25 MB | 0.11 s | 0.43 ms | 2.9 ms | 35,533 âm tiết/s | 88 MB |
| CunCAPU lite (INT8) | 2.30 MB | 0.09 s | 0.23 ms | 1.3 ms | 80,819 âm tiết/s | 74 MB |
| CunCAPU max (FP32) | 28.27 MB | 0.16 s | 1.51 ms | 8.5 ms | 11,939 âm tiết/s | 132 MB |
| viBERT-CAPU INT8 | 115.71 MB | 1.04 s | 24.28 ms | 151.7 ms | 669 âm tiết/s | 261 MB |
| viBERT-CAPU FP32 | 459.45 MB | 3.12 s | 72.41 ms | 436.2 ms | 232 âm tiết/s | 628 MB |

## Model khác: độ chính xác trên văn bản chưa thấy

Mỗi ô: word acc / F1 dấu câu / F1 dấu phẩy.

| Model | câu viết tay | bài văn | đoạn Wikipedia | đoạn web |
|---|---:|---:|---:|---:|
| CunCAPU base (INT8) | 0.996 / 1.000 / 1.000 | 0.936 / 0.700 / 0.708 | 0.934 / 0.727 / 0.635 | 0.932 / 0.677 / 0.625 |
| CunCAPU lite (INT8) | 0.989 / 0.947 / 1.000 | 0.922 / 0.627 / 0.630 | 0.920 / 0.672 / 0.572 | 0.923 / 0.634 / 0.572 |
| CunCAPU max (FP32) | 0.996 / 1.000 / 1.000 | 0.935 / 0.698 / 0.708 | 0.935 / 0.728 / 0.634 | 0.932 / 0.675 / 0.623 |
| viBERT-CAPU INT8 | 0.974 / 0.889 / 0.857 | 0.922 / 0.645 / 0.706 | 0.879 / 0.614 / 0.612 | 0.918 / 0.596 / 0.623 |
| viBERT-CAPU FP32 | 0.963 / 0.852 / 0.857 | 0.926 / 0.666 / 0.737 | 0.901 / 0.627 / 0.621 | 0.923 / 0.616 / 0.636 |

## CunCAPU hơn ở đâu

- CunCAPU base (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 16 lần, mỗi đoạn nhanh hơn 52 lần, RAM ít hơn 3.0 lần.
- CunCAPU base (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 63 lần, mỗi đoạn nhanh hơn 150 lần, RAM ít hơn 7.1 lần.
- CunCAPU base (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.996 so với 0.974; F1 dấu câu 1.000 so với 0.889; F1 dấu phẩy 1.000 so với 0.857.
- CunCAPU base (INT8) và viBERT-CAPU FP32, bài văn: word acc 0.936 so với 0.926; F1 dấu câu 0.700 so với 0.666.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.934 so với 0.901; F1 dấu câu 0.727 so với 0.627; F1 dấu phẩy 0.635 so với 0.621.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn web: word acc 0.932 so với 0.923; F1 dấu câu 0.677 so với 0.616.
- CunCAPU lite (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 50 lần, mỗi đoạn nhanh hơn 117 lần, RAM ít hơn 3.5 lần.
- CunCAPU lite (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 200 lần, mỗi đoạn nhanh hơn 336 lần, RAM ít hơn 8.5 lần.
- CunCAPU lite (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.989 so với 0.974; F1 dấu câu 0.947 so với 0.889; F1 dấu phẩy 1.000 so với 0.857.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.920 so với 0.901; F1 dấu câu 0.672 so với 0.627.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu câu 0.634 so với 0.616.
- CunCAPU max (FP32) so với viBERT-CAPU INT8: file nhỏ hơn 4 lần, mỗi đoạn nhanh hơn 18 lần, RAM ít hơn 2.0 lần.
- CunCAPU max (FP32) so với viBERT-CAPU FP32: file nhỏ hơn 16 lần, mỗi đoạn nhanh hơn 51 lần, RAM ít hơn 4.8 lần.
- CunCAPU max (FP32) và viBERT-CAPU INT8, câu viết tay: word acc 0.996 so với 0.974; F1 dấu câu 1.000 so với 0.889; F1 dấu phẩy 1.000 so với 0.857.
- CunCAPU max (FP32) và viBERT-CAPU FP32, bài văn: word acc 0.935 so với 0.926; F1 dấu câu 0.698 so với 0.666.
- CunCAPU max (FP32) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.935 so với 0.901; F1 dấu câu 0.728 so với 0.627; F1 dấu phẩy 0.634 so với 0.621.
- CunCAPU max (FP32) và viBERT-CAPU FP32, đoạn web: word acc 0.932 so với 0.923; F1 dấu câu 0.675 so với 0.616.
- Chạy offline trên CPU, không cần server. Một file ONNX và `vocab.json` là đủ cho Python, Node, trình duyệt, Rust, C# và Java.

## Model khác hơn ở đâu

- CunCAPU base (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu phẩy 0.708 so với 0.737.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu phẩy 0.625 so với 0.636.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu câu 0.627 so với 0.666; F1 dấu phẩy 0.630 so với 0.737.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: F1 dấu phẩy 0.572 so với 0.621.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu phẩy 0.572 so với 0.636.
- CunCAPU max (FP32) và viBERT-CAPU FP32, bài văn: F1 dấu phẩy 0.708 so với 0.737.
- CunCAPU max (FP32) và viBERT-CAPU FP32, đoạn web: F1 dấu phẩy 0.623 so với 0.636.

## Hạn chế đã biết

- Dấu phẩy là dấu khó nhất trên văn bản dài: F1 của base từ 0.62 đến 0.71. Người viết cũng đặt dấu phẩy khác nhau.
- `:` `?` `!` khó hơn dấu chấm. F1 của base trên văn bản web có các dấu này: `:` 0.62, `?` 0.85, `!` 0.53.
- Không có nhãn riêng cho `;` và `…`: model đặt `,` ở chỗ của `;`, còn `;` và `…` có sẵn thì giữ nguyên.
- Văn bản gõ không dấu mất nhiều tín hiệu: F1 dấu câu 0.61, trong khi có dấu là 0.70.
- Mặc định mỗi dòng được xử lý riêng. Văn bản bị ngắt dòng cần `join_lines=True`.
- Điểm tin cậy chưa được hiệu chỉnh. Phần CDATA và HTML không được bảo vệ.

## v1.1.0 so với v1.0.0

Cột v1.0.0 và cột v1.1.0 được đo trên cùng một máy, cùng bộ chấm, CPU 1 luồng. v1.0.0 được đo lại cho lần so sánh này. Số nào kém đi vẫn ghi nguyên như đo được.

### Dùng thật: `restore()` trên văn bản chưa từng thấy

Input là văn bản tham chiếu viết thường, bỏ dấu câu. Output được so từng từ (chữ hoa và dấu). Mỗi ô: word acc / F1 dấu câu / F1 dấu phẩy.

| Bộ test | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| câu viết tay (25) | 0.989 / 0.963 / 0.500 | 0.996 / 1.000 / 1.000 | 0.996 / 0.982 / 0.800 | 0.989 / 0.947 / 1.000 | 0.989 / 0.963 / 0.500 | 0.996 / 1.000 / 1.000 |
| câu khó, bộ 1 (31) | 0.951 / 0.795 / 0.625 | 0.953 / 0.797 / 0.625 | 0.945 / 0.792 / 0.581 | 0.956 / 0.823 / 0.710 | 0.947 / 0.777 / 0.625 | 0.953 / 0.797 / 0.625 |
| câu khó, bộ 3 (46) | 0.937 / 0.798 / 0.786 | 0.952 / 0.848 / 0.788 | 0.920 / 0.738 / 0.623 | 0.942 / 0.800 / 0.698 | 0.940 / 0.809 / 0.800 | 0.952 / 0.848 / 0.788 |
| câu khó, bộ 4 (32) | 0.953 / 0.779 / 0.581 | 0.978 / 0.881 / 0.815 | 0.948 / 0.734 / 0.571 | 0.965 / 0.829 / 0.667 | 0.955 / 0.786 / 0.600 | 0.975 / 0.870 / 0.815 |
| 6 bài văn, theo đoạn (28) | 0.914 / 0.542 / 0.548 | 0.936 / 0.700 / 0.708 | 0.907 / 0.511 / 0.521 | 0.922 / 0.627 / 0.630 | 0.914 / 0.535 / 0.540 | 0.935 / 0.698 / 0.708 |
| Wikipedia, bài không dùng để train, theo đoạn (300) | 0.920 / 0.659 / 0.564 | 0.934 / 0.727 / 0.635 | 0.914 / 0.638 / 0.539 | 0.920 / 0.672 / 0.572 | 0.921 / 0.660 / 0.562 | 0.935 / 0.728 / 0.634 |
| web, tập test FineWeb-2, theo đoạn (300) | 0.910 / 0.548 / 0.459 | 0.932 / 0.677 / 0.625 | 0.907 / 0.537 / 0.458 | 0.923 / 0.634 / 0.572 | 0.911 / 0.556 / 0.471 | 0.932 / 0.675 / 0.623 |

### Input khó và lạ

Đoạn văn web, Wikipedia và bài văn không dùng để train, biến đổi theo cách người dùng thật hay gửi. Mỗi ô: word acc / F1 dấu câu.

| Bộ test | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| chữ thường, không dấu câu | 0.914 / 0.584 | 0.933 / 0.696 | 0.910 / 0.571 | 0.920 / 0.638 | 0.914 / 0.587 | 0.933 / 0.694 |
| gõ không dấu | 0.886 / 0.408 | 0.914 / 0.610 | 0.885 / 0.415 | 0.898 / 0.528 | 0.886 / 0.405 | 0.914 / 0.612 |
| VIẾT HOA TOÀN BỘ | 0.912 / 0.581 | 0.933 / 0.695 | 0.908 / 0.570 | 0.921 / 0.638 | 0.912 / 0.586 | 0.933 / 0.695 |
| Viết Hoa Mỗi Từ | 0.913 / 0.576 | 0.933 / 0.697 | 0.909 / 0.569 | 0.920 / 0.640 | 0.913 / 0.579 | 0.933 / 0.694 |
| đã có sẵn một nửa dấu câu | 0.943 / 0.774 | 0.951 / 0.800 | 0.941 / 0.769 | 0.945 / 0.782 | 0.943 / 0.774 | 0.951 / 0.800 |
| ngắt dòng tuỳ ý, gọi mặc định | 0.790 / 0.288 | 0.782 / 0.317 | 0.783 / 0.285 | 0.775 / 0.294 | 0.789 / 0.286 | 0.782 / 0.316 |
| ngắt dòng tuỳ ý, `join_lines=True` | 0.914 / 0.584 | 0.933 / 0.696 | 0.910 / 0.571 | 0.920 / 0.638 | 0.914 / 0.587 | 0.933 / 0.694 |
| từ đệm ASR (ờ, à, ừm) | 0.901 / 0.515 | 0.911 / 0.573 | 0.898 / 0.511 | 0.897 / 0.525 | 0.902 / 0.516 | 0.911 / 0.574 |
| chen tiếng Anh | 0.902 / 0.515 | 0.921 / 0.632 | 0.901 / 0.516 | 0.910 / 0.587 | 0.903 / 0.520 | 0.921 / 0.631 |
| teencode / gõ sai | 0.903 / 0.558 | 0.924 / 0.673 | 0.897 / 0.551 | 0.911 / 0.612 | 0.903 / 0.562 | 0.924 / 0.674 |
| 10 đoạn trên một dòng 2.000+ âm tiết | 0.901 / 0.514 | 0.923 / 0.647 | 0.895 / 0.499 | 0.909 / 0.592 | 0.901 / 0.518 | 0.924 / 0.649 |
| văn bản đã đúng được giữ nguyên (tỉ lệ đoạn) | 0.656 | 0.769 | 0.660 | 0.778 | 0.635 | 0.766 |
| chạy `restore()` lần hai không đổi gì (tỉ lệ đoạn) | 0.947 | 1.000 | 0.967 | 1.000 | 0.960 | 1.000 |

### Mức nhãn, mọi bộ test

Chỉ so model, hai phiên bản dùng chung mã bao quanh. Mỗi ô: joint acc (đúng cả dấu và chữ hoa) / macro-F1 dấu câu / khớp cả câu. Với đoạn văn, khớp toàn bộ rất hiếm.

| Bộ test | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| gold: câu viết tay | 0.989 / 0.874 / 0.880 | 0.996 / 1.000 / 0.960 | 0.996 / 0.950 / 0.960 | 0.989 / 0.911 / 0.920 | 0.989 / 0.874 / 0.880 | 0.996 / 1.000 / 0.960 |
| silver: câu held-out do viBERT-CAPU gán nhãn | 0.980 / 0.798 / 0.743 | 0.982 / 0.786 / 0.758 | 0.978 / 0.772 / 0.719 | 0.978 / 0.756 / 0.725 | 0.980 / 0.795 / 0.742 | 0.982 / 0.787 / 0.763 |
| wiki: câu Wikipedia, bộ 1 | 0.924 / 0.467 / 0.328 | 0.930 / 0.638 / 0.324 | 0.922 / 0.578 / 0.301 | 0.921 / 0.472 / 0.284 | 0.924 / 0.469 / 0.321 | 0.930 / 0.638 / 0.323 |
| wiki2: câu Wikipedia, bộ 2 | 0.919 / 0.520 / 0.331 | 0.914 / 0.498 / 0.267 | 0.910 / 0.506 / 0.276 | 0.905 / 0.483 / 0.235 | 0.919 / 0.521 / 0.330 | 0.914 / 0.498 / 0.265 |
| long: đoạn văn do viBERT-CAPU gán nhãn | 0.945 / 0.635 / 0.412 | 0.938 / 0.647 / 0.306 | 0.942 / 0.621 / 0.402 | 0.931 / 0.590 / 0.275 | 0.945 / 0.639 / 0.417 | 0.938 / 0.649 / 0.304 |
| frozen: câu khó, bộ 1 | 0.945 / 0.637 / 0.355 | 0.948 / 0.731 / 0.387 | 0.937 / 0.715 / 0.419 | 0.950 / 0.750 / 0.452 | 0.944 / 0.625 / 0.323 | 0.948 / 0.731 / 0.387 |
| frozen3: câu khó, bộ 3 | 0.937 / 0.732 / 0.348 | 0.952 / 0.756 / 0.522 | 0.920 / 0.688 / 0.304 | 0.942 / 0.745 / 0.413 | 0.940 / 0.737 / 0.370 | 0.952 / 0.756 / 0.522 |
| frozen4: câu khó, bộ 4 | 0.953 / 0.786 / 0.438 | 0.978 / 0.885 / 0.750 | 0.948 / 0.704 / 0.406 | 0.965 / 0.738 / 0.531 | 0.955 / 0.790 / 0.469 | 0.975 / 0.872 / 0.719 |
| wikibig: Wikipedia, bài không dùng để train, theo câu | 0.943 / 0.580 / 0.336 | 0.948 / 0.536 / 0.370 | 0.941 / 0.532 / 0.328 | 0.941 / 0.526 / 0.341 | 0.943 / 0.580 / 0.336 | 0.948 / 0.536 / 0.372 |
| wikipara: Wikipedia, bài không dùng để train, theo đoạn | 0.921 / 0.589 / 0.027 | 0.935 / 0.618 / 0.066 | 0.915 / 0.579 / 0.020 | 0.922 / 0.596 / 0.057 | 0.921 / 0.588 / 0.025 | 0.935 / 0.619 / 0.067 |
| webtest: web, tập test FineWeb-2, theo câu | 0.940 / 0.664 / 0.328 | 0.951 / 0.719 / 0.410 | 0.938 / 0.651 / 0.316 | 0.946 / 0.701 / 0.379 | 0.940 / 0.668 / 0.333 | 0.951 / 0.720 / 0.410 |
| webpara: web, tập test FineWeb-2, theo đoạn | 0.911 / 0.509 / 0.010 | 0.933 / 0.632 / 0.034 | 0.908 / 0.463 / 0.013 | 0.924 / 0.586 / 0.028 | 0.912 / 0.510 / 0.013 | 0.933 / 0.635 / 0.034 |
| webmarks: văn bản web có `?` `!` `:` | 0.887 / 0.543 / 0.143 | 0.922 / 0.716 / 0.247 | 0.881 / 0.528 / 0.132 | 0.914 / 0.682 / 0.230 | 0.887 / 0.544 / 0.144 | 0.922 / 0.713 / 0.246 |

### Từng dấu trên văn bản web có `?` `!` `:` (webmarks)

Mỗi ô: F1 của dấu đó.

| Bộ test | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| `,` | 0.431 | 0.595 | 0.418 | 0.543 | 0.430 | 0.592 |
| `.` | 0.582 | 0.730 | 0.559 | 0.693 | 0.584 | 0.729 |
| `:` | 0.307 | 0.616 | 0.294 | 0.550 | 0.312 | 0.609 |
| `?` | 0.635 | 0.846 | 0.563 | 0.832 | 0.638 | 0.846 |
| `!` | 0.329 | 0.526 | 0.363 | 0.492 | 0.331 | 0.523 |

### Bộ test công khai độc lập

Nhãn do người làm, không dùng để train. Mỗi ô: micro-F1 dấu câu / joint acc. VietPunc không có chữ hoa nên joint acc ở đó chỉ tính dấu câu.

| Bộ test | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| UD Vietnamese-VTB test | 0.710 / 0.930 | 0.766 / 0.943 | 0.710 / 0.926 | 0.737 / 0.938 | 0.709 / 0.930 | 0.767 / 0.943 |
| UD Vietnamese-TueCL test | 0.719 / 0.949 | 0.734 / 0.948 | 0.719 / 0.949 | 0.725 / 0.949 | 0.717 / 0.948 | 0.738 / 0.948 |
| VietPunc News (first 2000) | 0.745 / 0.844 | 0.788 / 0.838 | 0.731 / 0.837 | 0.757 / 0.836 | 0.745 / 0.844 | 0.788 / 0.838 |
| VietPunc Novels (first 2000) | 0.608 / 0.869 | 0.673 / 0.858 | 0.613 / 0.861 | 0.642 / 0.856 | 0.610 / 0.869 | 0.674 / 0.858 |
| JointCapPunc test (first 2000) | 0.635 / 0.920 | 0.662 / 0.922 | 0.616 / 0.914 | 0.624 / 0.917 | 0.633 / 0.920 | 0.661 / 0.922 |

Input lạ (emoji, URL, mã, HTML, chữ Hán, toàn số, rỗng, một từ lặp 600 lần), số lần lỗi / số lần nội dung bị đổi: v1.0.0 base 0/0, lite 0/0, max 0/0; v1.1.0 base 0/0, lite 0/0, max 0/0.

### Dung lượng, tham số, tốc độ và bộ nhớ

Toàn bộ lệnh `restore()`, mỗi model chạy trong một tiến trình mới.

|  | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| dung lượng file (MB) | 6.11 | 7.25 | 2.25 | 2.30 | 23.86 | 28.27 |
| kiểu số | INT8 | INT8 | INT8 | INT8 | FP32 | FP32 |
| tham số | 5,958,955 | 7,070,763 | 2,154,235 | 2,191,867 | 5,958,955 | 7,070,763 |
| câu ngắn, trung vị (ms) | 0.48 | 0.43 | 0.28 | 0.23 | 1.06 | 1.51 |
| đoạn văn web (ms) | 3.5 | 2.9 | 1.8 | 1.3 | 7.4 | 8.5 |
| âm tiết mỗi giây | 29,332 | 35,533 | 57,656 | 80,819 | 13,781 | 11,939 |
| khởi động nguội (s) | 0.08 | 0.11 | 0.07 | 0.09 | 0.09 | 0.16 |
| RAM đỉnh (MB) | 84 | 88 | 74 | 74 | 120 | 132 |

### Những số kém đi

Tính ở ba chữ số thập phân. Dung lượng, tốc độ và RAM được tính khi chênh hơn 5%.

Trong 315 số được so sánh, 52 số của v1.1.0 kém hơn v1.0.0:

- max, khởi động nguội (s): 0.09, nay 0.16
- max, câu ngắn, trung vị (ms): 1.06, nay 1.51
- base, khởi động nguội (s): 0.08, nay 0.11
- lite, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.402, nay 0.275
- max, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.417, nay 0.304
- lite, khởi động nguội (s): 0.07, nay 0.09
- base, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.412, nay 0.306
- max, wiki2: câu Wikipedia, bộ 2, khớp cả câu: 0.330, nay 0.265
- base, wiki2: câu Wikipedia, bộ 2, khớp cả câu: 0.331, nay 0.267
- base, dung lượng file (MB): 6.11, nay 7.25
- max, dung lượng file (MB): 23.86, nay 28.27
- lite, wiki: câu Wikipedia, bộ 1, macro-F1 dấu câu: 0.578, nay 0.472
- max, đoạn văn web (ms): 7.4, nay 8.5
- lite, wiki2: câu Wikipedia, bộ 2, khớp cả câu: 0.276, nay 0.235
- max, âm tiết mỗi giây: 13,781, nay 11,939
- max, RAM đỉnh (MB): 120, nay 132
- base, wikibig: Wikipedia, bài không dùng để train, theo câu, macro-F1 dấu câu: 0.580, nay 0.536
- max, wikibig: Wikipedia, bài không dùng để train, theo câu, macro-F1 dấu câu: 0.580, nay 0.536
- lite, wiki: câu Wikipedia, bộ 1, khớp cả câu: 0.301, nay 0.284
- lite, long: đoạn văn do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.621, nay 0.590
- lite, wiki2: câu Wikipedia, bộ 2, macro-F1 dấu câu: 0.506, nay 0.483
- max, wiki2: câu Wikipedia, bộ 2, macro-F1 dấu câu: 0.521, nay 0.498
- base, wiki2: câu Wikipedia, bộ 2, macro-F1 dấu câu: 0.520, nay 0.498
- lite, gold: câu viết tay, khớp cả câu: 0.960, nay 0.920
- lite, gold: câu viết tay, macro-F1 dấu câu: 0.950, nay 0.911
- lite, câu viết tay (25), F1 dấu câu: 0.982, nay 0.947
- lite, silver: câu held-out do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.772, nay 0.756
- base, silver: câu held-out do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.798, nay 0.786
- max, câu khó, bộ 3 (46), F1 dấu phẩy: 0.800, nay 0.788
- max, VietPunc Novels (first 2000), joint acc: 0.869, nay 0.858
- base, VietPunc Novels (first 2000), joint acc: 0.869, nay 0.858
- lite, long: đoạn văn do viBERT-CAPU gán nhãn, joint acc: 0.942, nay 0.931
- lite, wikibig: Wikipedia, bài không dùng để train, theo câu, macro-F1 dấu câu: 0.532, nay 0.526
- max, silver: câu held-out do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.795, nay 0.787
- base, wiki: câu Wikipedia, bộ 1, khớp cả câu: 0.328, nay 0.324
- lite, ngắt dòng tuỳ ý, gọi mặc định, word acc: 0.783, nay 0.775
- base, ngắt dòng tuỳ ý, gọi mặc định, word acc: 0.790, nay 0.782
- max, ngắt dòng tuỳ ý, gọi mặc định, word acc: 0.789, nay 0.782
- max, long: đoạn văn do viBERT-CAPU gán nhãn, joint acc: 0.945, nay 0.938
- base, long: đoạn văn do viBERT-CAPU gán nhãn, joint acc: 0.945, nay 0.938
- lite, gold: câu viết tay, joint acc: 0.996, nay 0.989
- lite, câu viết tay (25), word acc: 0.996, nay 0.989
- base, VietPunc News (first 2000), joint acc: 0.844, nay 0.838
- max, VietPunc News (first 2000), joint acc: 0.844, nay 0.838
- lite, VietPunc Novels (first 2000), joint acc: 0.861, nay 0.856
- lite, wiki2: câu Wikipedia, bộ 2, joint acc: 0.910, nay 0.905
- base, wiki2: câu Wikipedia, bộ 2, joint acc: 0.919, nay 0.914
- max, wiki2: câu Wikipedia, bộ 2, joint acc: 0.919, nay 0.914
- lite, VietPunc News (first 2000), joint acc: 0.837, nay 0.836
- lite, từ đệm ASR (ờ, à, ừm), word acc: 0.898, nay 0.897
- base, UD Vietnamese-TueCL test, joint acc: 0.949, nay 0.948
- lite, wiki: câu Wikipedia, bộ 1, joint acc: 0.922, nay 0.921
