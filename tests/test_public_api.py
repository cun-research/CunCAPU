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
        assert out.split("\n")[2][:1].islower(), out  # dòng giữa câu không bị viết hoa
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


def _fake_restorer(punct=0, case=0):
    """Restorer với model giả (mọi âm tiết cùng một nhãn): test riêng luật dựng lại văn bản."""
    from cuncapu.infer import Restorer
    r = Restorer.__new__(Restorer)
    r.predict_labels = lambda sylls, *_margin: ([punct] * len(sylls), [case] * len(sylls))
    r._soft_wrapped = lambda _lines: False
    return r


@pytest.mark.parametrize("text,expected", [
    # chữ hoa bên trong từ là cố ý, kể cả ở đầu câu
    ("tôi dùng YouTube, GitHub và macOS", "Tôi dùng YouTube, GitHub và macOS"),
    ("mẹ mua NaCl rồi. iPhone hỏng", "Mẹ mua NaCl rồi. iPhone hỏng"),
    ("iOS 17", "iOS 17"), ("eBay là gì", "eBay là gì"),
    # dòng toàn hoa hoặc hoa/thường ngẫu nhiên vẫn được khôi phục
    ("HÔM NAY TRỜI ĐẸP", "Hôm nay trời đẹp"), ("hÔm nAy tRời đẹp", "Hôm nay trời đẹp"),
    # đầu câu: số dính đơn vị giữ nguyên, số thứ tự thì không
    ("50kg gạo", "50kg gạo"), ("8h30 sáng họp. 10h về", "8h30 sáng họp. 10h về"),
    ("1.mở máy", "1.Mở máy"), ("1,5kg thịt. 10-15kg gạo", "1,5kg thịt. 10-15kg gạo"),
    ("µm là đơn vị", "µm là đơn vị"),  # "Μ" (mu hoa) là chữ khác
    # dấu rời kết thúc câu như dấu dính
    ("hôm nay trời đẹp . tôi đi chơi", "Hôm nay trời đẹp . Tôi đi chơi"),
    ("trời đẹp\u00a0. tôi đi", "Trời đẹp\u00a0. Tôi đi"),
])
def test_case_rules(text, expected):
    r = _fake_restorer()
    assert r.restore(text) == expected
    assert r.restore(expected) == expected


@pytest.mark.parametrize("text,expected", [
    # không nhân đôi dấu rời
    ("trời đẹp . tôi vui !", "Trời, đẹp . Tôi, vui !"),
    ("cái gì ??? thật à", "Cái, gì ??? Thật, à,"),
    ("đẹp\u00a0! ở mỹ\u00a0(florida)", "Đẹp\u00a0! Ở, mỹ\u00a0(florida),"),
    # URL/email dính trong token: token kết thúc trước nó và không nhận dấu
    ("vào link:https://youtu.be/AbCdE xem", "Vào, link:https://youtu.be/AbCdE xem,"),
    ("đặt url=https://a.vn/B nhé", "Đặt, url=https://a.vn/B nhé,"),
    ("gửi email:hr@Company.com nhé", "Gửi, email:hr@Company.com nhé,"),
    # không chèn dấu trước "(" và gạch ngang rời
    ("ở florida (mỹ) rồi", "Ở, florida (mỹ), rồi,"),
    ("học bài — mai thi – rồi - nghỉ", "Học, bài — mai, thi – rồi - nghỉ,"),
])
def test_mark_rules(text, expected):
    assert _fake_restorer(punct=1).restore(text) == expected


@pytest.mark.parametrize("text,expected", [
    # lời trong nháy (thẳng hoặc cong): chỉ sửa hoa/thường, không chèn dấu
    ('nói "hà nội đẹp" rồi', 'Nói, "Hà Nội Đẹp" Rồi,'),
    ("nói “hà nội đẹp” rồi", "Nói, “Hà Nội Đẹp” Rồi,"),
    # literal: nội dung toàn ASCII hoặc sát { } [ ] = hay '":'
    ('bấm "save as" đi', 'Bấm, "save as" Đi,'),
    ('là {"tên": "hà nội", "số": "một"}', 'Là, {"tên": "hà nội", "số": "một"}'),
    ('gán ["hà nội"] đi', 'Gán, ["hà nội"] Đi,'),
    ('biến="hà nội" đi', 'Biến="hà nội" Đi,'),
])
def test_quote_rules(text, expected):
    assert _fake_restorer(punct=1, case=1).restore(text) == expected


def test_corrupted_output_is_rejected(monkeypatch):
    from cuncapu import infer
    from cuncapu.features import split_protected_spans, syllable_spans
    line = "giá 3.5 triệu xem https://a.vn/AbC"
    protected = split_protected_spans(line)
    spans = syllable_spans(line, protected)
    cores = [sp.core for sp in spans]
    ok = infer.Restorer._integrity_ok
    assert ok(line, line, spans, protected, cores)
    assert not ok(line, line.replace("AbC", "abc"), spans, protected, cores)
    assert not ok(line, line, spans, protected, [c.replace("3.5", "35") for c in cores])
    monkeypatch.setattr(infer, "apply_case", lambda syl, _case: syl[:-1])
    assert _fake_restorer(punct=1).restore("hôm nay vui") == "Hôm nay vui"  # fallback an toàn


def test_many_urls_on_one_line_scan_fast():
    import time

    from cuncapu.features import split_protected_spans, syllable_spans
    text = 'xem https://a.vn/x rồi nói "abc" nhé ' * 4000
    start = time.perf_counter()
    assert len(syllable_spans(text, split_protected_spans(text))) == 16000
    assert split_protected_spans("a" * 200_000) == []  # một token rất dài (base64)
    assert time.perf_counter() - start < 2  # thường ~0,1 s; quét bậc hai mất ~6 s


def test_line_ends_are_kept():
    r = _fake_restorer(punct=2)
    # dấu kết dời ra sau URL: trước "\r", và không đứng sau dấu có sẵn
    assert r.restore("xem https://a.vn/x\r\nxem https://a.vn/x rồi:") == "Xem https://a.vn/x.\r\nXem https://a.vn/x rồi:"
    assert _fake_restorer().restore("xin chào\r\n", ensure_final_period=True) == "Xin chào.\r\n"
    assert _fake_restorer().restore("một\r\nhai\r\n\r\nba", join_lines=True) == "Một\r\nhai\r\n\r\nBa"


def test_detached_marks_count_as_punctuated_input():
    from cuncapu.features import PUNCTUATED_MIN_MARGIN
    r, margins = _fake_restorer(), []
    r.predict_labels = lambda sylls, margin, *_rest: margins.append(margin) or ([0] * len(sylls), [0] * len(sylls))
    r.restore("trời đẹp . tôi đi chơi\ntrời đẹp tôi đi chơi")
    assert margins == [PUNCTUATED_MIN_MARGIN, 0.0]


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_glued_url_does_not_block_the_rest_of_the_line():
    from cuncapu import Restorer
    with Restorer(model_dir=PUBLIC / "models") as r:
        out = r.restore("bạn vào link:https://youtu.be/AbCdE xem đi hôm nay hà nội mưa to quá")
        assert "link:https://youtu.be/AbCdE xem" in out and "Hà Nội" in out, out


def test_deliberate_case_changes_only_with_a_clear_margin():
    import numpy as np
    from cuncapu.features import CASED_MIN_MARGIN, predict_windows

    def run(gap):
        case = np.zeros((1, 5), np.float32)
        case[0, 0] = gap  # model: lower
        return lambda _chunk: (np.zeros((1, 6), np.float32), case)
    assert predict_windows(run(CASED_MIN_MARGIN - 0.1), ["nam"], 0.0, [1])[1] == [1]
    assert predict_windows(run(CASED_MIN_MARGIN + 0.1), ["nam"], 0.0, [1])[1] == [0]
    assert predict_windows(run(0.1), ["nam"], 0.0, [-1])[1] == [0]
    r, seen = _fake_restorer(), []
    r.predict_labels = lambda sylls, _margin, case, *_rest: seen.append(case) or ([0] * len(sylls), [0] * len(sylls))
    for line in ("Tôi gặp anh Nam, rồi về.", "tôi gặp anh nam, rồi về.", "Tôi Gặp Anh Nam, rồi về.", "Tôi gặp anh Nam"):
        r.restore(line)
    assert seen == [[1, 0, 0, 1, 0, 0], None, None, None]


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_soft_wrapped_lines_share_one_context():
    from cuncapu import Restorer
    text = "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi phía bắc\nđể trẻ em vùng cao không phải đi học quá xa"
    with Restorer(model_dir=PUBLIC / "models") as r:
        assert r.restore(text) == r.restore(text, join_lines=True)
        assert r.restore(text, join_lines=False) != r.restore(text)
        for lines in ("- mua rau\n- mua thịt\n- mua gạo", "bước 1 đun nước\nbước 2 cho mì vào",
                      "Hôm nay tôi đi học.\nNgày mai tôi nghỉ."):
            assert r.restore(lines) == r.restore(lines, join_lines=False)
        assert r.restore(text, mode="stream") == r.restore(text, mode="stream", join_lines=False)


def test_line_end_needs_a_clear_margin_only_in_a_text_of_several_lines():
    from cuncapu.features import LINE_END_NONE_BIAS, PUNCTUATED_MIN_MARGIN
    r, seen = _fake_restorer(), []
    r.predict_labels = lambda sylls, _margin, _case, end: seen.append(end) or ([0] * len(sylls), [0] * len(sylls))
    r.restore("giới thiệu chung")
    r.restore("giới thiệu chung\nđây là một câu")
    r.restore("Giới thiệu chung\nđây là một câu.")
    assert seen == [0.0, LINE_END_NONE_BIAS, LINE_END_NONE_BIAS, LINE_END_NONE_BIAS + PUNCTUATED_MIN_MARGIN, LINE_END_NONE_BIAS]


def test_many_fillers_do_not_reach_the_model():
    import numpy as np
    from cuncapu.infer import Restorer
    r, seen = Restorer.__new__(Restorer), []

    def run(chunk):
        seen.append(list(chunk))
        punct = np.zeros((len(chunk), 6), np.float32)
        punct[-1, 2] = 1
        return punct, np.zeros((len(chunk), 5), np.float32)
    r._run = run
    p_ids, _ = r.predict_labels("ừ tôi ờ nghĩ ừm là được ờ".split())
    assert seen == ["ừ tôi nghĩ là được".split()] and p_ids == [0, 0, 0, 0, 0, 0, 1, 2]
    r.predict_labels("tôi ờ nghĩ ừm thế".split())  # ít hơn 3 tiếng đệm: model đọc nguyên dòng
    assert seen[-1] == "tôi ờ nghĩ ừm thế".split()
    assert len(r.predict_labels(["tôi", "ờ"] * 20_000)[0]) == 40_000


def test_code_blocks_and_subtitle_times_are_copied():
    code = "```sh\npip install cuncapu\n\n# xong\n```"
    r = _fake_restorer(punct=2)
    for join in (None, True, False):
        assert r.restore(f"chạy lệnh\n{code}\nrồi mở tệp", join_lines=join) == f"Chạy. Lệnh.\n{code}\nRồi. Mở. Tệp."
        srt = "1\r\n00:00:01,000 --> 00:00:03,000\r\nxin chào\r\n\r\n2\r\n00:00:04,000 --> 00:00:06,000\r\ntạm biệt"
        assert r.restore(srt, join_lines=join) == srt.replace("xin chào", "Xin. Chào.").replace("tạm biệt", "Tạm. Biệt.")


def test_soft_wrap_rules_that_need_no_model():
    import numpy as np
    from cuncapu.infer import _WRAP_SYLLABLES, Restorer
    r, runs = Restorer.__new__(Restorer), []

    def run(chunk):
        runs.append(len(chunk))
        return np.zeros((len(chunk), 6), np.float32) + np.array([9, 0, 0, 0, 0, 0], np.float32), None
    r._run = run
    wrapped = ["tôi đi học", "ở trường làng"]
    assert r._soft_wrapped(wrapped) and runs == [6]
    assert r._soft_wrapped(["- " + wrapped[0], wrapped[1]])  # một mục dài bị ngắt dòng
    assert r._soft_wrapped(wrapped * 6 + ["- rồi về nhà", "ăn cơm"])  # gạch đầu dòng ngẫu nhiên trong văn bản dài
    runs.clear()
    for lines in (["tôi đi học"], ["tôi đi học", "- ở trường làng"], ["Tôi đi học", "Ở trường làng"],
                  ["tôi đi học.", "ở trường làng"], ["quê hương là gì hở mẹ"] * 4, ["chú bé loắt choắt"] * 4,
                  ["từ " * (_WRAP_SYLLABLES + 1), "ở trường làng"], ["tôi đi học", "---"]):
        assert not r._soft_wrapped(lines), lines
    assert runs == []


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_a_wrapped_block_costs_one_model_call(monkeypatch):
    from cuncapu import Restorer, infer
    calls, encode = [], infer.encode_batch
    monkeypatch.setattr(infer, "encode_batch", lambda seqs, vocab: calls.append(1) or encode(seqs, vocab))
    text = "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi phía bắc"
    with Restorer(model_dir=PUBLIC / "models") as r:
        out = r.restore(text)
        assert len(calls) == 1 and out == r.restore(text, join_lines=True) and len(calls) == 2


@pytest.mark.skipif(not HAS_MODEL, reason="models/cun-capu.onnx not populated (release pending)")
def test_cli_hands_over_the_whole_text(tmp_path, capsys, monkeypatch):
    from cuncapu import Restorer, cli
    wrapped = "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi phía bắc"
    a, b = tmp_path / "a.txt", tmp_path / "b.txt"
    a.write_bytes((wrapped + "\n   \n\nxin chào\n").replace("\n", "\r\n").encode())
    b.write_text("hà nội là thủ đô của việt nam", encoding="utf-8")
    model = ["--model-dir", str(PUBLIC / "models"), "--threads", "1"]
    with Restorer(model_dir=PUBLIC / "models", threads=1) as r:
        assert cli.main([*model, str(a), str(b)]) == 0
        assert capsys.readouterr().out == r.restore(wrapped + "\n\n\nxin chào") + "\n" + r.restore(b.read_text("utf-8")) + "\n"
        assert cli.main([*model, "--no-join-lines", str(a)]) == 0
        assert capsys.readouterr().out == r.restore(wrapped + "\n\n\nxin chào", join_lines=False) + "\n"
    assert cli.main([*model, "--json", str(a)]) == 0
    assert [bool(line) for line in capsys.readouterr().out.split("\n")] == [True, True, False, False, True, False]
    assert cli.main([*model, str(a), str(tmp_path / "missing.txt")]) == 2 and not capsys.readouterr().out
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO(""))
    assert cli.main(model) == 0 and capsys.readouterr().out == ""


def test_cli_blocks_end_at_an_empty_line(monkeypatch):
    from cuncapu import cli
    monkeypatch.setattr(cli, "_BLOCK_CHARS", 10)
    lines = ["một hai ba", "bốn", "", "```", "mã dài dài", "", "```", "", "năm"]
    assert list(cli._blocks(lines)) == [lines[:3], lines[3:8], lines[8:]]
    assert [len(block) for block in cli._blocks(["x" * 9] * 14)] == [6, 6, 2]
    assert list(cli._blocks([])) == []
