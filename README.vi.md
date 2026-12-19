# CunCAPU — NLP tiếng Việt cho Cún Research

Phục hồi chữ hoa và dấu câu cho tiếng Việt, đóng gói dưới dạng ONNX nhỏ gọn.

[Model trên Hugging Face](https://huggingface.co/cun-research/CunCAPU) · [English](README.md)

## Cún Research

Cún Research xây dựng các mô hình NLP tiếng Việt nhỏ, chạy offline: distill tri thức
từ teacher mạnh sang student gọn, dùng ONNX làm định dạng triển khai và giữ pipeline
train có thể tái lập.

## Tổng quan dự án

TCN tích chập dilated hai đầu ra punct/case; distillation tri thức từ viBERT-CAPU GECToR (CC-BY-SA-4.0) và gold Wikipedia. Bản gốc: hidden 320, emb 160, 7 khối (dilations 1–64). Bản lite: hidden 160, emb 80, 6 khối (1–32), dùng chung vocab.

## Tính năng chính

- Artifact ONNX nhỏ (profile balanced + compact), không cần server.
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

| Artifact | File | Tham số | Dung lượng |
|---|---|---:|---:|
| Bản gốc INT8 (khuyến nghị) | `cun-capu.onnx` | 5,958,955 | 6.11 MB |
| Bản gốc FP32 (`max`) | `cun-capu-max.onnx` | 5,958,955 | 23.86 MB |
| Bản lite INT8 | `cun-capu-lite.onnx` | 2,154,235 | 2.25 MB |

`max` = trọng số độ chính xác đầy đủ (FP32), `lite` = bản nhẹ hơn, `nano` để dành
cho bản nhỏ nhất tương lai. Mọi artifact dùng chung một `vocab.json`.
- Hugging Face: https://huggingface.co/cun-research/CunCAPU

## Benchmark

| Artifact | Dung lượng | Gold sentence-exact | Held-out punct+case acc | Wiki-gold punct+case acc | Wiki2 punct+case acc |
|---|---:|---:|---:|---:|---:|
| `cun-capu-max.onnx` (FP32) | 23.86 MB | 0.88 | 0.9798 | 0.9239 | 0.9186 |
| `cun-capu.onnx` (INT8) **(khuyến nghị)** | 6.11 MB | 0.88 | 0.9799 | 0.9237 | 0.9189 |
| `cun-capu-lite.onnx` (INT8) | 2.25 MB | 0.96 | 0.9776 | 0.9218 | 0.9105 |

Gold = 25 câu viết tay; held-out = văn bản chưa thấy do teacher gán nhãn;
wiki/wiki2 = văn bản Wikipedia tiếng Việt thật đã giữ nguyên dấu câu và chữ hoa, tách khỏi train.
Mọi artifact phát hành dùng chung một `vocab.json`. Chỉ số từng lớp của mỗi artifact: `models/manifest.json`.

CunCAPU là student được distill, không thay mọi trường hợp của teacher: nhỏ hơn ~20-75 lần và nhanh hơn ~100 lần trên CPU. Bản lite nhỏ hơn 2,7 lần, nhanh ~2 lần so với base, độ chính xác gần như tương đương.

### Kết quả trên văn bản chưa từng thấy (`restore()` thật)

| Bộ test | base INT8 | lite INT8 |
|---|---:|---:|
| 6 bài văn, theo đoạn — word acc / punct F1 | 0.914 / 0.537 | 0.907 / 0.511 |
| Wikipedia, bài held-out (đoạn) — word acc / punct F1 | 0.920 / 0.659 | 0.914 / 0.638 |
| **web, ngoài miền** (FineWeb-2 test, đoạn) — word acc / punct F1 | 0.910 / 0.549 | 0.907 / 0.537 |
| gõ không dấu — word acc / punct F1 | 0.886 / 0.408 | 0.885 / 0.415 |
| VIẾT HOA TOÀN BỘ — word acc / punct F1 | 0.912 / 0.580 | 0.908 / 0.570 |
| ngắt dòng tuỳ ý, `join_lines=True` — word acc / punct F1 | 0.914 / 0.583 | 0.910 / 0.571 |
| Tốc độ, âm tiết/giây (1 luồng) | 23,089 | 45,778 |

Đầy đủ giao thức và mọi bộ test: `docs/BENCHMARK.md`.

## So sánh với các model khôi phục dấu câu / viết hoa tiếng Việt khác

| Model | Dung lượng | Bài văn | Wikipedia (đoạn) | Web (đoạn) | Dấu phẩy F1 (web) | ms / đoạn |
|---|---:|---:|---:|---:|---:|---:|
| **CunCAPU base (INT8)** | **6.11 MB** | **0.914 / 0.537** | **0.920 / 0.659** | **0.910 / 0.549** | **0.458** | **4.0** |
| **CunCAPU lite (INT8)** | **2.25 MB** | **0.907 / 0.511** | **0.914 / 0.638** | **0.907 / 0.537** | **0.458** | **2.1** |
| viBERT-CAPU INT8 | 115.71 MB | 0.922 / 0.645 | 0.879 / 0.614 | 0.918 / 0.596 | 0.623 | 130.1 |
| viBERT-CAPU FP32 | 459.45 MB | 0.926 / 0.666 | 0.901 / 0.627 | 0.923 / 0.616 | 0.636 | 374.9 |

Ô = word acc / punct F1. Input = văn bản tham chiếu hạ thường và bỏ dấu câu; cùng bộ chấm, CPU 1 luồng. viBERT-CAPU chạy 2 vòng, mỗi lần ≤128 từ (giới hạn 512 subword).

Điều kiện đo như nhau: cùng phần cứng, preprocessing và tập frozen độc lập.

## Hiệu năng và kích thước

| Artifact | Cold start | Warm p50 (câu ngắn) | Thông lượng | Văn bản dài | RAM đỉnh |
|---|---:|---:|---:|---:|---:|
| `cun-capu.onnx` (gốc INT8) | 0.10 s | 0.39 ms | 2,559 câu/s | 21,888 âm tiết/s | 79 MB |
| `cun-capu-lite.onnx` (INT8) | 0.08 s | 0.24 ms | 4,249 câu/s | 47,241 âm tiết/s | 77 MB |

Toàn bộ đường `restore()` (featurize + ONNX + dựng lại văn bản), CPU, 1 luồng.

## Training và tái lập

Teacher: viBERT-CAPU GECToR ONNX (int4/fp32), không đóng gói trong bản phát hành.

Script train, manifest dataset và lệnh eval nằm trong repo research. Tập test
frozen được kiểm tra chồng chéo với dữ liệu train bằng `scripts/check_frozen_leak.py`.

## Cấu trúc dự án

```
models/            artifact ONNX + vocab + manifest
src/               SDK Python tuỳ chọn
tests/             test contract và smoke test
docs/              hợp đồng ONNX, ghi chú model card
```

## Giới hạn hiện tại

Không có nhãn riêng cho `;` hoặc `…` (map thành `,` / giữ nguyên); dấu phẩy là dấu kém chắc chắn nhất trên văn bản dài lạ; `!`/`?` trong văn hội thoại còn thiếu; CDATA/HTML không phải protected span; độ tin cậy chưa hiệu chỉnh.

## Hướng phát triển

- Hiệu chỉnh confidence theo từng lớp tốt hơn.
- Thêm dữ liệu distillation cấp đoạn văn và benchmark văn bản dài.
- Nén thêm nhưng không hy sinh chất lượng đã đo được.

## Giấy phép

Weights: CC-BY-SA-4.0 (ghi công teacher). Code: Apache-2.0. Xem LICENSE, NOTICE.md, MODEL_LICENSE.md.

## Trích dẫn

Hãy trích dẫn repo Cún Research và các dự án teacher trong NOTICE.md.

## Trích dẫn

Nếu bạn dùng CunCAPU, hãy trích dẫn nó và teacher mà nó được distill từ:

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
UD Vietnamese-VTB và UD Vietnamese-TueCL (CC BY-SA 4.0, <https://github.com/UniversalDependencies>), VietPunc (<https://github.com/heraclex12/vietpunc>), JointCapPunc (<https://github.com/anhtunguyen98/JointCapPunc>, Interspeech 2022) và Wikipedia tiếng Việt (CC BY-SA 4.0).

## Liên kết

- GitHub: https://github.com/cun-research/CunCAPU
- Hugging Face: https://huggingface.co/cun-research/CunCAPU
