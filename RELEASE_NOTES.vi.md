# CunCAPU v1.0.0

Bản phát hành công khai đầu tiên của CunCAPU: khôi phục dấu câu và viết hoa tiếng Việt offline bằng model ONNX nhỏ (base INT8 6 MB, lite INT8 2 MB, FP32 `max`), chạy CPU, không cần server.

## File

| File | Dung lượng | Lượng tử | SHA-256 |
|---|---:|---|---|
| `cun-capu.onnx` | 6.11 MB | int8-static-qdq | `0327573076c4dfcd…` |
| `cun-capu-max.onnx` | 23.86 MB | fp32 | `4198c6aefe9dedf9…` |
| `cun-capu-lite.onnx` | 2.25 MB | int8-static-qdq | `6563b754f3d6f6b0…` |

## Tính năng

- Văn bản dài: một lượt tới 512 âm tiết, dài hơn thì cửa sổ có 128 âm tiết ngữ cảnh mỗi phía.
- Viết hoa đầu câu bằng luật sau `. ? !`; model chỉ quyết định tên riêng, viết tắt (không viết hoa sau dấu phẩy).
- Số, ngày, đường dẫn, URL, email, code được giữ nguyên.
- Chịu được input VIẾT HOA, Tiêu Đề, không dấu; `join_lines=True` cho phụ đề/ASR; văn bản đã có dấu câu được giữ nguyên phần lớn.
- INT8 lượng tử tĩnh: chạy batch cho kết quả y hệt batch=1.

## Kết quả trên văn bản chưa từng thấy (`restore()` thật)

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

Giấy phép: xem LICENSE / MODEL_LICENSE.md / NOTICE.md.
