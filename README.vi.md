# CunCAPU — NLP tiếng Việt cho Cún Research

Phục hồi chữ hoa và dấu câu cho tiếng Việt, đóng gói dưới dạng ONNX nhỏ gọn.

Phiên bản v1.1.0. Có gì mới và so với bản trước thế nào: [ghi chú phát hành](RELEASE_NOTES.vi.md).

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
| `cun-capu.onnx` (INT8) | 7.25 MB | 0.96 | 0.9816 | 0.9305 | 0.9139 |
| `cun-capu-lite.onnx` (INT8) | 2.30 MB | 0.92 | 0.9781 | 0.9213 | 0.9054 |
| `cun-capu-max.onnx` (FP32) | 28.27 MB | 0.96 | 0.9819 | 0.9301 | 0.9144 |

Câu viết tay: 25 câu. Held-out: văn bản chưa thấy do viBERT-CAPU gán nhãn. Wikipedia: văn bản thật không dùng để train. Joint acc tính một âm tiết là đúng khi cả dấu và chữ hoa đều đúng.

viBERT-CAPU (dựa trên BERT) lớn hơn base 16 đến 63 lần và chậm hơn 52 đến 150 lần trên CPU. F1 dấu phẩy trên đoạn web: base 0.625, max 0.623, viBERT-CAPU 0.636. lite nhỏ hơn base 3.2 lần và nhanh hơn 2.3 lần.

### v1.1.0 so với v1.0.0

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

Trong 315 số được so sánh, 52 số của v1.1.0 kém hơn v1.0.0. 5 số giảm nhiều nhất:

- max, khởi động nguội (s): 0.09, nay 0.16
- max, câu ngắn, trung vị (ms): 1.06, nay 1.51
- base, khởi động nguội (s): 0.08, nay 0.11
- lite, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.402, nay 0.275
- max, long: đoạn văn do viBERT-CAPU gán nhãn, khớp cả câu: 0.417, nay 0.304

Danh sách đủ: `docs/COMPARISON.vi.md`.

Mọi bộ test và model: `docs/COMPARISON.vi.md`.

## So sánh với model khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | F1 dấu phẩy (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | 7.25 MB | 0.936 / 0.700 | 0.934 / 0.727 | 0.932 / 0.677 | 0.625 | 2.9 |
| **CunCAPU lite (INT8)** | 2.30 MB | 0.922 / 0.627 | 0.920 / 0.672 | 0.923 / 0.634 | 0.572 | 1.3 |
| **CunCAPU max (FP32)** | 28.27 MB | 0.935 / 0.698 | 0.935 / 0.728 | 0.932 / 0.675 | 0.623 | 8.5 |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 151.7 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 436.2 |

Mỗi ô: word acc / F1 dấu câu. Input là văn bản tham chiếu viết thường, bỏ dấu câu; cùng máy, cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần không quá 128 từ (giới hạn 512 subword).

Điều kiện đo như nhau: cùng phần cứng, preprocessing và tập frozen độc lập.

## Hiệu năng và kích thước

| Model | Khởi động nguội | Câu ngắn (trung vị) | Đoạn văn | RAM đỉnh |
|---|---:|---:|---:|---:|
| base | 0.11 s | 0.43 ms | 35,533 âm tiết/s | 88 MB |
| lite | 0.09 s | 0.23 ms | 80,819 âm tiết/s | 74 MB |
| max | 0.16 s | 1.51 ms | 11,939 âm tiết/s | 132 MB |

Toàn bộ lệnh `restore()`, CPU, 1 luồng.

## Training và tái lập

Các model được train bằng cách chưng cất (distillation) từ một encoder đã fine-tune cho tác vụ này. Điểm bắt đầu là checkpoint CC-BY-SA-4.0 [dragonSwing/vibert-capu](https://huggingface.co/dragonSwing/vibert-capu). Bản phát hành không chứa encoder đó.

Văn bản train: Wikipedia tiếng Việt (CC BY-SA), văn bản web tiếng Việt FineWeb-2 (ODC-By) và một phần nhỏ văn bản chat và câu hỏi tổng hợp, sinh bằng một mô hình ngôn ngữ giấy phép Apache-2.0. Bản phát hành không chứa các văn bản này.

Mã train và lệnh đánh giá nằm trong repo research. Các bộ test được giữ cố định.
Hàng train nào có tám từ liền nhau trùng với bộ test đều bị loại. Bộ văn bản web có `?` `!` `:` được tạo sau, nên các hàng của nó trùng tám từ liền nhau với dữ liệu train đã bị bỏ khỏi bộ test.

## Cấu trúc dự án

```
models/            artifact ONNX + vocab + manifest
src/               SDK Python tuỳ chọn
tests/             test contract và smoke test
docs/              hợp đồng ONNX, ghi chú model card
```

## Giới hạn hiện tại

- Dấu phẩy là dấu khó nhất trên văn bản dài: F1 của base từ 0.62 đến 0.71. Người viết cũng đặt dấu phẩy khác nhau.
- `:` `?` `!` khó hơn dấu chấm. F1 của base trên văn bản web có các dấu này: `:` 0.62, `?` 0.85, `!` 0.53.
- Không có nhãn riêng cho `;` và `…`: model đặt `,` ở chỗ của `;`, còn `;` và `…` có sẵn thì giữ nguyên.
- Văn bản gõ không dấu mất nhiều tín hiệu: F1 dấu câu 0.61, trong khi có dấu là 0.70.
- Mặc định mỗi dòng được xử lý riêng. Văn bản bị ngắt dòng cần `join_lines=True`.
- Điểm tin cậy chưa được hiệu chỉnh. Phần CDATA và HTML không được bảo vệ.

## Hướng phát triển

- Hiệu chỉnh confidence theo từng lớp tốt hơn.
- Thêm dữ liệu distillation cấp đoạn văn và benchmark văn bản dài.
- Nén thêm nhưng không hy sinh chất lượng đã đo được.

## Giấy phép

Weights: CC-BY-SA-4.0 (ghi công teacher). Code: Apache-2.0. Xem LICENSE, NOTICE.md, MODEL_LICENSE.md.

## Trích dẫn

Nếu bạn dùng CunCAPU, hãy trích dẫn nó và model mà nó được chưng cất từ đó:

```bibtex
@misc{cuncapu2026,
  title        = {CunCAPU: lightweight Vietnamese capitalization and punctuation restoration (ONNX)},
  author       = {{C{\'u}n Research}},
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
```

Dataset benchmark (không redistribute ở đây; hãy ghi công khi bạn dùng):
UD Vietnamese-VTB và UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022), Wikipedia tiếng Việt (CC BY-SA 4.0) và FineWeb-2 (ODC-By, <https://huggingface.co/datasets/HuggingFaceFW/fineweb-2>).

## Liên kết

- GitHub: https://github.com/cun-research/CunCAPU
- Hugging Face: https://huggingface.co/cun-research/CunCAPU
