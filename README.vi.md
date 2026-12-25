# CunCAPU — NLP tiếng Việt cho Cún Research

Phục hồi chữ hoa và dấu câu cho tiếng Việt, đóng gói dưới dạng ONNX nhỏ gọn.

Phiên bản v1.2.0. Có gì mới và so với bản trước thế nào: [ghi chú phát hành](RELEASE_NOTES.vi.md).

[Model trên Hugging Face](https://huggingface.co/cun-research/CunCAPU) · [English](README.md)

## Cún Research

Cún Research xây dựng các mô hình NLP tiếng Việt nhỏ, chạy offline: distill tri thức
từ teacher mạnh sang student gọn, dùng ONNX làm định dạng triển khai và giữ pipeline
train có thể tái lập.

## Tổng quan dự án

Mạng tích chập (TCN dilated) gồm embedding âm tiết, một CNN ký tự nhỏ và hai đầu ra: dấu đứng sau mỗi âm tiết và kiểu chữ hoa. base: hidden 288, emb 160, 12 khối, dilation 1–32; lite: hidden 128, emb 80, 10 khối, dilation 1–32; max: hidden 288, emb 160, 12 khối, dilation 1–32. Mọi file dùng chung một bộ từ vựng.

## Tính năng chính

- Model ONNX nhỏ, có nhiều cỡ, không cần server.
- Tiền xử lý tiếng Việt và bảo vệ span đặc biệt.
- Inference CPU qua ONNX Runtime; có SDK Python/Node tuỳ chọn.
- Dùng chung hợp đồng ONNX với pipeline của Cún.

## Cài đặt

```bash
pip install .
```

Với runtime không phải Python, copy thư mục `models/` và làm theo
`docs/ONNX_CONTRACT.md`.

## Bắt đầu nhanh

```python
from cuncapu import Restorer
m = Restorer(model_dir="models")
print(m.restore("hà nội là thủ đô của việt nam"))
```

## Tải model

| Model | File | Kiểu số | Tham số | Dung lượng |
|---|---|---|---:|---:|
| base (nên dùng) | `cun-capu.onnx` | INT8 | 7,070,763 | 7.25 MB |
| lite | `cun-capu-lite.onnx` | INT8 | 2,191,867 | 2.30 MB |
| max | `cun-capu-max.onnx` | FP32 | 7,070,763 | 28.27 MB |

`max` là trọng số độ chính xác đầy đủ (FP32) của base. Mọi file dùng chung một `vocab.json`.

- Hugging Face: https://huggingface.co/cun-research/CunCAPU

## Benchmark

| File | Dung lượng | Câu viết tay, khớp cả câu | Held-out, joint acc | Wikipedia 1, joint acc | Wikipedia 2, joint acc |
|---|---:|---:|---:|---:|---:|
| `cun-capu.onnx` (INT8) | 7.25 MB | 0.92 | 0.9819 | 0.9335 | 0.9189 |
| `cun-capu-lite.onnx` (INT8) | 2.30 MB | 0.84 | 0.9776 | 0.9232 | 0.9087 |
| `cun-capu-max.onnx` (FP32) | 28.27 MB | 0.92 | 0.9819 | 0.9331 | 0.9194 |

Câu viết tay: 25 câu. Held-out: văn bản chưa thấy do viBERT-CAPU gán nhãn. Wikipedia: văn bản thật không dùng để train. Joint acc tính một âm tiết là đúng khi cả dấu và chữ hoa đều đúng.

viBERT-CAPU (dựa trên BERT) lớn hơn base 16 đến 63 lần và chậm hơn 54 đến 156 lần trên CPU. F1 dấu phẩy trên đoạn web: base 0.643, max 0.641, viBERT-CAPU 0.631. lite nhỏ hơn base 3.2 lần và nhanh hơn 2.2 lần.

### v1.2.0 so với v1.1.0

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

Trong 504 số được so sánh, 97 số của v1.2.0 kém hơn v1.1.0. 5 số giảm nhiều nhất:

- max, khởi động nguội (s): 0.08, nay 0.11
- lite, verse: thơ, F1 dấu câu: 0.357, nay 0.236
- max, verse: thơ, F1 dấu câu: 0.381, nay 0.261
- base, verse: thơ, F1 dấu câu: 0.379, nay 0.261
- lite, câu khó, bộ 1 (31), F1 dấu phẩy: 0.690, nay 0.581

Danh sách đủ: `docs/COMPARISON.vi.md`.

Mọi bộ test và model: `docs/COMPARISON.vi.md`.

## So sánh với model khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | F1 dấu phẩy (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.941 / 0.711 | 0.936 / 0.737 | 0.937 / 0.707 | 0.643 | 2.8 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.925 / 0.628 | 0.923 / 0.685 | 0.925 / 0.645 | 0.586 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.939 / 0.704 | 0.937 / 0.740 | 0.937 / 0.704 | 0.641 | 8.0 |
| viBERT-CAPU INT8 | 115.71 MB | 0.927 / 0.663 | 0.880 / 0.611 | 0.917 / 0.592 | 0.617 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.930 / 0.673 | 0.902 / 0.625 | 0.922 / 0.612 | 0.631 | 436.2 |

Mỗi ô: word acc / F1 dấu câu. Input là văn bản tham chiếu viết thường, bỏ dấu câu; cùng máy, cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần không quá 128 từ (giới hạn 512 subword).

Điều kiện đo như nhau: cùng phần cứng, preprocessing và tập frozen độc lập.

## Hiệu năng và kích thước

| Model | Khởi động nguội | Câu ngắn (trung vị) | Đoạn văn | RAM đỉnh |
|---|---:|---:|---:|---:|
| base | 0.08 s | 0.44 ms | 36,019 âm tiết/s | 89 MB |
| lite | 0.05 s | 0.24 ms | 78,283 âm tiết/s | 75 MB |
| max | 0.11 s | 1.36 ms | 12,540 âm tiết/s | 133 MB |

Toàn bộ lệnh `restore()`, CPU, 1 luồng.

## Training và tái lập

Các model được train bằng cách chưng cất (distillation) từ hai encoder đã fine-tune cho tác vụ này; model học từ trung bình của cả hai. Điểm bắt đầu là hai checkpoint CC-BY-SA-4.0 [dragonSwing/vibert-capu](https://huggingface.co/dragonSwing/vibert-capu) và [dragonSwing/xlm-roberta-capu](https://huggingface.co/dragonSwing/xlm-roberta-capu). Bản phát hành không chứa các encoder đó.

Văn bản train: Wikipedia tiếng Việt (CC BY-SA), văn bản web tiếng Việt FineWeb-2 (ODC-By) và một phần nhỏ văn bản chat và câu hỏi tổng hợp, sinh bằng các mô hình ngôn ngữ giấy phép Apache-2.0. Bản phát hành không chứa các văn bản này.

Các bộ test được giữ cố định.
Hàng train nào có tám từ liền nhau trùng với bộ test đều bị loại. **Đính chính:** tài liệu của v1.1.0 cũng ghi như vậy nhưng không đúng với mọi bộ: một phần hàng của các bộ test cũ có tám từ liền nhau trùng với văn bản train của v1.1.0 (78% của `long`, 46% của `silver`, 11 trong 35 đoạn bài văn, 19% của `wiki2`, nhiều nhất 8% ở mỗi bộ khác). Các hàng đó nay bị bỏ khỏi bộ test cho mọi phiên bản, nên số của v1.1.0 ở đây lệch một chút so với số đã công bố cùng v1.1.0.

## Cấu trúc dự án

```
models/            artifact ONNX + vocab + manifest
src/               SDK Python tuỳ chọn
tests/             test contract và smoke test
docs/              hợp đồng ONNX, ghi chú model card
```

## Giới hạn hiện tại

- Dấu phẩy là dấu khó nhất trên văn bản dài: F1 của base từ 0.64 đến 0.70. Người viết cũng đặt dấu phẩy khác nhau.
- `:` `?` `!` khó hơn dấu chấm. F1 của base trên văn bản web có các dấu này: `:` 0.63, `?` 0.85, `!` 0.50.
- Không có nhãn riêng cho `;` và `…`: model đặt `,` ở chỗ của `;`, còn `;` và `…` có sẵn thì giữ nguyên.
- Văn bản gõ không dấu mất nhiều tín hiệu: F1 dấu câu 0.65, trong khi có dấu là 0.72.
- Mặc định, code tự nhận ra dòng bị ngắt giữa câu (phụ đề, ASR, văn bản bị wrap) và nối ngữ cảnh. Khi biết chắc, hãy truyền `join_lines=True` hoặc `False`: tự nhận có thể sai với danh sách và thơ không có dấu câu.
- Một dòng đơn, ngắn, không có dấu cuối có thể là tiêu đề, nên khoảng 5% câu ngắn trọn vẹn không được thêm dấu chấm. Nếu input luôn là câu trọn vẹn, hãy truyền `ensure_final_period=True`.
- Điểm tin cậy chưa được hiệu chỉnh. Phần CDATA và HTML không được bảo vệ.

## Hướng phát triển

- Hiệu chỉnh confidence theo từng lớp tốt hơn.
- Thêm dữ liệu distillation cấp đoạn văn và benchmark văn bản dài.
- Nén thêm nhưng không hy sinh chất lượng đã đo được.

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

## Liên kết

- GitHub: https://github.com/cun-research/CunCAPU
- Hugging Face: https://huggingface.co/cun-research/CunCAPU
