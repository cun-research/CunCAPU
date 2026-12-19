"""Verified example: Python + ONNX Runtime via the optional wrapper."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from cuncapu import Restorer

r = Restorer()  # finds models/cun-capu.onnx in this repo / bundled wheel copy
print(r.restore("xin chào hôm nay bạn thế nào"))
print(r.restore("hà nội là thủ đô của việt nam"))
print(r.tag("bạn có khỏe không hôm nay"))
print(r.restore_batch(["học sinh đi học", "bảo hiểm y tế hộ gia đình"]))
print(r.model_info()["bytes"], "bytes")
r.close()
