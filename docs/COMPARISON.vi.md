# CunCAPU v1.3.0: so sánh

Có hai phần: so với model công khai khác chạy được tiếng Việt, và so với phiên bản trước. Cùng máy, cùng input (văn bản tham chiếu viết thường, bỏ dấu câu), cùng bộ chấm, CPU 1 luồng.

## Model khác: tốc độ, dung lượng và bộ nhớ

| Model | Dung lượng file | Khởi động nguội | Câu ngắn (trung vị) | Đoạn văn | Thông lượng | RAM đỉnh |
|---|---:|---:|---:|---:|---:|---:|
| CunCAPU base (INT8) | 10.43 MB | 0.01 s | 0.23 ms | 2.1 ms | 47,511 âm tiết/s | 53 MB |
| CunCAPU lite (INT8) | 3.36 MB | 0.01 s | 0.07 ms | 0.7 ms | 149,750 âm tiết/s | 38 MB |
| CunCAPU max (INT8) | 19.20 MB | 0.03 s | 0.63 ms | 5.8 ms | 17,451 âm tiết/s | 69 MB |
| viBERT-CAPU INT8 | 115.71 MB | 1.04 s | 24.28 ms | 151.7 ms | 669 âm tiết/s | 261 MB |
| viBERT-CAPU FP32 | 459.45 MB | 3.12 s | 72.41 ms | 436.2 ms | 232 âm tiết/s | 628 MB |

## Model khác: độ chính xác trên văn bản chưa thấy

Mỗi ô: word acc / F1 dấu câu / F1 dấu phẩy.

| Model | câu viết tay | bài văn | đoạn Wikipedia | đoạn web |
|---|---:|---:|---:|---:|
| CunCAPU base (INT8) | 0.988 / 0.936 / 1.000 | 0.935 / 0.691 / 0.703 | 0.936 / 0.744 / 0.665 | 0.935 / 0.705 / 0.651 |
| CunCAPU lite (INT8) | 0.984 / 0.939 / 1.000 | 0.926 / 0.644 / 0.649 | 0.922 / 0.693 / 0.608 | 0.923 / 0.647 / 0.596 |
| CunCAPU max (INT8) | 0.988 / 0.939 / 1.000 | 0.938 / 0.698 / 0.699 | 0.937 / 0.741 / 0.658 | 0.937 / 0.713 / 0.652 |
| viBERT-CAPU INT8 | 0.971 / 0.875 / 0.800 | 0.927 / 0.663 / 0.740 | 0.880 / 0.611 / 0.608 | 0.917 / 0.592 / 0.617 |
| viBERT-CAPU FP32 | 0.959 / 0.833 / 0.800 | 0.930 / 0.673 / 0.765 | 0.902 / 0.625 / 0.618 | 0.922 / 0.612 / 0.631 |

## CunCAPU hơn ở đâu

- CunCAPU base (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 11 lần, mỗi đoạn nhanh hơn 72 lần, RAM ít hơn 4.9 lần.
- CunCAPU base (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 44 lần, mỗi đoạn nhanh hơn 208 lần, RAM ít hơn 11.8 lần.
- CunCAPU base (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.988 so với 0.971; F1 dấu câu 0.936 so với 0.875; F1 dấu phẩy 1.000 so với 0.800.
- CunCAPU base (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu câu 0.691 so với 0.673.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.936 so với 0.902; F1 dấu câu 0.744 so với 0.625; F1 dấu phẩy 0.665 so với 0.618.
- CunCAPU base (INT8) và viBERT-CAPU FP32, đoạn web: word acc 0.935 so với 0.922; F1 dấu câu 0.705 so với 0.612; F1 dấu phẩy 0.651 so với 0.631.
- CunCAPU lite (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 34 lần, mỗi đoạn nhanh hơn 217 lần, RAM ít hơn 6.9 lần.
- CunCAPU lite (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 137 lần, mỗi đoạn nhanh hơn 623 lần, RAM ít hơn 16.5 lần.
- CunCAPU lite (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.984 so với 0.971; F1 dấu câu 0.939 so với 0.875; F1 dấu phẩy 1.000 so với 0.800.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.922 so với 0.902; F1 dấu câu 0.693 so với 0.625.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu câu 0.647 so với 0.612.
- CunCAPU max (INT8) so với viBERT-CAPU INT8: file nhỏ hơn 6 lần, mỗi đoạn nhanh hơn 26 lần, RAM ít hơn 3.8 lần.
- CunCAPU max (INT8) so với viBERT-CAPU FP32: file nhỏ hơn 24 lần, mỗi đoạn nhanh hơn 75 lần, RAM ít hơn 9.1 lần.
- CunCAPU max (INT8) và viBERT-CAPU INT8, câu viết tay: word acc 0.988 so với 0.971; F1 dấu câu 0.939 so với 0.875; F1 dấu phẩy 1.000 so với 0.800.
- CunCAPU max (INT8) và viBERT-CAPU FP32, bài văn: word acc 0.938 so với 0.930; F1 dấu câu 0.698 so với 0.673.
- CunCAPU max (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: word acc 0.937 so với 0.902; F1 dấu câu 0.741 so với 0.625; F1 dấu phẩy 0.658 so với 0.618.
- CunCAPU max (INT8) và viBERT-CAPU FP32, đoạn web: word acc 0.937 so với 0.922; F1 dấu câu 0.713 so với 0.612; F1 dấu phẩy 0.652 so với 0.631.
- Chạy offline trên CPU, không cần server hay thư viện khác: Windows, Android, trình duyệt, Python, Rust, C# và Java.

## Model khác hơn ở đâu

- CunCAPU base (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu phẩy 0.703 so với 0.765.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu câu 0.644 so với 0.673; F1 dấu phẩy 0.649 so với 0.765.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn Wikipedia: F1 dấu phẩy 0.608 so với 0.618.
- CunCAPU lite (INT8) và viBERT-CAPU FP32, đoạn web: F1 dấu phẩy 0.596 so với 0.631.
- CunCAPU max (INT8) và viBERT-CAPU FP32, bài văn: F1 dấu phẩy 0.699 so với 0.765.

## Hạn chế đã biết

- Dấu phẩy là dấu khó nhất trên văn bản dài: F1 của base từ 0.65 đến 0.70. Người viết cũng đặt dấu phẩy khác nhau.
- `:` `?` `!` khó hơn dấu chấm. F1 của base trên văn bản web có các dấu này: `:` 0.64, `?` 0.85, `!` 0.46.
- Không có nhãn riêng cho `;` và `…`: model đặt `,` ở chỗ của `;`, còn `;` và `…` có sẵn thì giữ nguyên.
- Văn bản gõ không dấu mất nhiều tín hiệu: F1 dấu câu 0.65, trong khi có dấu là 0.72.
- Model đọc cả dấu xuống dòng và tự quyết định câu có hết ở đó không. Thơ và lời bài hát vẫn khó nhất: F1 dấu câu 0.52 và 0.53. Khi biết chắc dòng bị ngắt giữa câu, hãy truyền `join_lines=True`.
- Một dòng đơn, ngắn, không có dấu cuối có thể là tiêu đề, nên khoảng 5% câu ngắn trọn vẹn không được thêm dấu chấm. Nếu input luôn là câu trọn vẹn, hãy truyền `ensure_final_period=True`.
- Điểm tin cậy chưa được hiệu chỉnh. Phần CDATA và HTML không được bảo vệ.

## v1.3.0 so với v1.2.0

Cột v1.2.0 và cột v1.3.0 được đo trên cùng một máy, cùng bộ chấm, CPU 1 luồng. v1.2.0 được đo lại cho lần so sánh này. Số nào kém đi vẫn ghi nguyên như đo được.

### Dùng thật: `restore()` trên văn bản chưa từng thấy

Input là văn bản tham chiếu viết thường, bỏ dấu câu. Output được so từng từ (chữ hoa và dấu). Mỗi ô: word acc / F1 dấu câu / F1 dấu phẩy.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| câu viết tay (25) | 0.992 / 1.000 / 1.000 | 0.988 / 0.936 / 1.000 | 0.984 / 0.880 / 1.000 | 0.984 / 0.939 / 1.000 | 0.992 / 1.000 / 1.000 | 0.988 / 0.939 / 1.000 |
| câu khó, bộ 1 (31) | 0.952 / 0.792 / 0.621 | 0.896 / 0.735 / 0.667 | 0.961 / 0.831 / 0.581 | 0.925 / 0.771 / 0.643 | 0.953 / 0.792 / 0.621 | 0.884 / 0.704 / 0.625 |
| câu khó, bộ 3 (46) | 0.953 / 0.847 / 0.714 | 0.958 / 0.857 / 0.772 | 0.948 / 0.809 / 0.704 | 0.949 / 0.821 / 0.679 | 0.953 / 0.847 / 0.714 | 0.936 / 0.791 / 0.690 |
| câu khó, bộ 4 (32) | 0.980 / 0.891 / 0.846 | 0.963 / 0.804 / 0.643 | 0.968 / 0.836 / 0.593 | 0.975 / 0.877 / 0.759 | 0.980 / 0.891 / 0.846 | 0.977 / 0.883 / 0.800 |
| 6 bài văn, theo đoạn (28) | 0.941 / 0.711 / 0.698 | 0.935 / 0.691 / 0.703 | 0.925 / 0.628 / 0.635 | 0.926 / 0.644 / 0.649 | 0.939 / 0.704 / 0.693 | 0.938 / 0.698 / 0.699 |
| Wikipedia, bài không dùng để train, theo đoạn (300) | 0.936 / 0.737 / 0.649 | 0.936 / 0.744 / 0.665 | 0.923 / 0.685 / 0.594 | 0.922 / 0.693 / 0.608 | 0.937 / 0.740 / 0.652 | 0.937 / 0.741 / 0.658 |
| web, tập test FineWeb-2, theo đoạn (300) | 0.937 / 0.707 / 0.643 | 0.935 / 0.705 / 0.651 | 0.925 / 0.645 / 0.586 | 0.923 / 0.647 / 0.596 | 0.937 / 0.704 / 0.641 | 0.937 / 0.713 / 0.652 |

### Input khó và lạ

Đoạn văn web, Wikipedia và bài văn không dùng để train, biến đổi theo cách người dùng thật hay gửi. Mỗi ô: word acc / F1 dấu câu.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| chữ thường, không dấu câu | 0.938 / 0.717 | 0.935 / 0.717 | 0.923 / 0.651 | 0.924 / 0.664 | 0.938 / 0.715 | 0.938 / 0.723 |
| gõ không dấu | 0.923 / 0.655 | 0.921 / 0.654 | 0.905 / 0.569 | 0.904 / 0.570 | 0.923 / 0.653 | 0.922 / 0.659 |
| VIẾT HOA TOÀN BỘ | 0.938 / 0.715 | 0.936 / 0.715 | 0.924 / 0.655 | 0.924 / 0.664 | 0.938 / 0.716 | 0.937 / 0.722 |
| Viết Hoa Mỗi Từ | 0.938 / 0.717 | 0.936 / 0.718 | 0.923 / 0.654 | 0.924 / 0.666 | 0.938 / 0.714 | 0.937 / 0.721 |
| đã có sẵn một nửa dấu câu | 0.955 / 0.820 | 0.955 / 0.824 | 0.948 / 0.796 | 0.949 / 0.802 | 0.955 / 0.821 | 0.956 / 0.824 |
| ngắt dòng tuỳ ý, gọi mặc định | 0.933 / 0.703 | 0.921 / 0.666 | 0.916 / 0.628 | 0.899 / 0.584 | 0.933 / 0.700 | 0.920 / 0.661 |
| ngắt dòng tuỳ ý, `join_lines=True` | 0.938 / 0.717 | 0.935 / 0.717 | 0.923 / 0.651 | 0.924 / 0.664 | 0.938 / 0.715 | 0.938 / 0.723 |
| từ đệm ASR (ờ, à, ừm) | 0.930 / 0.677 | 0.929 / 0.689 | 0.917 / 0.618 | 0.917 / 0.626 | 0.930 / 0.677 | 0.930 / 0.683 |
| chen tiếng Anh | 0.927 / 0.666 | 0.926 / 0.675 | 0.914 / 0.601 | 0.915 / 0.618 | 0.927 / 0.664 | 0.928 / 0.673 |
| teencode / gõ sai | 0.928 / 0.692 | 0.924 / 0.691 | 0.914 / 0.633 | 0.913 / 0.639 | 0.927 / 0.688 | 0.926 / 0.695 |
| 10 đoạn trên một dòng 2.000+ âm tiết | 0.930 / 0.679 | 0.928 / 0.685 | 0.913 / 0.603 | 0.912 / 0.609 | 0.930 / 0.681 | 0.929 / 0.686 |
| văn bản đã đúng được giữ nguyên (tỉ lệ đoạn) | 0.789 | 0.748 | 0.783 | 0.774 | 0.783 | 0.767 |
| chạy `restore()` lần hai không đổi gì (tỉ lệ đoạn) | 1.000 | 1.000 | 1.000 | 0.993 | 1.000 | 1.000 |

### Mức nhãn, mọi bộ test

Chỉ so model, hai phiên bản dùng chung mã bao quanh. Mỗi ô: joint acc (đúng cả dấu và chữ hoa) / macro-F1 dấu câu / khớp cả câu. Với đoạn văn, khớp toàn bộ rất hiếm.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| gold: câu viết tay | 0.992 / 1.000 / 0.913 | 0.988 / 0.958 / 0.870 | 0.984 / 0.962 / 0.826 | 0.984 / 0.974 / 0.826 | 0.992 / 1.000 / 0.913 | 0.988 / 0.974 / 0.870 |
| silver: câu held-out do viBERT-CAPU gán nhãn | 0.981 / 0.801 / 0.777 | 0.981 / 0.802 / 0.775 | 0.978 / 0.759 / 0.736 | 0.977 / 0.745 / 0.736 | 0.981 / 0.797 / 0.775 | 0.981 / 0.803 / 0.778 |
| wiki: câu Wikipedia, bộ 1 | 0.934 / 0.749 / 0.370 | 0.934 / 0.749 / 0.360 | 0.925 / 0.711 / 0.318 | 0.925 / 0.728 / 0.335 | 0.934 / 0.743 / 0.370 | 0.934 / 0.752 / 0.372 |
| wiki2: câu Wikipedia, bộ 2 | 0.920 / 0.793 / 0.351 | 0.921 / 0.817 / 0.358 | 0.909 / 0.742 / 0.317 | 0.906 / 0.750 / 0.294 | 0.920 / 0.796 / 0.355 | 0.922 / 0.805 / 0.354 |
| long: đoạn văn do viBERT-CAPU gán nhãn | 0.933 / 0.817 / 0.572 | 0.929 / 0.797 / 0.543 | 0.928 / 0.775 / 0.526 | 0.929 / 0.789 / 0.546 | 0.932 / 0.814 / 0.578 | 0.931 / 0.806 / 0.557 |
| frozen: câu khó, bộ 1 | 0.946 / 0.940 / 0.400 | 0.889 / 0.863 / 0.500 | 0.955 / 0.954 / 0.433 | 0.917 / 0.892 / 0.533 | 0.947 / 0.940 / 0.433 | 0.878 / 0.854 / 0.467 |
| frozen3: câu khó, bộ 3 | 0.953 / 0.892 / 0.523 | 0.958 / 0.908 / 0.568 | 0.948 / 0.874 / 0.523 | 0.949 / 0.875 / 0.568 | 0.953 / 0.892 / 0.523 | 0.936 / 0.857 / 0.409 |
| frozen4: câu khó, bộ 4 | 0.980 / 0.955 / 0.688 | 0.963 / 0.945 / 0.562 | 0.968 / 0.955 / 0.625 | 0.975 / 0.961 / 0.656 | 0.980 / 0.955 / 0.688 | 0.977 / 0.956 / 0.688 |
| wikibig: Wikipedia, bài không dùng để train, theo câu | 0.949 / 0.814 / 0.388 | 0.947 / 0.814 / 0.363 | 0.941 / 0.794 / 0.333 | 0.939 / 0.789 / 0.320 | 0.949 / 0.815 / 0.383 | 0.948 / 0.815 / 0.376 |
| wikipara: Wikipedia, bài không dùng để train, theo đoạn | 0.937 / 0.800 / 0.085 | 0.936 / 0.797 / 0.066 | 0.925 / 0.751 / 0.057 | 0.923 / 0.762 / 0.069 | 0.938 / 0.802 / 0.083 | 0.937 / 0.795 / 0.087 |
| webtest: web, tập test FineWeb-2, theo câu | 0.952 / 0.727 / 0.410 | 0.950 / 0.720 / 0.398 | 0.945 / 0.691 / 0.375 | 0.944 / 0.698 / 0.362 | 0.952 / 0.726 / 0.410 | 0.950 / 0.725 / 0.410 |
| webpara: web, tập test FineWeb-2, theo đoạn | 0.938 / 0.657 / 0.039 | 0.937 / 0.663 / 0.043 | 0.927 / 0.609 / 0.025 | 0.926 / 0.592 / 0.019 | 0.938 / 0.655 / 0.039 | 0.939 / 0.660 / 0.058 |
| webmarks: văn bản web có `?` `!` `:` | 0.925 / 0.722 / 0.256 | 0.924 / 0.717 / 0.248 | 0.915 / 0.684 / 0.227 | 0.912 / 0.672 / 0.220 | 0.926 / 0.723 / 0.256 | 0.926 / 0.718 / 0.255 |
| headings: tiêu đề Wikipedia (không có dấu cuối) | 0.911 / 0.671 / 0.706 | 0.890 / 0.674 / 0.608 | 0.888 / 0.598 / 0.626 | 0.866 / 0.633 / 0.517 | 0.910 / 0.664 / 0.709 | 0.894 / 0.692 / 0.631 |
| webheadings: tiêu đề web (không có dấu cuối) | 0.886 / 0.705 / 0.472 | 0.875 / 0.738 / 0.394 | 0.869 / 0.644 / 0.378 | 0.860 / 0.710 / 0.303 | 0.886 / 0.703 / 0.473 | 0.877 / 0.732 / 0.405 |
| unfinished: câu bỏ dở (không có dấu cuối) | 0.920 / 0.561 / 0.262 | 0.918 / 0.560 / 0.245 | 0.907 / 0.485 / 0.198 | 0.906 / 0.494 / 0.195 | 0.920 / 0.565 / 0.264 | 0.920 / 0.574 / 0.252 |

### Từng dấu trên văn bản web có `?` `!` `:` (webmarks)

Mỗi ô: F1 của dấu đó.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| `,` | 0.621 | 0.623 | 0.562 | 0.563 | 0.621 | 0.627 |
| `.` | 0.736 | 0.739 | 0.701 | 0.692 | 0.738 | 0.737 |
| `:` | 0.630 | 0.642 | 0.572 | 0.586 | 0.633 | 0.650 |
| `?` | 0.854 | 0.851 | 0.822 | 0.814 | 0.852 | 0.851 |
| `!` | 0.505 | 0.464 | 0.465 | 0.400 | 0.507 | 0.459 |

### Bộ test công khai độc lập

Nhãn do người làm, không dùng để train. Mỗi ô: micro-F1 dấu câu / joint acc. VietPunc không có chữ hoa nên joint acc ở đó chỉ tính dấu câu.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| UD Vietnamese-VTB test | 0.751 / 0.941 | 0.762 / 0.942 | 0.717 / 0.932 | 0.724 / 0.930 | 0.749 / 0.940 | 0.766 / 0.942 |
| UD Vietnamese-TueCL test | 0.743 / 0.950 | 0.732 / 0.946 | 0.701 / 0.944 | 0.722 / 0.945 | 0.741 / 0.950 | 0.728 / 0.949 |
| VietPunc News (first 2000) | 0.784 / 0.837 | 0.778 / 0.835 | 0.756 / 0.835 | 0.750 / 0.832 | 0.785 / 0.838 | 0.785 / 0.836 |
| VietPunc Novels (first 2000) | 0.643 / 0.854 | 0.643 / 0.849 | 0.621 / 0.854 | 0.624 / 0.849 | 0.642 / 0.854 | 0.639 / 0.851 |
| JointCapPunc test (first 2000) | 0.669 / 0.921 | 0.671 / 0.917 | 0.638 / 0.916 | 0.646 / 0.912 | 0.669 / 0.921 | 0.668 / 0.919 |

### Văn bản ngoài miền

26 bộ, 6.727 văn bản từ các nguồn không có trong dữ liệu train, chọn trước khi train và không dùng để train. Một tham số, mức dễ để trống cuối của một dòng đơn, được chỉnh trên dữ liệu dev và được chỉnh lại sau khi xem kết quả lần đầu. Không công bố văn bản vì một số nguồn không ghi rõ giấy phép. Mỗi ô: word acc / F1 dấu câu. Ở tiêu đề và câu bỏ dở, đáp án đúng là không có dấu cuối.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| trung bình 26 bộ | 0.913 / 0.629 | 0.914 / 0.645 | 0.902 / 0.577 | 0.902 / 0.600 | 0.913 / 0.628 | 0.915 / 0.646 |
| bible: Kinh Thánh | 0.888 / 0.573 | 0.887 / 0.585 | 0.868 / 0.486 | 0.869 / 0.505 | 0.888 / 0.572 | 0.890 / 0.587 |
| court: bản án | 0.925 / 0.680 | 0.922 / 0.682 | 0.914 / 0.632 | 0.911 / 0.638 | 0.925 / 0.679 | 0.923 / 0.678 |
| law: văn bản luật | 0.966 / 0.816 | 0.963 / 0.806 | 0.950 / 0.722 | 0.949 / 0.736 | 0.966 / 0.811 | 0.966 / 0.819 |
| health: hỏi đáp sức khoẻ | 0.946 / 0.722 | 0.945 / 0.733 | 0.935 / 0.656 | 0.934 / 0.673 | 0.947 / 0.722 | 0.947 / 0.740 |
| medspeech: lời nói y khoa | 0.948 / 0.750 | 0.947 / 0.754 | 0.942 / 0.729 | 0.940 / 0.737 | 0.949 / 0.749 | 0.947 / 0.754 |
| spoken: văn nói | 0.935 / 0.665 | 0.932 / 0.671 | 0.930 / 0.644 | 0.928 / 0.644 | 0.935 / 0.666 | 0.933 / 0.663 |
| speech: câu đọc | 0.948 / 0.717 | 0.946 / 0.722 | 0.939 / 0.669 | 0.940 / 0.691 | 0.948 / 0.721 | 0.946 / 0.722 |
| talks: diễn thuyết | 0.918 / 0.610 | 0.917 / 0.610 | 0.908 / 0.558 | 0.908 / 0.568 | 0.919 / 0.611 | 0.921 / 0.626 |
| dialog: đối thoại trong truyện, giữ gạch đầu dòng | 0.847 / 0.480 | 0.857 / 0.528 | 0.837 / 0.449 | 0.843 / 0.490 | 0.846 / 0.475 | 0.857 / 0.524 |
| quotes: truyện, giữ ngoặc kép | 0.908 / 0.585 | 0.909 / 0.597 | 0.894 / 0.520 | 0.895 / 0.549 | 0.908 / 0.584 | 0.908 / 0.595 |
| novel: tiểu thuyết | 0.882 / 0.547 | 0.884 / 0.570 | 0.868 / 0.474 | 0.864 / 0.495 | 0.883 / 0.552 | 0.885 / 0.571 |
| long: chương truyện dài | 0.898 / 0.565 | 0.899 / 0.575 | 0.881 / 0.483 | 0.882 / 0.503 | 0.898 / 0.567 | 0.898 / 0.570 |
| verse: thơ | 0.816 / 0.261 | 0.878 / 0.532 | 0.807 / 0.236 | 0.870 / 0.487 | 0.818 / 0.261 | 0.880 / 0.528 |
| school: bài học, bài văn | 0.892 / 0.612 | 0.895 / 0.631 | 0.873 / 0.543 | 0.877 / 0.562 | 0.892 / 0.612 | 0.899 / 0.642 |
| comments: bình luận sản phẩm | 0.853 / 0.565 | 0.846 / 0.554 | 0.842 / 0.525 | 0.839 / 0.529 | 0.852 / 0.563 | 0.852 / 0.570 |
| codeswitch: chen tiếng Anh | 0.923 / 0.678 | 0.921 / 0.680 | 0.917 / 0.654 | 0.914 / 0.669 | 0.922 / 0.675 | 0.920 / 0.683 |
| mixedcase: tên như iPhone | 0.912 / 0.720 | 0.911 / 0.721 | 0.906 / 0.683 | 0.904 / 0.695 | 0.913 / 0.716 | 0.911 / 0.715 |
| numbers: nhiều số | 0.934 / 0.710 | 0.934 / 0.724 | 0.930 / 0.690 | 0.928 / 0.700 | 0.935 / 0.707 | 0.934 / 0.715 |
| questions: câu hỏi | 0.968 / 0.884 | 0.969 / 0.888 | 0.963 / 0.851 | 0.962 / 0.847 | 0.969 / 0.889 | 0.970 / 0.889 |
| tatoeba: câu ngắn thường ngày | 0.976 / 0.871 | 0.974 / 0.855 | 0.976 / 0.877 | 0.975 / 0.872 | 0.975 / 0.861 | 0.974 / 0.861 |
| enumeration: liệt kê | 0.899 / 0.733 | 0.898 / 0.740 | 0.887 / 0.680 | 0.885 / 0.696 | 0.899 / 0.733 | 0.900 / 0.743 |
| bullets: danh sách, giữ dấu đầu dòng | 0.939 / 0.687 | 0.939 / 0.711 | 0.928 / 0.620 | 0.924 / 0.653 | 0.939 / 0.685 | 0.942 / 0.711 |
| headings: tiêu đề (không có dấu cuối) | 0.926 / 0.369 | 0.890 / 0.268 | 0.904 / 0.245 | 0.872 / 0.218 | 0.922 / 0.351 | 0.891 / 0.265 |
| unfinished: câu bỏ dở (không có dấu cuối) | 0.901 / 0.437 | 0.906 / 0.483 | 0.890 / 0.384 | 0.890 / 0.429 | 0.902 / 0.439 | 0.908 / 0.483 |
| wrapped: ngắt dòng, gọi mặc định | 0.892 / 0.552 | 0.896 / 0.579 | 0.878 / 0.480 | 0.876 / 0.494 | 0.892 / 0.551 | 0.895 / 0.572 |
| wrapped_join: ngắt dòng, `join_lines=True` | 0.899 / 0.572 | 0.899 / 0.587 | 0.886 / 0.503 | 0.884 / 0.526 | 0.899 / 0.572 | 0.899 / 0.581 |

### Bộ câu khó của v1.3.0

Mới ở v1.3.0: 18 loại văn bản khó, 2.158 văn bản để phát triển và 2.143 văn bản để thử, không tài liệu nào nằm ở cả hai nửa. Số dưới đây là của nửa thử, không dùng để train hay để chọn bất cứ gì. Input giữ nguyên dấu xuống dòng. Không công bố văn bản vì một số nguồn không ghi rõ giấy phép. Mục danh sách có dấu chấm ở cuối hay không đều được tính đúng; hàng cuối chấm cả chỗ đó: ở đó 87% mục trong đáp án có dấu chấm. Mỗi ô: word acc / F1 dấu câu.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| trung bình 18 loại | 0.908 / 0.589 | 0.919 / 0.647 | 0.900 / 0.550 | 0.909 / 0.598 | 0.908 / 0.588 | 0.920 / 0.640 |
| thơ | 0.801 / 0.200 | 0.885 / 0.520 | 0.792 / 0.214 | 0.874 / 0.475 | 0.802 / 0.202 | 0.884 / 0.511 |
| lời kiểu bài hát | 0.773 / 0.194 | 0.857 / 0.530 | 0.766 / 0.187 | 0.832 / 0.448 | 0.772 / 0.188 | 0.849 / 0.474 |
| đối thoại, mỗi lượt một dòng | 0.889 / 0.609 | 0.923 / 0.738 | 0.885 / 0.596 | 0.911 / 0.719 | 0.889 / 0.611 | 0.929 / 0.757 |
| câu hỏi kèm câu trả lời ngắn | 0.857 / 0.427 | 0.846 / 0.473 | 0.853 / 0.420 | 0.843 / 0.482 | 0.857 / 0.417 | 0.860 / 0.487 |
| danh sách, giữ dấu đầu dòng | 0.978 / 0.480 | 0.977 / 0.524 | 0.975 / 0.362 | 0.970 / 0.418 | 0.978 / 0.475 | 0.975 / 0.440 |
| tiêu đề kèm đoạn văn | 0.950 / 0.746 | 0.951 / 0.753 | 0.938 / 0.680 | 0.938 / 0.690 | 0.950 / 0.743 | 0.953 / 0.760 |
| chương truyện dài | 0.881 / 0.528 | 0.885 / 0.550 | 0.870 / 0.481 | 0.869 / 0.494 | 0.882 / 0.532 | 0.882 / 0.542 |
| câu ngắn thường ngày | 0.904 / 0.594 | 0.927 / 0.713 | 0.904 / 0.616 | 0.911 / 0.665 | 0.905 / 0.596 | 0.927 / 0.697 |
| chat | 0.923 / 0.627 | 0.924 / 0.635 | 0.912 / 0.568 | 0.912 / 0.574 | 0.923 / 0.629 | 0.924 / 0.630 |
| bình luận | 0.886 / 0.511 | 0.886 / 0.532 | 0.885 / 0.499 | 0.880 / 0.507 | 0.887 / 0.517 | 0.892 / 0.557 |
| lời nói chép lại | 0.927 / 0.633 | 0.923 / 0.632 | 0.914 / 0.575 | 0.915 / 0.588 | 0.928 / 0.639 | 0.927 / 0.644 |
| giữ ngoặc kép | 0.930 / 0.679 | 0.928 / 0.680 | 0.920 / 0.627 | 0.919 / 0.633 | 0.930 / 0.677 | 0.928 / 0.676 |
| câu nhiều dấu phẩy | 0.931 / 0.773 | 0.935 / 0.789 | 0.922 / 0.727 | 0.924 / 0.750 | 0.931 / 0.773 | 0.929 / 0.769 |
| tên riêng | 0.956 / 0.808 | 0.956 / 0.813 | 0.952 / 0.783 | 0.951 / 0.779 | 0.956 / 0.801 | 0.956 / 0.810 |
| số và đơn vị | 0.965 / 0.821 | 0.964 / 0.824 | 0.960 / 0.788 | 0.958 / 0.791 | 0.964 / 0.818 | 0.962 / 0.809 |
| văn bản viết hoa toàn bộ | 0.947 / 0.725 | 0.940 / 0.698 | 0.935 / 0.669 | 0.934 / 0.675 | 0.947 / 0.724 | 0.943 / 0.710 |
| từ đệm và gõ sai | 0.929 / 0.644 | 0.925 / 0.624 | 0.918 / 0.585 | 0.917 / 0.573 | 0.930 / 0.647 | 0.927 / 0.641 |
| không dấu, bị ngắt dòng | 0.915 / 0.602 | 0.918 / 0.619 | 0.903 / 0.530 | 0.898 / 0.506 | 0.915 / 0.602 | 0.918 / 0.611 |
| danh sách, chấm cả dấu ở cuối mục | 0.903 / 0.259 | 0.899 / 0.295 | 0.901 / 0.238 | 0.893 / 0.254 | 0.904 / 0.261 | 0.897 / 0.264 |

Input lạ (emoji, URL, mã, HTML, chữ Hán, toàn số, rỗng, một từ lặp 600 lần), số lần lỗi / số lần nội dung bị đổi: v1.2.0 base 0/0, lite 0/0, max 0/0; v1.3.0 base 0/0, lite 0/0, max 0/0.

### Dung lượng, tham số, tốc độ và bộ nhớ

Toàn bộ lệnh `restore()`, mỗi model chạy trong một tiến trình mới.

|  | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| dung lượng file (MB) | 7.25 | 10.43 | 2.30 | 3.36 | 28.27 | 19.20 |
| kiểu số | INT8 | INT8 | INT8 | INT8 | FP32 | INT8 |
| tham số | 7,070,763 | 10,244,643 | 2,191,867 | 3,248,899 | 7,070,763 | 18,928,675 |
| câu ngắn, trung vị (ms) | 0.50 | 0.23 | 0.23 | 0.07 | 1.43 | 0.63 |
| đoạn văn web (ms) | 3.0 | 2.1 | 1.3 | 0.7 | 8.4 | 5.8 |
| âm tiết mỗi giây | 33,912 | 47,511 | 79,662 | 149,750 | 11,905 | 17,451 |
| khởi động nguội (s) | 0.06 | 0.01 | 0.04 | 0.01 | 0.06 | 0.03 |
| RAM đỉnh (MB) | 89 | 53 | 74 | 38 | 134 | 69 |

### Những số kém đi

Tính ở ba chữ số thập phân. Dung lượng, tốc độ và RAM được tính khi chênh hơn 5%.

Trong 624 số được so sánh, 257 số của v1.3.0 kém hơn v1.2.0:

- lite, dung lượng file (MB): 2.30, nay 3.36
- base, dung lượng file (MB): 7.25, nay 10.43
- base, headings: tiêu đề (không có dấu cuối), F1 dấu câu: 0.369, nay 0.268
- max, headings: tiêu đề (không có dấu cuối), F1 dấu câu: 0.351, nay 0.265
- base, câu khó, bộ 4 (32), F1 dấu phẩy: 0.846, nay 0.643
- base, wikipara: Wikipedia, bài không dùng để train, theo đoạn, khớp cả câu: 0.085, nay 0.066
- max, frozen3: câu khó, bộ 3, khớp cả câu: 0.523, nay 0.409
- lite, webpara: web, tập test FineWeb-2, theo đoạn, khớp cả câu: 0.025, nay 0.019
- lite, webheadings: tiêu đề web (không có dấu cuối), khớp cả câu: 0.378, nay 0.303
- base, frozen4: câu khó, bộ 4, khớp cả câu: 0.688, nay 0.562
- lite, headings: tiêu đề Wikipedia (không có dấu cuối), khớp cả câu: 0.626, nay 0.517
- base, webheadings: tiêu đề web (không có dấu cuối), khớp cả câu: 0.472, nay 0.394
- max, webheadings: tiêu đề web (không có dấu cuối), khớp cả câu: 0.473, nay 0.405
- lite, `!`, F1: 0.465, nay 0.400
- base, headings: tiêu đề Wikipedia (không có dấu cuối), khớp cả câu: 0.706, nay 0.608
- max, câu khó, bộ 1 (31), F1 dấu câu: 0.792, nay 0.704
- max, headings: tiêu đề Wikipedia (không có dấu cuối), khớp cả câu: 0.709, nay 0.631
- lite, headings: tiêu đề (không có dấu cuối), F1 dấu câu: 0.245, nay 0.218
- base, câu khó, bộ 4 (32), F1 dấu câu: 0.891, nay 0.804
- max, `!`, F1: 0.507, nay 0.459
- max, frozen: câu khó, bộ 1, macro-F1 dấu câu: 0.940, nay 0.854
- base, frozen: câu khó, bộ 1, macro-F1 dấu câu: 0.940, nay 0.863
- base, `!`, F1: 0.505, nay 0.464
- max, danh sách, giữ dấu đầu dòng, F1 dấu câu: 0.475, nay 0.440
- max, frozen: câu khó, bộ 1, joint acc: 0.947, nay 0.878
- base, câu khó, bộ 1 (31), F1 dấu câu: 0.792, nay 0.735
- max, câu khó, bộ 1 (31), word acc: 0.953, nay 0.884
- lite, câu khó, bộ 1 (31), F1 dấu câu: 0.831, nay 0.771
- lite, wiki2: câu Wikipedia, bộ 2, khớp cả câu: 0.317, nay 0.294
- lite, ngắt dòng tuỳ ý, gọi mặc định, F1 dấu câu: 0.628, nay 0.584
- max, câu khó, bộ 3 (46), F1 dấu câu: 0.847, nay 0.791
- lite, frozen: câu khó, bộ 1, macro-F1 dấu câu: 0.954, nay 0.892
- base, unfinished: câu bỏ dở (không có dấu cuối), khớp cả câu: 0.262, nay 0.245
- base, câu viết tay (25), F1 dấu câu: 1.000, nay 0.936
- base, wikibig: Wikipedia, bài không dùng để train, theo câu, khớp cả câu: 0.388, nay 0.363
- max, câu viết tay (25), F1 dấu câu: 1.000, nay 0.939
- base, frozen: câu khó, bộ 1, joint acc: 0.946, nay 0.889
- base, câu khó, bộ 1 (31), word acc: 0.952, nay 0.896
- max, ngắt dòng tuỳ ý, gọi mặc định, F1 dấu câu: 0.700, nay 0.661
- max, câu khó, bộ 4 (32), F1 dấu phẩy: 0.846, nay 0.800
- base, văn bản đã đúng được giữ nguyên (tỉ lệ đoạn), word acc: 0.789, nay 0.748
- base, ngắt dòng tuỳ ý, gọi mặc định, F1 dấu câu: 0.703, nay 0.666
- base, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.572, nay 0.543
- max, gold: câu viết tay, khớp cả câu: 0.913, nay 0.870
- base, gold: câu viết tay, khớp cả câu: 0.913, nay 0.870
- lite, không dấu, bị ngắt dòng, F1 dấu câu: 0.530, nay 0.506
- max, unfinished: câu bỏ dở (không có dấu cuối), khớp cả câu: 0.264, nay 0.252
- base, gold: câu viết tay, macro-F1 dấu câu: 1.000, nay 0.958
- max, frozen3: câu khó, bộ 3, macro-F1 dấu câu: 0.892, nay 0.857
- lite, frozen: câu khó, bộ 1, joint acc: 0.955, nay 0.917
- base, headings: tiêu đề (không có dấu cuối), word acc: 0.926, nay 0.890
- lite, câu khó, bộ 1 (31), word acc: 0.961, nay 0.925
- base, văn bản viết hoa toàn bộ, F1 dấu câu: 0.725, nay 0.698
- lite, wikibig: Wikipedia, bài không dùng để train, theo câu, khớp cả câu: 0.333, nay 0.320
- lite, câu khó, bộ 3 (46), F1 dấu phẩy: 0.704, nay 0.679
- lite, headings: tiêu đề (không có dấu cuối), word acc: 0.904, nay 0.872
- max, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.578, nay 0.557
- max, câu khó, bộ 3 (46), F1 dấu phẩy: 0.714, nay 0.690
- lite, webtest: web, tập test FineWeb-2, theo câu, khớp cả câu: 0.375, nay 0.362
- max, headings: tiêu đề (không có dấu cuối), word acc: 0.922, nay 0.891
- base, từ đệm và gõ sai, F1 dấu câu: 0.644, nay 0.624
- lite, webmarks: văn bản web có `?` `!` `:`, khớp cả câu: 0.227, nay 0.220
- base, webmarks: văn bản web có `?` `!` `:`, khớp cả câu: 0.256, nay 0.248
- base, webtest: web, tập test FineWeb-2, theo câu, khớp cả câu: 0.410, nay 0.398
- base, 6 bài văn, theo đoạn (28), F1 dấu câu: 0.711, nay 0.691
- lite, webpara: web, tập test FineWeb-2, theo đoạn, macro-F1 dấu câu: 0.609, nay 0.592
- base, wiki: câu Wikipedia, bộ 1, khớp cả câu: 0.370, nay 0.360
- max, gold: câu viết tay, macro-F1 dấu câu: 1.000, nay 0.974
- base, long: đoạn văn do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.817, nay 0.797
- lite, headings: tiêu đề Wikipedia (không có dấu cuối), joint acc: 0.888, nay 0.866
- base, headings: tiêu đề Wikipedia (không có dấu cuối), joint acc: 0.911, nay 0.890
- lite, từ đệm và gõ sai, F1 dấu câu: 0.585, nay 0.573
- max, văn bản đã đúng được giữ nguyên (tỉ lệ đoạn), word acc: 0.783, nay 0.767
- max, wikibig: Wikipedia, bài không dùng để train, theo câu, khớp cả câu: 0.383, nay 0.376
- base, comments: bình luận sản phẩm, F1 dấu câu: 0.565, nay 0.554
- max, văn bản viết hoa toàn bộ, F1 dấu câu: 0.724, nay 0.710
- lite, ngắt dòng tuỳ ý, gọi mặc định, word acc: 0.916, nay 0.899
- max, headings: tiêu đề Wikipedia (không có dấu cuối), joint acc: 0.910, nay 0.894
- lite, silver: câu held-out do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.759, nay 0.745
- max, frozen3: câu khó, bộ 3, joint acc: 0.953, nay 0.936
- max, câu khó, bộ 3 (46), word acc: 0.953, nay 0.936
- base, tatoeba: câu ngắn thường ngày, F1 dấu câu: 0.871, nay 0.855
- max, UD Vietnamese-TueCL test, micro-F1 dấu câu: 0.741, nay 0.728
- base, frozen4: câu khó, bộ 4, joint acc: 0.980, nay 0.963
- base, câu khó, bộ 4 (32), word acc: 0.980, nay 0.963
- lite, webmarks: văn bản web có `?` `!` `:`, macro-F1 dấu câu: 0.684, nay 0.672
- base, UD Vietnamese-TueCL test, micro-F1 dấu câu: 0.743, nay 0.732
- max, ngắt dòng tuỳ ý, gọi mặc định, word acc: 0.933, nay 0.920
- base, câu hỏi kèm câu trả lời ngắn, word acc: 0.857, nay 0.846
- lite, `.`, F1: 0.701, nay 0.692
- base, ngắt dòng tuỳ ý, gọi mặc định, word acc: 0.933, nay 0.921
- lite, unfinished: câu bỏ dở (không có dấu cuối), khớp cả câu: 0.198, nay 0.195
- base, law: văn bản luật, F1 dấu câu: 0.816, nay 0.806
- lite, câu hỏi kèm câu trả lời ngắn, word acc: 0.853, nay 0.843
- lite, văn bản đã đúng được giữ nguyên (tỉ lệ đoạn), word acc: 0.783, nay 0.774
- base, webheadings: tiêu đề web (không có dấu cuối), joint acc: 0.886, nay 0.875
- max, số và đơn vị, F1 dấu câu: 0.818, nay 0.809
- lite, webheadings: tiêu đề web (không có dấu cuối), joint acc: 0.869, nay 0.860
- base, frozen4: câu khó, bộ 4, macro-F1 dấu câu: 0.955, nay 0.945
- max, webheadings: tiêu đề web (không có dấu cuối), joint acc: 0.886, nay 0.877
- lite, `?`, F1: 0.822, nay 0.814
- max, long: đoạn văn do viBERT-CAPU gán nhãn, macro-F1 dấu câu: 0.814, nay 0.806
- base, webtest: web, tập test FineWeb-2, theo câu, macro-F1 dấu câu: 0.727, nay 0.720
- max, 6 bài văn, theo đoạn (28), F1 dấu câu: 0.704, nay 0.698
- max, từ đệm và gõ sai, F1 dấu câu: 0.647, nay 0.641
- lite, danh sách, chấm cả dấu ở cuối mục, word acc: 0.901, nay 0.893
- max, wikipara: Wikipedia, bài không dùng để train, theo đoạn, macro-F1 dấu câu: 0.802, nay 0.795
- max, câu khó, bộ 4 (32), F1 dấu câu: 0.891, nay 0.883
- base, comments: bình luận sản phẩm, word acc: 0.853, nay 0.846
- max, danh sách, chấm cả dấu ở cuối mục, word acc: 0.904, nay 0.897
- base, văn bản viết hoa toàn bộ, word acc: 0.947, nay 0.940
- lite, VietPunc News (first 2000), micro-F1 dấu câu: 0.756, nay 0.750
- base, VietPunc News (first 2000), micro-F1 dấu câu: 0.784, nay 0.778
- lite, chạy `restore()` lần hai không đổi gì (tỉ lệ đoạn), word acc: 1.000, nay 0.993
- max, webmarks: văn bản web có `?` `!` `:`, macro-F1 dấu câu: 0.723, nay 0.718
- base, webmarks: văn bản web có `?` `!` `:`, macro-F1 dấu câu: 0.722, nay 0.717
- lite, VietPunc Novels (first 2000), joint acc: 0.854, nay 0.849
- base, VietPunc Novels (first 2000), joint acc: 0.854, nay 0.849
- base, 6 bài văn, theo đoạn (28), word acc: 0.941, nay 0.935
- lite, wikibig: Wikipedia, bài không dùng để train, theo câu, macro-F1 dấu câu: 0.794, nay 0.789
- lite, bình luận, word acc: 0.885, nay 0.880
- lite, không dấu, bị ngắt dòng, word acc: 0.903, nay 0.898
- lite, tatoeba: câu ngắn thường ngày, F1 dấu câu: 0.877, nay 0.872
- max, câu nhiều dấu phẩy, F1 dấu câu: 0.773, nay 0.769
- max, VietPunc Novels (first 2000), micro-F1 dấu câu: 0.642, nay 0.639
- base, từ đệm và gõ sai, word acc: 0.929, nay 0.925
- lite, questions: câu hỏi, F1 dấu câu: 0.851, nay 0.847
- lite, tên riêng, F1 dấu câu: 0.783, nay 0.779
- base, danh sách, chấm cả dấu ở cuối mục, word acc: 0.903, nay 0.899
- lite, novel: tiểu thuyết, word acc: 0.868, nay 0.864
- base, `?`, F1: 0.854, nay 0.851
- max, văn bản viết hoa toàn bộ, word acc: 0.947, nay 0.943
- lite, danh sách, giữ dấu đầu dòng, word acc: 0.975, nay 0.970
- max, webmarks: văn bản web có `?` `!` `:`, khớp cả câu: 0.256, nay 0.255
- max, wiki2: câu Wikipedia, bộ 2, khớp cả câu: 0.355, nay 0.354
- max, gold: câu viết tay, joint acc: 0.992, nay 0.988
- max, câu viết tay (25), word acc: 0.992, nay 0.988
- base, gold: câu viết tay, joint acc: 0.992, nay 0.988
- base, câu viết tay (25), word acc: 0.992, nay 0.988
- base, UD Vietnamese-TueCL test, joint acc: 0.950, nay 0.946
- max, danh sách, giữ dấu đầu dòng, word acc: 0.978, nay 0.975
- lite, comments: bình luận sản phẩm, word acc: 0.842, nay 0.839
- base, JointCapPunc test (first 2000), joint acc: 0.921, nay 0.917
- max, spoken: văn nói, F1 dấu câu: 0.666, nay 0.663
- lite, bullets: danh sách, giữ dấu đầu dòng, word acc: 0.928, nay 0.924
- base, long: đoạn văn do viBERT-CAPU gán nhãn, joint acc: 0.933, nay 0.929
- base, lời nói chép lại, word acc: 0.927, nay 0.923
- base, wikipara: Wikipedia, bài không dùng để train, theo đoạn, macro-F1 dấu câu: 0.800, nay 0.797
- base, silver: câu held-out do viBERT-CAPU gán nhãn, khớp cả câu: 0.777, nay 0.775
- base, teencode / gõ sai, word acc: 0.928, nay 0.924
- base, law: văn bản luật, word acc: 0.966, nay 0.963
- lite, JointCapPunc test (first 2000), joint acc: 0.916, nay 0.912
- lite, codeswitch: chen tiếng Anh, word acc: 0.917, nay 0.914
- max, frozen4: câu khó, bộ 4, joint acc: 0.980, nay 0.977
- max, câu khó, bộ 4 (32), word acc: 0.980, nay 0.977
- lite, VietPunc News (first 2000), joint acc: 0.835, nay 0.832
- max, từ đệm và gõ sai, word acc: 0.930, nay 0.927
- base, web, tập test FineWeb-2, theo đoạn (300), F1 dấu câu: 0.707, nay 0.705
- max, VietPunc Novels (first 2000), joint acc: 0.854, nay 0.851
- lite, court: bản án, word acc: 0.914, nay 0.911
- lite, webmarks: văn bản web có `?` `!` `:`, joint acc: 0.915, nay 0.912
- base, court: bản án, word acc: 0.925, nay 0.922
- base, spoken: văn nói, word acc: 0.935, nay 0.932
- base, web, tập test FineWeb-2, theo đoạn (300), word acc: 0.937, nay 0.935
- base, ngắt dòng tuỳ ý, `join_lines=True`, word acc: 0.938, nay 0.935
- base, chữ thường, không dấu câu, word acc: 0.938, nay 0.935
- base, unfinished: câu bỏ dở (không có dấu cuối), joint acc: 0.920, nay 0.918
- base, gõ không dấu, word acc: 0.923, nay 0.921
- lite, wiki2: câu Wikipedia, bộ 2, joint acc: 0.909, nay 0.906
- max, JointCapPunc test (first 2000), joint acc: 0.921, nay 0.919
- max, codeswitch: chen tiếng Anh, word acc: 0.922, nay 0.920
- max, số và đơn vị, word acc: 0.964, nay 0.962
- lite, spoken: văn nói, word acc: 0.930, nay 0.928
- lite, enumeration: liệt kê, word acc: 0.887, nay 0.885
- base, VietPunc News (first 2000), joint acc: 0.837, nay 0.835
- max, câu nhiều dấu phẩy, word acc: 0.931, nay 0.929
- base, wikibig: Wikipedia, bài không dùng để train, theo câu, joint acc: 0.949, nay 0.947
- max, mixedcase: tên như iPhone, word acc: 0.913, nay 0.911
- lite, số và đơn vị, word acc: 0.960, nay 0.958
- max, court: bản án, word acc: 0.925, nay 0.923
- base, 10 đoạn trên một dòng 2.000+ âm tiết, word acc: 0.930, nay 0.928
- max, speech: câu đọc, word acc: 0.948, nay 0.946
- lite, web, tập test FineWeb-2, theo đoạn (300), word acc: 0.925, nay 0.923
- lite, wikipara: Wikipedia, bài không dùng để train, theo đoạn, joint acc: 0.925, nay 0.923
- base, unfinished: câu bỏ dở (không có dấu cuối), macro-F1 dấu câu: 0.561, nay 0.560
- base, VIẾT HOA TOÀN BỘ, word acc: 0.938, nay 0.936
- lite, medspeech: lời nói y khoa, word acc: 0.942, nay 0.940
- lite, numbers: nhiều số, word acc: 0.930, nay 0.928
- base, giữ ngoặc kép, word acc: 0.930, nay 0.928
- lite, wrapped_join: ngắt dòng, `join_lines=True`, word acc: 0.886, nay 0.884
- lite, wikibig: Wikipedia, bài không dùng để train, theo câu, joint acc: 0.941, nay 0.939
- base, speech: câu đọc, word acc: 0.948, nay 0.946
- base, webtest: web, tập test FineWeb-2, theo câu, joint acc: 0.952, nay 0.950
- lite, mixedcase: tên như iPhone, word acc: 0.906, nay 0.904
- lite, wrapped: ngắt dòng, gọi mặc định, word acc: 0.878, nay 0.876
- lite, UD Vietnamese-VTB test, joint acc: 0.932, nay 0.930
- max, long: đoạn văn do viBERT-CAPU gán nhãn, joint acc: 0.932, nay 0.931
- max, spoken: văn nói, word acc: 0.935, nay 0.933
- max, `.`, F1: 0.738, nay 0.737
- base, wikipara: Wikipedia, bài không dùng để train, theo đoạn, joint acc: 0.937, nay 0.936
- lite, unfinished: câu bỏ dở (không có dấu cuối), joint acc: 0.907, nay 0.906
- base, Viết Hoa Mỗi Từ, word acc: 0.938, nay 0.936
- base, mixedcase: tên như iPhone, word acc: 0.912, nay 0.911
- base, codeswitch: chen tiếng Anh, word acc: 0.923, nay 0.921
- lite, chương truyện dài, word acc: 0.870, nay 0.869
- max, UD Vietnamese-TueCL test, joint acc: 0.950, nay 0.949
- lite, questions: câu hỏi, word acc: 0.963, nay 0.962
- max, VietPunc News (first 2000), joint acc: 0.838, nay 0.836
- max, gõ không dấu, word acc: 0.923, nay 0.922
- max, giữ ngoặc kép, F1 dấu câu: 0.677, nay 0.676
- max, 10 đoạn trên một dòng 2.000+ âm tiết, word acc: 0.930, nay 0.929
- lite, webtest: web, tập test FineWeb-2, theo câu, joint acc: 0.945, nay 0.944
- max, webtest: web, tập test FineWeb-2, theo câu, joint acc: 0.952, nay 0.950
- base, talks: diễn thuyết, word acc: 0.918, nay 0.917
- max, giữ ngoặc kép, word acc: 0.930, nay 0.928
- max, `?`, F1: 0.852, nay 0.851
- base, webpara: web, tập test FineWeb-2, theo đoạn, joint acc: 0.938, nay 0.937
- base, medspeech: lời nói y khoa, word acc: 0.948, nay 0.947
- max, medspeech: lời nói y khoa, word acc: 0.949, nay 0.947
- base, số và đơn vị, word acc: 0.965, nay 0.964
- base, tatoeba: câu ngắn thường ngày, word acc: 0.976, nay 0.974
- base, danh sách, giữ dấu đầu dòng, word acc: 0.978, nay 0.977
- base, gõ không dấu, F1 dấu câu: 0.655, nay 0.654
- lite, giữ ngoặc kép, word acc: 0.920, nay 0.919
- base, webmarks: văn bản web có `?` `!` `:`, joint acc: 0.925, nay 0.924
- lite, webpara: web, tập test FineWeb-2, theo đoạn, joint acc: 0.927, nay 0.926
- lite, gõ không dấu, word acc: 0.905, nay 0.904
- max, court: bản án, F1 dấu câu: 0.679, nay 0.678
- base, teencode / gõ sai, F1 dấu câu: 0.692, nay 0.691
- base, enumeration: liệt kê, word acc: 0.899, nay 0.898
- lite, 10 đoạn trên một dòng 2.000+ âm tiết, word acc: 0.913, nay 0.912
- max, mixedcase: tên như iPhone, F1 dấu câu: 0.716, nay 0.715
- max, teencode / gõ sai, word acc: 0.927, nay 0.926
- max, numbers: nhiều số, word acc: 0.935, nay 0.934
- max, wikipara: Wikipedia, bài không dùng để train, theo đoạn, joint acc: 0.938, nay 0.937
- base, health: hỏi đáp sức khoẻ, word acc: 0.946, nay 0.945
- lite, silver: câu held-out do viBERT-CAPU gán nhãn, joint acc: 0.978, nay 0.977
- max, lời nói chép lại, word acc: 0.928, nay 0.927
- max, tatoeba: câu ngắn thường ngày, word acc: 0.975, nay 0.974
- lite, tatoeba: câu ngắn thường ngày, word acc: 0.976, nay 0.975
- lite, health: hỏi đáp sức khoẻ, word acc: 0.935, nay 0.934
- max, wikibig: Wikipedia, bài không dùng để train, theo câu, joint acc: 0.949, nay 0.948
- lite, law: văn bản luật, word acc: 0.950, nay 0.949
- max, webtest: web, tập test FineWeb-2, theo câu, macro-F1 dấu câu: 0.726, nay 0.725
- base, bible: Kinh Thánh, word acc: 0.888, nay 0.887
- lite, từ đệm và gõ sai, word acc: 0.918, nay 0.917
- lite, teencode / gõ sai, word acc: 0.914, nay 0.913
- base, chen tiếng Anh, word acc: 0.927, nay 0.926
- lite, văn bản viết hoa toàn bộ, word acc: 0.935, nay 0.934
- max, VIẾT HOA TOÀN BỘ, word acc: 0.938, nay 0.937
- max, 6 bài văn, theo đoạn (28), word acc: 0.939, nay 0.938
- base, từ đệm ASR (ờ, à, ừm), word acc: 0.930, nay 0.929
- max, Viết Hoa Mỗi Từ, word acc: 0.938, nay 0.937
- lite, Wikipedia, bài không dùng để train, theo đoạn (300), word acc: 0.923, nay 0.922
- base, lời nói chép lại, F1 dấu câu: 0.633, nay 0.632
- lite, tên riêng, word acc: 0.952, nay 0.951
- max, JointCapPunc test (first 2000), micro-F1 dấu câu: 0.669, nay 0.668
