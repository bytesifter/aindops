"""check_contracts 单测：契约文件头 / 元数据 / 链接正反例。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "tests"))

import check_contracts  # noqa: E402

CHECK = ROOT / "skills" / "_shared" / "tests" / "check_contracts.py"

VALID = """# 契约示例

## 一、正文

正文。

**最后更新**：2026-11-13
**版本**：2.0
"""


def test_valid_contract_passes(tmp_path):
    path = tmp_path / "contract.md"
    path.write_text(VALID, encoding="utf-8")
    assert check_contracts.check_contract_file(path, True) == []


def test_missing_header_rejected(tmp_path):
    path = tmp_path / "contract.md"
    path.write_text("## 无标题\n\n正文\n", encoding="utf-8")
    findings = check_contracts.check_contract_file(path, True)
    assert any("缺 `# ` 标题" in item for item in findings)


def test_missing_metadata_rejected(tmp_path):
    path = tmp_path / "contract.md"
    path.write_text("# 契约\n\n## 正文\n", encoding="utf-8")
    findings = check_contracts.check_contract_file(path, True)
    assert any("最后更新" in item for item in findings)
    assert any("版本" in item for item in findings)


def test_broken_link_rejected(tmp_path):
    path = tmp_path / "contract.md"
    path.write_text(VALID + "\n[missing](./missing.md)\n", encoding="utf-8")
    findings = check_contracts.check_contract_file(path, True)
    assert any("链接不可达" in item for item in findings)


def test_repo_contracts_pass():
    result = subprocess.run(
        [sys.executable, str(CHECK), str(ROOT)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "OK" in result.stdout
