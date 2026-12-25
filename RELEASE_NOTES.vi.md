# CunCAPU v1.2.0

CunCAPU khôi phục dấu câu và chữ hoa cho văn bản tiếng Việt, chạy offline trên CPU. Bản này nhắm vào các điểm yếu của v1.1.0: tiêu đề, dòng bị ngắt giữa câu, mã có dấu chấm, dấu hai chấm và văn bản ngoài miền của dữ liệu train. Input và output của model ONNX giữ như v1.1.0.

## Có gì mới

- Mọi model được train lại trên 5,9 triệu hàng (279 triệu âm tiết). Model học từ trung bình của hai encoder đã fine-tune thay vì một (điểm bắt đầu: dragonSwing/vibert-capu và dragonSwing/xlm-roberta-capu, đều là CC BY-SA 4.0).
- Phần lớn tiêu đề, mục danh sách và nhiều câu bỏ dở nay được để trống ở cuối. v1.1.0 thêm dấu chấm vào gần như tất cả.
- Cái giá phải trả: khoảng 5% câu ngắn trọn vẹn nay không được thêm dấu chấm (v1.1.0 gần như luôn thêm), và thơ có ít dấu ở cuối dòng hơn. Nếu input luôn là câu trọn vẹn, hãy truyền `ensure_final_period=True` (CLI: `--ensure-final-period`).
- Thêm văn bản train cho `:` trước liệt kê và lời nói, cho `?` và `!`, cho chat, và cho tên viết tắt một chữ như trong bản án (`Nguyễn Văn T`).
- Câu ngắn: khi train, mạng thấy số liệu thống kê khác với lúc dùng thật ở input ngắn. Lỗi này đã được sửa ở cả bước train và file phát hành.
- `restore()` tự nhận ra dòng bị ngắt giữa câu và đọc chung ngữ cảnh. `join_lines=True` và `join_lines=False` vẫn ép theo một cách (CLI: `--join-lines`, `--no-join-lines`). **Thay đổi này làm khác output mặc định của văn bản nhiều dòng, và văn bản đó chạy lâu hơn (khoảng một phần ba với tài liệu, 50% đến 90% khi có nhiều dòng ngắn).**
- Toàn bộ `restore()` nay có cho Node, Java, C# và Rust trong `examples/`, không chỉ phần gọi model. Tất cả cho kết quả giống Python trên 16.086 ca kiểm.

## Giấy phép và tác giả

- Tác giả: Nguyễn Trung Nhẫn ([nhannt201](https://github.com/nhannt201)), Cún Research.
- Giấy phép code đổi từ Apache-2.0 sang **Apache-2.0 with Attribution Condition**: được dùng thương mại, dùng công khai thì phải khai báo tên, tác giả và link. Trọng số vẫn là CC BY-SA 4.0. Bản v1.1.0 trở về trước giữ giấy phép cũ.

## Đính chính cho v1.1.0

- Tài liệu v1.1.0 ghi rằng không hàng train nào có tám từ liền nhau trùng với bộ test. Điều này sai với các bộ cũ, xem `docs/COMPARISON.vi.md` và `docs/BENCHMARK.md`. Các hàng test bị trùng nay bị bỏ cho mọi phiên bản. Bảng so sánh bên dưới dùng bộ đã làm sạch.
- Macro-F1 của một bộ không còn tính dấu xuất hiện dưới 20 lần trong bộ đó, và nhãn cuối của hàng bị cắt ở 48 âm tiết không được tính.

## File

| File | Dung lượng | Lượng tử | Tham số | SHA-256 |
|---|---:|---|---:|---|
| `cun-capu.onnx` | 7.25 MB | int8-static-qdq | 7,070,763 | `a300cbdc6aaac3bd…` |
| `cun-capu-lite.onnx` | 2.30 MB | int8-static-qdq | 2,191,867 | `20754a9d3bced0d3…` |
| `cun-capu-max.onnx` | 28.27 MB | fp32 | 7,070,763 | `4b6592f40007adf1…` |

Mọi file dùng chung `vocab.json` của bản này. Không ghép với `vocab.json` của bản khác.

## So với v1.1.0

Cột v1.1.0 và cột v1.2.0 được đo trên cùng một máy, cùng bộ chấm, CPU 1 luồng. v1.1.0 được đo lại cho lần so sánh này. Số nào kém đi vẫn ghi nguyên như đo được.

| Bộ test | base v1.1.0 | base v1.2.0 | lite v1.1.0 | lite v1.2.0 | max v1.1.0 | max v1.2.0 |
|---|---:|---:|---:|---:|---:|---:|
| 6 bài văn, theo đoạn (28): word acc / F1 dấu câu | 0.938 / 0.697 | 0.941 / 0.711 | 0.928 / 0.651 | 0.925 / 0.628 | 0.938 / 0.697 | 0.939 / 0.704 |
| Wikipedia, bài không dùng để train, theo đoạn (300): word acc / F1 dấu câu | 0.935 / 0.726 | 0.936 / 0.737 | 0.921 / 0.672 | 0.923 / 0.685 | 0.935 / 0.727 | 0.937 / 0.740 |
| web, tập test FineWeb-2, theo đoạn (300): word acc / F1 dấu câu | 0.931 / 0.673 | 0.937 / 0.707 | 0.920 / 0.625 | 0.925 / 0.645 | 0.930 / 0.672 | 0.937 / 0.704 |
| gõ không dấu: word acc / F1 dấu câu | 0.914 / 0.609 | 0.923 / 0.655 | 0.899 / 0.530 | 0.905 / 0.569 | 0.914 / 0.612 | 0.923 / 0.653 |
| ngắt dòng tuỳ ý, gọi mặc định: word acc / F1 dấu câu | 0.788 / 0.334 | 0.933 / 0.703 | 0.779 / 0.302 | 0.916 / 0.628 | 0.788 / 0.333 | 0.933 / 0.700 |
| 26 bộ ngoài miền, trung bình: word acc / F1 dấu câu | 0.897 / 0.589 | 0.913 / 0.629 | 0.889 / 0.550 | 0.902 / 0.577 | 0.897 / 0.589 | 0.913 / 0.628 |
| tiêu đề: joint acc / tỉ lệ đúng hoàn toàn | 0.766 / 0.018 | 0.911 / 0.706 | 0.759 / 0.000 | 0.888 / 0.626 | 0.766 / 0.020 | 0.910 / 0.709 |
| văn bản web có `?` `!` `:`: F1 của `?` / `!` | 0.846 / 0.526 | 0.854 / 0.505 | 0.832 / 0.492 | 0.822 / 0.465 | 0.846 / 0.523 | 0.852 / 0.507 |
| dung lượng file (MB) | 7.25 | 7.25 | 2.30 | 2.30 | 28.27 | 28.27 |
| tham số | 7,070,763 | 7,070,763 | 2,191,867 | 2,191,867 | 7,070,763 | 7,070,763 |
| âm tiết mỗi giây | 36,108 | 36,019 | 80,863 | 78,283 | 12,492 | 12,540 |

Trong 504 số được so sánh, 97 số của v1.2.0 kém hơn v1.1.0. 15 số giảm nhiều nhất:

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

Danh sách đủ: `docs/COMPARISON.vi.md`.

Bảng đủ mọi bộ test: `docs/COMPARISON.vi.md`.

## So sánh với model khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | F1 dấu phẩy (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.941 / 0.711 | 0.936 / 0.737 | 0.937 / 0.707 | 0.643 | 2.8 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.925 / 0.628 | 0.923 / 0.685 | 0.925 / 0.645 | 0.586 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.939 / 0.704 | 0.937 / 0.740 | 0.937 / 0.704 | 0.641 | 8.0 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Mỗi ô: word acc / F1 dấu câu. Input là văn bản tham chiếu viết thường, bỏ dấu câu; cùng máy, cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần không quá 128 từ (giới hạn 512 subword).

Tác giả: Nguyễn Trung Nhẫn (nhannt201), Cún Research. Được dùng thương mại; dùng công khai phải khai báo và ghi nguồn. Xem LICENSE, MODEL_LICENSE.md và NOTICE.md.
