"""check_bom_free 单测：受管面 BOM 守卫双向可证伪。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_bom_free  # noqa: E402

BOM = b"\xef\xbb\xbf"


def test_bom_in_managed_face_is_red(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "bad.md").write_bytes(BOM + "内容\n".encode("utf-8"))
    findings, rc = check_bom_free.check(tmp_path)
    assert rc == 1
    assert findings == ["docs/bad.md"]


def test_clean_tree_is_green(tmp_path):
    (tmp_path / "norms").mkdir()
    (tmp_path / "norms" / "ok.md").write_text("内容\n", encoding="utf-8")
    findings, rc = check_bom_free.check(tmp_path)
    assert findings == []
    assert rc == 0


def test_unmanaged_face_is_ignored(tmp_path):
    (tmp_path / "dev-notes").mkdir()
    (tmp_path / "dev-notes" / "frozen.md").write_bytes(BOM + "证据\n".encode("utf-8"))
    findings, rc = check_bom_free.check(tmp_path)
    assert findings == []
    assert rc == 0
