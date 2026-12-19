"""Public CunCAPU tests: contract featurization + shipped model (if present)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from cuncapu.features import Vocab, capu_syllables, encode_batch, restore_from_labels

PUBLIC = Path(__file__).resolve().parent.parent
HAS_MODEL = (PUBLIC / "models" / "cun-capu.onnx").exists()

def test_capu_syllables_strip_edge_punct():
    assert capu_syllables("Hà Nội, là thủ-đô.") == ["Hà", "Nội", "là", "thủ-đô"]

def test_capu_syllables_curly_quotes_and_dash():
    # nháy đơn cong ‘...’ và gạch ngang độc lập không dính vào âm tiết / không thành âm tiết
    assert capu_syllables("‘lỗi thời’ rồi — sách") == ["lỗi", "thời", "rồi", "sách"]
    from cuncapu.features import split_protected_spans, syllable_spans
    cores = [sp.core for sp in syllable_spans("sách — đèn", split_protected_spans("sách — đèn"))]
    assert cores == ["sách", "đèn"]

def test_restore_from_labels():
    assert restore_from_labels(["hà", "nội", "là"], [0, 0, 2], [1, 1, 0]) == "Hà Nội là."

def test_encode_shapes_and_oov():
    v = Vocab.from_dict({"syll": {"hà": 1}, "chars": {"h": 1},
                         "hash_buckets": 64, "max_chars": 16})
    syll, chars, cmask, feats, mask = encode_batch([["hà", "chưa_thấy"]], v)
    assert syll.shape == (1, 2) and syll[0, 1] >= 2
    assert feats.shape == (1, 2, 4)

@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_shipped_model_end_to_end():
    from cuncapu import Restorer
    r = Restorer(model_dir=PUBLIC / "models")
    try:
        out = r.restore("hà nội là thủ đô việt nam")
        assert [w.strip(".,:?!").lower() for w in out.split()] == \
            ["hà", "nội", "là", "thủ", "đô", "việt", "nam"]
        tags = r.tag("bạn có khỏe không hôm nay")
        # Chữ đầu câu do hậu xử lý (_upper_first_alpha) đảm bảo — model không
        # nhất thiết dự đoán `capital` ở âm tiết đầu; kiểm tra output thật.
        assert len(tags) == 6
        assert r.restore("bạn có khỏe không hôm nay").startswith("Bạn")
        assert r.restore_batch(["học sinh đi học"])[0] == r.restore("học sinh đi học")
        info = r.model_info()
        assert info["bytes"] > 0 and len(info["sha256"]) == 64
        # long text does not crash and preserves words
        long_text = " ".join(["học sinh đi học bằng xe đạp"] * 30)
        restored = r.restore(long_text)
        assert restored.lower().count("học") >= 30
    finally:
        r.close()

@pytest.mark.skipif(not (PUBLIC / "tests" / "golden.json").exists(),
                    reason="golden.json generated at release time")
def test_golden_vectors():
    from cuncapu import Restorer
    r = Restorer(model_dir=PUBLIC / "models")
    try:
        cases = json.loads((PUBLIC / "tests" / "golden.json").read_text(encoding="utf-8"))
        for case in cases:
            assert [s.lower() for s in capu_syllables(case["text"])] == case["syllables"]
            tags = r.tag(case["text"])
            assert [(t.punct, t.case) for t in tags] == \
                [(t["punct"], t["case"]) for t in case["tags"]], case["text"]
            assert r.restore(case["text"]) == case["restored"], case["text"]
    finally:
        r.close()


def test_explicit_missing_model_path_is_error_not_fallback(tmp_path):
    from cuncapu import Restorer
    with pytest.raises(FileNotFoundError):
        Restorer(model_path=str(tmp_path / "nope.onnx"))


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_quoted_json_literal_preserved():
    from cuncapu import Restorer
    r = Restorer(model_dir=PUBLIC / "models")
    try:
        text = 'định dạng {"name": "cun-capu", "version": "1.0.0"} là hợp lệ'
        out = r.restore(text, mode="preserve")
        assert '"cun-capu"' in out and '"1.0.0"' in out
    finally:
        r.close()


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_hard_integrity_properties():
    """Tính chất bền (không phụ thuộc số đo): đầu vào khó không được làm hỏng nội dung."""
    from cuncapu import Restorer
    from cuncapu.features import split_protected_spans, syllable_spans

    r = Restorer(model_dir=PUBLIC / "models")
    try:
        # chỉ dấu câu / khoảng trắng / rỗng: không crash, giữ nguyên
        assert r.restore("") == ""
        assert r.restore("   ") == "   "
        assert r.restore("... — ...") == "... — ..."
        # nhiều dòng: dòng trống giữ nguyên, mỗi dòng xử lý độc lập
        out = r.restore("hà nội là thủ đô\n\nhọc sinh đi học")
        lines = out.split("\n")
        assert len(lines) == 3 and lines[1] == ""
        assert lines[0].startswith("Hà") and lines[2].startswith("Học")
        # văn bản dài (56 âm tiết) + câu kết bằng '?': cores giữ nguyên, thứ tự giữ nguyên
        long_text = ("bạn có biết tại sao bầu trời có màu xanh khi trời nắng không " * 4).strip()
        restored = r.restore(long_text)
        cores_in = [s.core.lower() for s in syllable_spans(long_text, split_protected_spans(long_text))]
        cores_out = [s.core.lower() for s in syllable_spans(restored, split_protected_spans(restored))]
        assert cores_out == cores_in
        # URL/email/số/path trong câu dài vẫn nguyên văn
        tricky = ("xem thêm tại https://example.com/a?x=1 và gửi về địa chỉ hotro@example.com "
                  "giá vé 150.000 đồng hạn 12/03/2026 tại quầy số 5 đường lê lợi " * 2).strip()
        out2 = r.restore(tricky)
        for piece in ("https://example.com/a?x=1", "hotro@example.com", "150.000", "12/03/2026"):
            assert piece in out2
        # preserve: không hạ chữ hoa có sẵn ở bất kỳ vị trí nào
        kept = r.restore("Hà Nội Là Thủ Đô Của Việt Nam", mode="preserve")
        assert [w.strip(".,:?!") for w in kept.split()][:3] == ["Hà", "Nội", "Là"], kept
        # stream: không thêm dấu chấm cuối đoạn khi input chưa có dấu kết
        streamed = r.restore("hôm nay chúng ta họp lớp ở quán cà phê quen thuộc", mode="stream")
        assert not streamed.rstrip().endswith(".")
        # tag() khớp restore() ở mức nhãn cho input thường
        tags = r.tag("hà nội là thủ đô của việt nam")
        assert [t.syllable for t in tags] == ["hà", "nội", "là", "thủ", "đô", "của", "việt", "nam"]
        assert all(t.punct in (",", ".", ":", "?", "!", "NONE") for t in tags)
    finally:
        r.close()


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_protected_spans_and_preserve_mode():
    from cuncapu import Restorer
    r = Restorer(model_dir=PUBLIC / "models")
    try:
        out = r.restore("bạn có thể dùng `npm install` để cài thư viện không")
        assert "`npm install`" in out
        out2 = r.restore("giá vé là 150.000 đồng ngày 12/03/2026 tại quầy")
        assert "150.000" in out2 and "12/03/2026" in out2
        kept = r.restore("Bạn Có Khỏe Không Hôm Nay?", mode="preserve")
        assert kept.startswith("Bạn Có Khỏe")  # preserve không hạ chữ đã hoa
        with pytest.raises(ValueError):
            r.restore("xin chào", mode="bogus")
    finally:
        r.close()


@pytest.mark.parametrize("n", [0, 1, 511, 512, 513, 1300])
def test_window_plan_covers_each_syllable_once_with_context(n):
    from cuncapu.features import window_plan
    kept = []
    for s, e, lo, hi in window_plan(n):
        assert e - s <= 512 and (s == 0 or lo >= 128) and (e == n or (e - s) - hi >= 128)
        kept += range(s + lo, s + hi)
    assert kept == list(range(n))


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_long_input_windows_equal_single_pass():
    from cuncapu import Restorer
    r = Restorer(model_dir=PUBLIC / "models")
    try:
        sylls = ("hôm nay trời đẹp nên chúng tôi đi dạo ở công viên gần nhà "
                 "sau đó chúng tôi ghé quán cà phê quen thuộc " * 30).split()
        assert len(sylls) > 512
        p, c = r.predict_labels(sylls)
        full_p, full_c = r._run(sylls)
        assert p == full_p.argmax(-1).tolist() and c == full_c.argmax(-1).tolist()
    finally:
        r.close()


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_comma_keeps_lowercase_and_numbers_take_punct():
    from cuncapu import Restorer
    r = Restorer(model_dir=PUBLIC / "models")
    try:
        out = r.restore("xin chào, tôi là nam, rất vui được gặp bạn")
        assert ", tôi" in out and ", rất" in out, out
        out = r.restore("hôm qua chúng tôi đi học sau đó cả nhóm đi ăn phở", mode="stream")
        assert out[0].islower(), out  # stream: đoạn có thể bắt đầu giữa câu
        out = r.restore("việt nam giành độc lập năm 1945 sau đó cả nước bước vào kháng chiến")
        assert "năm," not in out and "năm." not in out and "1945" in out, out
        assert r.restore("giá tăng 2% so với năm ngoái").count("2%") == 1
    finally:
        r.close()


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_url_in_brackets_and_line_start_code_not_recased():
    from cuncapu import Restorer
    with Restorer(model_dir=PUBLIC / "models") as r:
        assert "(https://x.com)" in r.restore("xem tài liệu (https://x.com) để biết thêm")
        assert r.restore("`npm install` rồi chạy lại").startswith("`npm install`")


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_join_lines_keeps_newlines_and_shares_context():
    from cuncapu import Restorer
    with Restorer(model_dir=PUBLIC / "models") as r:
        text = "hôm nay chúng tôi đi học\nsau đó cả nhóm\nđi ăn phở ở hà nội\n\nđoạn mới bắt đầu ở đây"
        out = r.restore(text, join_lines=True)
        assert out.count("\n") == text.count("\n") and "\n\n" in out
        assert out.split("\n")[1][:1].islower(), out  # dòng giữa câu không bị viết hoa
        assert out.split("\n\n")[1][:1].isupper(), out  # đoạn mới vẫn viết hoa đầu


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_restore_is_stable_on_its_own_output():
    from cuncapu import Restorer
    with Restorer(model_dir=PUBLIC / "models") as r:
        for text in ("hôm qua tôi đi chợ mua rau sau đó về nhà nấu cơm cho cả gia đình mẹ tôi rất vui",
                     "theo báo cáo của bộ y tế số ca mắc mới trong tuần qua giảm mạnh nhờ chiến dịch tiêm chủng "
                     "tuy nhiên các chuyên gia khuyến cáo người dân vẫn cần giữ thói quen đeo khẩu trang"):
            once = r.restore(text)
            assert r.restore(once) == once, once
