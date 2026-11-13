"""check_docs 单测：地图 / 元数据 / 链接 / 旧 taxonomy。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "tests"))

import check_docs  # noqa: E402

CHECK = ROOT / "skills" / "_shared" / "tests" / "check_docs.py"

README = """# 文档地图

| **charter** | x |
| **architecture** | x |
| **technical** | x |
| **guide** | x |
| **reference** | x |
| **getting-started** | x |

**最后更新**：2026-11-13
**版本**：2.0
"""


def make_docs(tmp_path: Path, readme: str = README) -> Path:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "README.md").write_text(readme, encoding="utf-8")
    return docs


def test_repo_docs_pass():
    result = subprocess.run(
        [sys.executable, str(CHECK), str(ROOT)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "OK" in result.stdout


def test_missing_type_flagged(tmp_path):
    docs = make_docs(tmp_path, README.replace("| **reference** | x |\n", ""))
    findings, rc = check_docs.check(tmp_path)
    assert rc == 1
    assert any("reference" in item for item in findings)


def test_legacy_flagged(tmp_path):
    docs = make_docs(tmp_path, README + "\n旧：business.md\n")
    findings, rc = check_docs.check(tmp_path)
    assert rc == 1
    assert any("旧 taxonomy" in item for item in findings)


def test_broken_link_flagged(tmp_path):
    docs = make_docs(tmp_path)
    (docs / "page.md").write_text(
        "# 页\n\n[missing](./missing.md)\n\n**最后更新**：2026-11-13\n**版本**：2.0\n",
        encoding="utf-8",
    )
    findings, rc = check_docs.check(tmp_path)
    assert rc == 1
    assert any("链接不可达" in item for item in findings)
