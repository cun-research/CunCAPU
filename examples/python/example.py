"""pip install cuncapu-*.whl (release file), then: python example.py"""
from cuncapu import Restorer

with Restorer() as r:
    print(r.restore("xin chào hôm nay bạn thế nào"))
    print(r.restore("hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi"))
    print(r.restore_batch(["học sinh đi học", "bảo hiểm y tế hộ gia đình"]))
    print(r.tag("hà nội là thủ đô"))
    print(r.model_info()["bytes"], "bytes")
