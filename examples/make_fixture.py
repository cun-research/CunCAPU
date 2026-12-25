"""Write examples/fixture.json for the parity programs of the other languages: exact model inputs with
the expected argmax, and texts with the expected output of restore(). Re-run after changing models/ or the rules.

  python examples/make_fixture.py
  python examples/make_fixture.py texts.json big.json   # restore() cases of your own: a JSON list of texts
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import onnxruntime as ort  # noqa: E402

from cuncapu import Restorer  # noqa: E402
from cuncapu.features import Vocab, encode_batch, nfc, split_protected_spans, syllable_spans  # noqa: E402

MODEL = "models/cun-capu.onnx"
TEXTS = ["hôm nay trời đẹp chúng tôi đi dạo ở hồ gươm hà nội",
         "theo báo cáo năm 2024 doanh thu tăng 12,5% so với cùng kỳ bạn có tin không",
         "kubernetes và docker là hai công cụ phổ biến"]
WRAPPED = "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi phía bắc"
RESTORE = [
    *TEXTS, "", "  \n", WRAPPED, WRAPPED.replace("\n", "\r\n") + "\r\n", "- " + WRAPPED,
    "giới thiệu chung\ntrường được thành lập năm 1995 với hơn hai trăm học sinh\nliên hệ",
    "Giới thiệu chung\nTrường được thành lập năm 1995, với hơn hai trăm học sinh.\nLiên hệ",
    "- mua rau và thịt\n- gọi điện cho mẹ", "bước 1 đun nước\nbước 2 cho mì vào",
    "trăm năm trong cõi người ta\nchữ tài chữ mệnh khéo là ghét nhau\n"
    "trải qua một cuộc bể dâu\nnhững điều trông thấy mà đau đớn lòng",
    "bạn chạy lệnh sau\n```sh\npip install cuncapu\n\n# xong\n```\nsau đó mở tệp kết quả để xem",
    "1\n00:00:01,000 --> 00:00:03,000\nhôm nay chúng ta sẽ học cách\nnấu món phở bò hà nội",
    "ừ thì ờ tôi nghĩ là ừm cái này ờ nó cũng không khó lắm đâu ờm mình cứ làm thử xem",
    "anh nam nói “hà nội đẹp quá” rồi gửi mail tới hr@Company.com và https://a.vn/AbC",
    'định dạng {"name": "nam"} là hợp lệ, còn "hà nội" thì không', "tôi mua 50kg gạo giá 1.500.000đ. iPhone hỏng rồi",
    "trời đẹp . tôi đi chơi !", "HÔM NAY TRỜI ĐẸP QUÁ", "Tôi gặp anh Nam, rồi về hà nội (mỹ) – hôm qua",
    " ".join(["học sinh đi học bằng xe đạp đến trường vào buổi sáng"] * 60)]
OPTIONS = [{}, {"join_lines": True}, {"join_lines": False}, {"mode": "preserve"}, {"mode": "stream"},
           {"capitalize_first": False, "ensure_final_period": True}]


def restore_cases(texts: list[str]) -> list[dict]:
    with Restorer(model_path=ROOT / MODEL, threads=1) as r:
        return [{"text": t, **opt, "restored": r.restore(t, **opt)} for t in texts for opt in OPTIONS]


def main() -> int:
    if len(sys.argv) == 3:
        texts = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        big = {"model": MODEL, "cases": [], "oov": [], "outputs": [], "feat_dim": 4, "char_len": 16,
               "restore": restore_cases(texts)}
        Path(sys.argv[2]).write_text(json.dumps(big, ensure_ascii=False), encoding="utf-8")
        print(f"{sys.argv[2]}: {len(big['restore'])} restore cases")
        return 0
    vocab = Vocab.load(ROOT / "models" / "vocab.json")
    sess = ort.InferenceSession(str(ROOT / MODEL), providers=["CPUExecutionProvider"])
    outs = [o.name for o in sess.get_outputs()]
    names = ("syll_ids", "char_ids", "char_mask", "feats", "mask")
    cases = []
    for text in TEXTS:
        text = nfc(text)
        sylls = [sp.core for sp in syllable_spans(text, split_protected_spans(text))]
        feed = dict(zip(names, encode_batch([sylls], vocab), strict=True))
        res = sess.run(outs, feed)
        cases.append({"text": text, "T": len(sylls), **{k: v.reshape(-1).tolist() for k, v in feed.items()},
                      "argmax": {n: r[0].argmax(-1).tolist() for n, r in zip(outs, res, strict=True)}})
    oov = [{"lower": w, "n_vocab": len(vocab.syll), "buckets": vocab.hash_buckets, "id": vocab.syll_id(w)}
           for w in ("zxqwv", "kubernetes", "ờmmmm") if w not in vocab.syll]
    fx = {"model": MODEL, "feat_dim": int(feed["feats"].shape[-1]), "char_len": vocab.max_chars,
          "outputs": outs, "cases": cases, "oov": oov, "restore": restore_cases(RESTORE)}
    (ROOT / "examples" / "fixture.json").write_text(json.dumps(fx, ensure_ascii=False), encoding="utf-8")
    print(f"fixture: {len(cases)} cases, {len(oov)} OOV probes, {len(fx['restore'])} restore cases, outputs {outs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
