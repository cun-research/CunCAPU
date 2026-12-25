"""The installed package: `pip install .`, then `pytest tests`. The rules have tests of their own: `cargo test` in rust/."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from cuncapu import CASE_LABELS, PUNCT_LABELS, Restorer, __version__, restore

PUBLIC = Path(__file__).resolve().parent.parent
GOLDEN = json.loads((PUBLIC / "tests" / "golden.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def r():
    with Restorer(model_dir=PUBLIC / "models") as x:
        yield x


def words(text):
    return [w.strip(".,:?!").lower() for w in text.split()]


def test_golden_vectors(r):
    for case in GOLDEN:
        assert [vars(t) for t in r.tag(case["text"])] == case["tags"], case["text"]
        assert r.restore(case["text"]) == case["restored"], case["text"]


@pytest.mark.parametrize("name", ["cun-capu.onnx", "cun-capu-lite.onnx", "cun-capu-max.onnx"])
def test_every_model(name):
    with Restorer(model_path=PUBLIC / "models" / name) as x:
        assert x.restore("hà nội là thủ đô của việt nam") == "Hà Nội là thủ đô của Việt Nam."
        info = x.model_info()
        assert info["bytes"] > 0 and len(info["sha256"]) == 64 and info["punct_labels"] == PUNCT_LABELS


def test_only_marks_and_case_change(r):
    for text in ("", "   ", "... — ..."):
        assert r.restore(text) == text
    text = ("bạn có biết tại sao bầu trời có màu xanh khi trời nắng không " * 60).strip()  # several windows
    assert words(r.restore(text)) == words(text)
    text = ("xem thêm tại https://example.com/a?x=1 và gửi về hotro@example.com\nchạy `npm install` với "
            'tệp {"name": "cun-capu"} giá 150.000 đồng hạn 12/03/2026')
    out = r.restore(text)
    for piece in ("https://example.com/a?x=1", "hotro@example.com", "`npm install`", '{"name": "cun-capu"}', "150.000", "12/03/2026", "\n"):
        assert piece in out


def test_modes(r):
    assert r.restore("Hà Nội Là Thủ Đô", mode="preserve").startswith("Hà Nội Là Thủ Đô")
    piece = r.restore("hôm qua chúng tôi đi học sau đó cả nhóm đi ăn phở", mode="stream")
    assert piece[0].islower() and piece[-1] == "ở"
    with pytest.raises(ValueError):
        r.restore("xin chào", mode="x")


def test_line_breaks(r):
    wrapped = "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi phía bắc"
    out = r.restore(wrapped)
    assert "thêm\nnhiều" in out  # the sentence runs on
    assert r.restore(wrapped, join_lines=False) != out
    assert "\n\n" in r.restore("xin chào các bạn\n\nhôm nay trời đẹp")


def test_batch_and_threads_give_the_same(r):
    texts = [case["text"] for case in GOLDEN] * 5
    one = [r.restore(t) for t in texts]
    assert Restorer(model_dir=PUBLIC / "models", threads=4).restore_batch(texts) == r.restore_batch(texts) == one
    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(r.restore, texts)) == one


def test_tag(r):
    tags = r.tag("hà nội là thủ đô")
    assert [t.syllable for t in tags] == ["hà", "nội", "là", "thủ", "đô"]
    assert all(t.punct in PUNCT_LABELS and t.case in CASE_LABELS for t in tags)


def test_errors(tmp_path):
    with pytest.raises(FileNotFoundError):  # never another model than the one asked for
        Restorer(model_path=tmp_path / "nope.onnx")
    closed = Restorer(model_dir=PUBLIC / "models")
    closed.close()
    with pytest.raises(ValueError):
        closed.restore("a")


def test_command_line(r, tmp_path):
    text = "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới\n\nxin chào"
    file = tmp_path / "a.txt"
    file.write_bytes(text.replace("\n", "\r\n").encode())
    def run(*args):
        return subprocess.run([sys.executable, "-m", "cuncapu", *args], capture_output=True, encoding="utf-8")
    assert run(str(file)).stdout == r.restore(text) + "\n"
    assert run("--no-join-lines", str(file)).stdout == r.restore(text, join_lines=False) + "\n"
    assert [bool(x) for x in run("--json", str(file)).stdout.split("\n")] == [True, True, False, True, False]
    assert run("--version").stdout == f"cuncapu {__version__}\n"
    assert run(str(file), str(tmp_path / "missing.txt")).returncode == 2


def test_package_finds_its_own_model():
    assert restore("hà nội là thủ đô của việt nam") == "Hà Nội là thủ đô của Việt Nam."
