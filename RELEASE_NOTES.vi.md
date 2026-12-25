# CunCAPU v1.3.0

CunCAPU thêm dấu câu và chữ hoa cho văn bản tiếng Việt. v1.3.0 có model mới, nay đọc được dấu xuống dòng, và một chương trình mới để chạy model: một thư viện Rust cho Windows, Android, trình duyệt và Python.

## Có gì mới

- **Model đọc dấu xuống dòng.** Với từng dòng thơ, lời bài hát, đối thoại, danh sách hay văn bản bị ngắt dòng, model tự quyết định câu có hết ở đó không. v1.2.0 đoán việc này bằng luật bên ngoài model. Dữ liệu train có thêm văn bản với dấu xuống dòng thật. **Vì vậy văn bản nhiều dòng có thể cho kết quả khác v1.2.0.** `join_lines=True` và `join_lines=False` vẫn ép theo một cách.
- **Toàn bộ phần chạy model nay là một thư viện Rust.** File tải mới: `cuncapu-1.3.0-windows-x64.zip` (`cuncapu.exe`, `cuncapu.dll`), `cuncapu-1.3.0-android-arm64.zip` (`libcuncapu.so` và chương trình cho Termux hoặc adb), `cuncapu.wasm` cho trình duyệt và Node.js, wheel Python cho Linux x86-64 và Windows x64. Không còn cần ONNX Runtime và NumPy. Cách dùng từng loại: `docs/INTEGRATION.md`.
- `max` trước đây là bản FP32 của base, nay là một mạng lớn hơn với trọng số INT8.
- Mạng có thêm một bảng cho các cặp âm tiết đứng cạnh nhau, nên file lớn hơn.
- Model học từ ba encoder thay vì hai. Encoder thứ ba bắt đầu từ [mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) (MIT) và là encoder duy nhất được dạy với dấu xuống dòng.
- Các bản viết tay cho Node.js, C#, Java và Rust đã bỏ. Ví dụ cho các ngôn ngữ này nay gọi thư viện, nên luôn cho cùng kết quả.

## Đã bỏ khỏi gói Python

Tuỳ chọn `providers`, hàm `capu_syllables` và `restore_from_labels`, các module `cuncapu.infer` và `cuncapu.features`. `Restorer`, `restore`, `restore_batch`, `tag` và lệnh `cuncapu` vẫn còn. Chuỗi Python có nửa cặp surrogate giờ gây lỗi `UnicodeEncodeError`; các bản trước vẫn nhận.

## Cần biết

- Bản này nhắm vào các loại văn bản yếu nhất: thơ, lời bài hát và đối thoại. Vài số trên văn xuôi thường thấp hơn v1.2.0 một chút; văn bản bị ngắt dòng ở chỗ tuỳ ý giảm nhiều nhất khi gọi mặc định, hãy dùng `join_lines=True` khi biết chắc dấu xuống dòng không có nghĩa. Toàn bộ số: `docs/COMPARISON.vi.md`.
- `max` nhỉnh hơn `base` một chút trên văn bản web, tiêu đề và hội thoại, các loại khác thì ngang hoặc thấp hơn một chút, còn tốc độ chỉ bằng một phần ba. Đa số trường hợp nên dùng `base`.
- Tốc độ được đo trên bộ xử lý có AVX-VNNI (Intel Core i5-14400F). Trên bộ xử lý không có AVX-VNNI, các model INT8 chậm hơn bảng khoảng 2 đến 3 lần, và ở đó `base` có thể chậm hơn v1.2.0.

## File

| File | Dung lượng | Lượng tử | Tham số | SHA-256 |
|---|---:|---|---:|---|
| `cun-capu.onnx` | 10.43 MB | int8-static-qdq | 10,244,643 | `cae5909f7febba8f…` |
| `cun-capu-lite.onnx` | 3.36 MB | int8-static-qdq | 3,248,899 | `c4c9b51a1527c52d…` |
| `cun-capu-max.onnx` | 19.20 MB | int8-static-qdq | 18,928,675 | `79c6ef6c63856159…` |

Mọi file dùng chung `vocab.json` của bản này. Không ghép với `vocab.json` của bản khác.

## So với v1.2.0

Cột v1.2.0 và cột v1.3.0 được đo trên cùng một máy, cùng bộ chấm, CPU 1 luồng. v1.2.0 được đo lại cho lần so sánh này. Số nào kém đi vẫn ghi nguyên như đo được.

| Bộ test | base v1.2.0 | base v1.3.0 | lite v1.2.0 | lite v1.3.0 | max v1.2.0 | max v1.3.0 |
|---|---:|---:|---:|---:|---:|---:|
| 6 bài văn, theo đoạn (28): word acc / F1 dấu câu | 0.941 / 0.711 | 0.935 / 0.691 | 0.925 / 0.628 | 0.926 / 0.644 | 0.939 / 0.704 | 0.938 / 0.698 |
| Wikipedia, bài không dùng để train, theo đoạn (300): word acc / F1 dấu câu | 0.936 / 0.737 | 0.936 / 0.744 | 0.923 / 0.685 | 0.922 / 0.693 | 0.937 / 0.740 | 0.937 / 0.741 |
| web, tập test FineWeb-2, theo đoạn (300): word acc / F1 dấu câu | 0.937 / 0.707 | 0.935 / 0.705 | 0.925 / 0.645 | 0.923 / 0.647 | 0.937 / 0.704 | 0.937 / 0.713 |
| gõ không dấu: word acc / F1 dấu câu | 0.923 / 0.655 | 0.921 / 0.654 | 0.905 / 0.569 | 0.904 / 0.570 | 0.923 / 0.653 | 0.922 / 0.659 |
| ngắt dòng tuỳ ý, gọi mặc định: word acc / F1 dấu câu | 0.933 / 0.703 | 0.921 / 0.666 | 0.916 / 0.628 | 0.899 / 0.584 | 0.933 / 0.700 | 0.920 / 0.661 |
| 26 bộ ngoài miền, trung bình: word acc / F1 dấu câu | 0.913 / 0.629 | 0.914 / 0.645 | 0.902 / 0.577 | 0.902 / 0.600 | 0.913 / 0.628 | 0.915 / 0.646 |
| câu khó: trung bình 18 loại: word acc / F1 dấu câu | 0.908 / 0.589 | 0.919 / 0.647 | 0.900 / 0.550 | 0.909 / 0.598 | 0.908 / 0.588 | 0.920 / 0.640 |
| câu khó: thơ: word acc / F1 dấu câu | 0.801 / 0.200 | 0.885 / 0.520 | 0.792 / 0.214 | 0.874 / 0.475 | 0.802 / 0.202 | 0.884 / 0.511 |
| câu khó: lời kiểu bài hát: word acc / F1 dấu câu | 0.773 / 0.194 | 0.857 / 0.530 | 0.766 / 0.187 | 0.832 / 0.448 | 0.772 / 0.188 | 0.849 / 0.474 |
| câu khó: đối thoại, mỗi lượt một dòng: word acc / F1 dấu câu | 0.889 / 0.609 | 0.923 / 0.738 | 0.885 / 0.596 | 0.911 / 0.719 | 0.889 / 0.611 | 0.929 / 0.757 |
| câu khó: câu hỏi kèm câu trả lời ngắn: word acc / F1 dấu câu | 0.857 / 0.427 | 0.846 / 0.473 | 0.853 / 0.420 | 0.843 / 0.482 | 0.857 / 0.417 | 0.860 / 0.487 |
| câu khó: danh sách, giữ dấu đầu dòng: word acc / F1 dấu câu | 0.978 / 0.480 | 0.977 / 0.524 | 0.975 / 0.362 | 0.970 / 0.418 | 0.978 / 0.475 | 0.975 / 0.440 |
| câu khó: tiêu đề kèm đoạn văn: word acc / F1 dấu câu | 0.950 / 0.746 | 0.951 / 0.753 | 0.938 / 0.680 | 0.938 / 0.690 | 0.950 / 0.743 | 0.953 / 0.760 |
| câu khó: câu ngắn thường ngày: word acc / F1 dấu câu | 0.904 / 0.594 | 0.927 / 0.713 | 0.904 / 0.616 | 0.911 / 0.665 | 0.905 / 0.596 | 0.927 / 0.697 |
| tiêu đề: joint acc / tỉ lệ đúng hoàn toàn | 0.911 / 0.706 | 0.890 / 0.608 | 0.888 / 0.626 | 0.866 / 0.517 | 0.910 / 0.709 | 0.894 / 0.631 |
| văn bản web có `?` `!` `:`: F1 của `?` / `!` | 0.854 / 0.505 | 0.851 / 0.464 | 0.822 / 0.465 | 0.814 / 0.400 | 0.852 / 0.507 | 0.851 / 0.459 |
| dung lượng file (MB) | 7.25 | 10.43 | 2.30 | 3.36 | 28.27 | 19.20 |
| tham số | 7,070,763 | 10,244,643 | 2,191,867 | 3,248,899 | 7,070,763 | 18,928,675 |
| âm tiết mỗi giây | 33,912 | 47,511 | 79,662 | 149,750 | 11,905 | 17,451 |

Trong 624 số được so sánh, 257 số của v1.3.0 kém hơn v1.2.0. 15 số giảm nhiều nhất:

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

Danh sách đủ: `docs/COMPARISON.vi.md`.

Bảng đủ mọi bộ test: `docs/COMPARISON.vi.md`.

## So sánh với model khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | F1 dấu phẩy (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 10.43 MB | 0.935 / 0.691 | 0.936 / 0.744 | 0.935 / 0.705 | 0.651 | 2.1 |
| **CunCAPU lite (INT8)** | 3.36 MB | 0.926 / 0.644 | 0.922 / 0.693 | 0.923 / 0.647 | 0.596 | 0.7 |
| **CunCAPU max (INT8)** | 19.20 MB | 0.938 / 0.698 | 0.937 / 0.741 | 0.937 / 0.713 | 0.652 | 5.8 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Mỗi ô: word acc / F1 dấu câu. Input là văn bản tham chiếu viết thường, bỏ dấu câu; cùng máy, cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần không quá 128 từ (giới hạn 512 subword).

Tác giả: Nguyễn Trung Nhẫn (nhannt201), Cún Research. Được dùng thương mại; dùng công khai phải khai báo và ghi nguồn. Xem LICENSE, MODEL_LICENSE.md và NOTICE.md.
