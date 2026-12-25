# CunCAPU: dấu câu và chữ hoa tiếng Việt

`hà nội là thủ đô của việt nam bạn đến đó chưa` → `Hà Nội là thủ đô của Việt Nam. Bạn đến đó chưa?`

Các model nhỏ khôi phục dấu câu và chữ hoa cho văn bản tiếng Việt, chạy offline trên CPU.

Từ v1.3.0, một thư viện Rust làm toàn bộ công việc: chương trình và DLL cho Windows, thư viện cho Android, WebAssembly cho
trình duyệt, và gói Python. Không cần ONNX Runtime, NumPy hay mạng.

Phiên bản v1.3.0. Có gì mới: [ghi chú phát hành](RELEASE_NOTES.vi.md).

[Model trên Hugging Face](https://huggingface.co/cun-research/CunCAPU) · [English](README.md) · [Dùng trên mọi nền tảng](docs/INTEGRATION.md) · [Tải về](https://github.com/cun-research/CunCAPU/releases)

## Dùng nhanh

Windows, không cần Python (`cuncapu-<version>-windows-x64.zip` ở trang release):

```bat
chcp 65001
echo hà nội là thủ đô của việt nam | cuncapu.exe
cuncapu.exe in.txt > out.txt
```

Python 3.10 trở lên, Linux x86-64 và Windows x64 (wheel ở trang release, có sẵn model):

```python
from cuncapu import Restorer

r = Restorer()
r.restore("hà nội là thủ đô của việt nam")      # 'Hà Nội là thủ đô của Việt Nam.'
r.restore_batch(texts)                          # dùng hết CPU
```

Android, trình duyệt, Node.js, C, C++, C#, Java, Rust: [docs/INTEGRATION.md](docs/INTEGRATION.md).

Văn bản nhiều dòng nên đưa vào nguyên khối: model đọc dấu xuống dòng và tự quyết định câu có hết ở đó không.
Chỉ dấu câu và chữ hoa thay đổi. URL, email và code được giữ nguyên.

## Model

| Model | File | Kiểu số | Tham số | Dung lượng |
|---|---|---|---:|---:|
| base (nên dùng) | `cun-capu.onnx` | INT8 | 10,244,643 | 10.43 MB |
| lite | `cun-capu-lite.onnx` | INT8 | 3,248,899 | 3.36 MB |
| max | `cun-capu-max.onnx` | INT8 | 18,928,675 | 19.20 MB |

`max` là model INT8 lớn hơn, `lite` là model nhỏ hơn. Mọi file dùng chung một `vocab.json`.

File là ONNX thông thường nên runtime khác cũng chạy được: [docs/ONNX_CONTRACT.md](docs/ONNX_CONTRACT.md).

**Chuyển từ v1.2:** `restore()` và `restore_batch()` dùng như cũ. Tuỳ chọn `providers`, hàm `capu_syllables`,
`restore_from_labels` và các module `cuncapu.infer`, `cuncapu.features` đã bỏ. Văn bản nhiều dòng có thể cho kết quả khác, vì
model nay thấy dấu xuống dòng.

## Kết quả

| File | Dung lượng | Câu viết tay, khớp cả câu | Held-out, joint acc | Wikipedia 1, joint acc | Wikipedia 2, joint acc |
|---|---:|---:|---:|---:|---:|
| `cun-capu.onnx` (INT8) | 10.43 MB | 0.88 | 0.9816 | 0.9329 | 0.9202 |
| `cun-capu-lite.onnx` (INT8) | 3.36 MB | 0.84 | 0.9772 | 0.9234 | 0.9078 |
| `cun-capu-max.onnx` (INT8) | 19.20 MB | 0.88 | 0.9815 | 0.9333 | 0.9216 |

Câu viết tay: 25 câu. Held-out: văn bản chưa thấy do viBERT-CAPU gán nhãn. Wikipedia: văn bản thật không dùng để train. Joint acc tính một âm tiết là đúng khi cả dấu và chữ hoa đều đúng.

viBERT-CAPU (dựa trên BERT) lớn hơn base 11 đến 44 lần và chậm hơn 72 đến 208 lần trên CPU. F1 dấu phẩy trên đoạn web: base 0.651, max 0.652, viBERT-CAPU 0.631. lite nhỏ hơn base 3.1 lần và nhanh hơn 3.2 lần.

### v1.3.0 so với v1.2.0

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

Trong 624 số được so sánh, 257 số của v1.3.0 kém hơn v1.2.0. 5 số giảm nhiều nhất:

- lite, dung lượng file (MB): 2.30, nay 3.36
- base, dung lượng file (MB): 7.25, nay 10.43
- base, headings: tiêu đề (không có dấu cuối), F1 dấu câu: 0.369, nay 0.268
- max, headings: tiêu đề (không có dấu cuối), F1 dấu câu: 0.351, nay 0.265
- base, câu khó, bộ 4 (32), F1 dấu phẩy: 0.846, nay 0.643

Danh sách đủ: `docs/COMPARISON.vi.md`.

Mọi bộ test và model: `docs/COMPARISON.vi.md`.

## So sánh với model khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | F1 dấu phẩy (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 10.43 MB | 0.935 / 0.691 | 0.936 / 0.744 | 0.935 / 0.705 | 0.651 | 2.1 |
| **CunCAPU lite (INT8)** | 3.36 MB | 0.926 / 0.644 | 0.922 / 0.693 | 0.923 / 0.647 | 0.596 | 0.7 |
| **CunCAPU max (INT8)** | 19.20 MB | 0.938 / 0.698 | 0.937 / 0.741 | 0.937 / 0.713 | 0.652 | 5.8 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Mỗi ô: word acc / F1 dấu câu. Input là văn bản tham chiếu viết thường, bỏ dấu câu; cùng máy, cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần không quá 128 từ (giới hạn 512 subword).

## Tốc độ và bộ nhớ

| Model | Khởi động nguội | Câu ngắn (trung vị) | Đoạn văn | RAM đỉnh |
|---|---:|---:|---:|---:|
| base | 0.01 s | 0.23 ms | 47,511 âm tiết/s | 53 MB |
| lite | 0.01 s | 0.07 ms | 149,750 âm tiết/s | 38 MB |
| max | 0.03 s | 0.63 ms | 17,451 âm tiết/s | 69 MB |

Toàn bộ lệnh `restore()`, CPU, 1 luồng.

## Cách làm

Mạng tích chập (TCN dilated) gồm embedding âm tiết, một CNN ký tự nhỏ và hai đầu ra: dấu đứng sau mỗi âm tiết và kiểu chữ hoa. base: hidden 288, emb 160, 12 khối, dilation 1–32; lite: hidden 128, emb 80, 10 khối, dilation 1–32; max: hidden 512, emb 160, 12 khối, dilation 1–32. Mọi file dùng chung một bộ từ vựng.

Các model được train bằng cách chưng cất (distillation) từ ba encoder đã fine-tune cho tác vụ này; model học từ trung bình đầu ra của chúng. Điểm bắt đầu là [dragonSwing/vibert-capu](https://huggingface.co/dragonSwing/vibert-capu) và [dragonSwing/xlm-roberta-capu](https://huggingface.co/dragonSwing/xlm-roberta-capu) (đều CC-BY-SA-4.0) và [jhu-clsp/mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) (MIT). Chỉ encoder thứ ba được dạy với dấu xuống dòng: trên thơ, đối thoại, danh sách, tiêu đề và văn bản bị ngắt dòng. Bản phát hành không chứa các encoder đó.

Văn bản train: Wikipedia tiếng Việt (CC BY-SA), văn bản web tiếng Việt FineWeb-2 (ODC-By) và một phần nhỏ văn bản chat và câu hỏi tổng hợp, sinh bằng các mô hình ngôn ngữ giấy phép Apache-2.0. Bản phát hành không chứa các văn bản này.

Hàng train nào có tám từ liền nhau trùng với bộ test đều bị loại.

## Hạn chế đã biết

- Dấu phẩy là dấu khó nhất trên văn bản dài: F1 của base từ 0.65 đến 0.70. Người viết cũng đặt dấu phẩy khác nhau.
- `:` `?` `!` khó hơn dấu chấm. F1 của base trên văn bản web có các dấu này: `:` 0.64, `?` 0.85, `!` 0.46.
- Không có nhãn riêng cho `;` và `…`: model đặt `,` ở chỗ của `;`, còn `;` và `…` có sẵn thì giữ nguyên.
- Văn bản gõ không dấu mất nhiều tín hiệu: F1 dấu câu 0.65, trong khi có dấu là 0.72.
- Model đọc cả dấu xuống dòng và tự quyết định câu có hết ở đó không. Thơ và lời bài hát vẫn khó nhất: F1 dấu câu 0.52 và 0.53. Khi biết chắc dòng bị ngắt giữa câu, hãy truyền `join_lines=True`.
- Một dòng đơn, ngắn, không có dấu cuối có thể là tiêu đề, nên khoảng 5% câu ngắn trọn vẹn không được thêm dấu chấm. Nếu input luôn là câu trọn vẹn, hãy truyền `ensure_final_period=True`.
- Điểm tin cậy chưa được hiệu chỉnh. Phần CDATA và HTML không được bảo vệ.

## Thư mục

```
models/     model, vocab.json, manifest.json
rust/       thư viện, chương trình, header C; rust/core chạy mạng nơ-ron
src/        gói Python, một lớp mỏng trên rust/
examples/   Python, web và Node.js, C#, Java
docs/       tích hợp, hợp đồng ONNX, benchmark, so sánh, model card
tests/      văn bản kèm kết quả đúng, test của gói Python
```

## Giấy phép

Tác giả: **Nguyễn Trung Nhẫn** ([nhannt201](https://github.com/nhannt201), Cún Research).

Bạn được dùng miễn phí, kể cả cho mục đích thương mại. Nếu người khác thấy hoặc dùng được thứ bạn làm ra với CunCAPU (sản phẩm, dịch vụ, repo, model, dataset, bài báo), bạn phải khai báo: ghi tên CunCAPU, tên tác giả, link nguồn và cho biết bạn có sửa đổi hay không. Một dòng như sau là đủ:

> This product uses CunCAPU by Nguyễn Trung Nhẫn (Cún Research),
> https://github.com/cun-research/CunCAPU

- Code: Apache License 2.0 with Attribution Condition, xem `LICENSE`. Khai báo là điều kiện của giấy phép này.
- Trọng số: CC BY-SA 4.0, theo giấy phép của các teacher, xem `MODEL_LICENSE.md`. Khi chia sẻ trọng số hoặc model làm ra từ chúng, bạn phải ghi công tác giả, nói rõ đã sửa gì và giữ nguyên giấy phép.
- Các bản đến 1.1.0 giữ giấy phép đi kèm khi đó. Phần của người khác: `NOTICE.md`.

## Trích dẫn

Hãy trích dẫn CunCAPU và hai model mà các teacher bắt đầu từ đó. `CITATION.cff` có cùng thông tin này cho GitHub và phần mềm quản lý tài liệu tham khảo.

```bibtex
@misc{cuncapu2026,
  title        = {CunCAPU: lightweight Vietnamese capitalization and punctuation restoration (ONNX)},
  author       = {Nguyễn, Trung Nhẫn and {Cún Research}},
  year         = {2026},
  howpublished = {GitHub: https://github.com/cun-research/CunCAPU; Hugging Face: https://huggingface.co/cun-research/CunCAPU}
}

@misc{vibertcapu,
  title        = {viBERT-CAPU: Vietnamese capitalization and punctuation model},
  author       = {dragonSwing},
  year         = {2026},
  howpublished = {Hugging Face: https://huggingface.co/dragonSwing/vibert-capu},
  note         = {CC-BY-SA-4.0 teacher}
}

@misc{xlmrcapu,
  title        = {XLM-RoBERTa-CAPU: Vietnamese capitalization and punctuation model},
  author       = {dragonSwing},
  howpublished = {Hugging Face: https://huggingface.co/dragonSwing/xlm-roberta-capu},
  note         = {CC-BY-SA-4.0 teacher}
}
```

Dataset benchmark (không redistribute ở đây; hãy ghi công khi bạn dùng):
UD Vietnamese-VTB và UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022), Wikipedia tiếng Việt (CC BY-SA 4.0) và FineWeb-2 (ODC-By, <https://huggingface.co/datasets/HuggingFaceFW/fineweb-2>).

GitHub: https://github.com/cun-research/CunCAPU · Hugging Face: https://huggingface.co/cun-research/CunCAPU
