# CunCAPU v1.1.0

CunCAPU khôi phục dấu câu và chữ hoa cho văn bản tiếng Việt, chạy offline trên CPU. Bản này có model train mới và các sửa lỗi trong wrapper Python. Input và output của model ONNX giống v1.0.0.

## Có gì mới

- Tất cả model được train lại. Model sâu hơn trước (base có 12 block) và học từ một encoder đã fine-tune cho tác vụ này, bắt đầu từ checkpoint CC-BY-SA-4.0 dragonSwing/vibert-capu. Văn bản train là Wikipedia tiếng Việt, văn bản web FineWeb-2 và một phần nhỏ văn bản chat và câu hỏi tổng hợp.
- Từ có chữ hoa bên trong như `iPhone`, `YouTube`, `mRNA` được giữ nguyên cách viết. Đơn vị đứng sau số như `50kg` không bị viết hoa ở đầu câu.
- Từ trong ngoặc kép thẳng giờ cũng được viết hoa như từ trong ngoặc kép cong. JSON, câu lệnh và đoạn chỉ có ký tự ASCII trong ngoặc được giữ nguyên.
- Văn bản đã có dấu câu và chữ hoa ít bị sửa hơn: chỉ thêm dấu hoặc đổi hoa/thường khi model thật sự chắc.
- Dấu câu đứng riêng sau khoảng trắng (`đẹp .`) được tính là dấu câu, nên không bị thêm dấu thứ hai.
- Không thêm dấu trước ngoặc mở hoặc gạch ngang, hay giữa một từ và URL dính liền nó.

## File

| File | Dung lượng | Lượng tử | Tham số | SHA-256 |
|---|---:|---|---:|---|
| `cun-capu.onnx` | 7.25 MB | int8-static-qdq | 7,070,763 | `c98db12e22b62943…` |
| `cun-capu-lite.onnx` | 2.30 MB | int8-static-qdq | 2,191,867 | `24d911b615a097ad…` |
| `cun-capu-max.onnx` | 28.27 MB | fp32 | 7,070,763 | `065c76ba75a0cf7a…` |

Mọi file dùng chung `vocab.json` của bản này. Không ghép với `vocab.json` của bản khác.

## So với v1.0.0

Cột v1.0.0 và cột v1.1.0 được đo trên cùng một máy, cùng bộ chấm, CPU 1 luồng. v1.0.0 được đo lại cho lần so sánh này. Số nào kém đi vẫn ghi nguyên như đo được.

| Bộ test | base v1.0.0 | base v1.1.0 | lite v1.0.0 | lite v1.1.0 | max v1.0.0 | max v1.1.0 |
|---|---:|---:|---:|---:|---:|---:|
| 6 bài văn, theo đoạn (28): word acc / F1 dấu câu | 0.914 / 0.542 | 0.936 / 0.700 | 0.907 / 0.511 | 0.922 / 0.627 | 0.914 / 0.535 | 0.935 / 0.698 |
| Wikipedia, bài không dùng để train, theo đoạn (300): word acc / F1 dấu câu | 0.920 / 0.659 | 0.934 / 0.727 | 0.914 / 0.638 | 0.920 / 0.672 | 0.921 / 0.660 | 0.935 / 0.728 |
| web, tập test FineWeb-2, theo đoạn (300): word acc / F1 dấu câu | 0.910 / 0.548 | 0.932 / 0.677 | 0.907 / 0.537 | 0.923 / 0.634 | 0.911 / 0.556 | 0.932 / 0.675 |
| gõ không dấu: word acc / F1 dấu câu | 0.886 / 0.408 | 0.914 / 0.610 | 0.885 / 0.415 | 0.898 / 0.528 | 0.886 / 0.405 | 0.914 / 0.612 |
| văn bản web có `?` `!` `:`: F1 của `?` / `!` | 0.635 / 0.329 | 0.846 / 0.526 | 0.563 / 0.363 | 0.832 / 0.492 | 0.638 / 0.331 | 0.846 / 0.523 |
| dung lượng file (MB) | 6.11 | 7.25 | 2.25 | 2.30 | 23.86 | 28.27 |
| tham số | 5,958,955 | 7,070,763 | 2,154,235 | 2,191,867 | 5,958,955 | 7,070,763 |
| âm tiết mỗi giây | 29,332 | 35,533 | 57,656 | 80,819 | 13,781 | 11,939 |

Trong 315 số được so sánh, 52 số của v1.1.0 kém hơn v1.0.0. 15 số giảm nhiều nhất:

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

Danh sách đủ: `docs/COMPARISON.vi.md`.

Bảng đủ mọi bộ test: `docs/COMPARISON.vi.md`.

## So sánh với model khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | F1 dấu phẩy (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.936 / 0.700 | 0.934 / 0.727 | 0.932 / 0.677 | 0.625 | 2.9 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.922 / 0.627 | 0.920 / 0.672 | 0.923 / 0.634 | 0.572 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.935 / 0.698 | 0.935 / 0.728 | 0.932 / 0.675 | 0.623 | 8.5 |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 436.2 |

Mỗi ô: word acc / F1 dấu câu. Input là văn bản tham chiếu viết thường, bỏ dấu câu; cùng máy, cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần không quá 128 từ (giới hạn 512 subword).

Giấy phép: xem LICENSE, MODEL_LICENSE.md và NOTICE.md.
