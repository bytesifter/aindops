"""环境盘点单源契约：worktree-audit 唯一能力 + tidy/discard 消费。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AUDIT = ROOT / "skills" / "aind-worktree-audit" / "SKILL.md"
TIDY = ROOT / "skills" / "aind-env-tidy" / "SKILL.md"
DISCARD = ROOT / "skills" / "aind-feature-discard" / "SKILL.md"


def test_worktree_audit_is_environment_inventory():
    text = AUDIT.read_text(encoding="utf-8")
    assert "环境盘点" in text
    assert "残留" in text and "ns" in text
    assert "inventory" in text


def test_tidy_delegates_inventory():
    text = TIDY.read_text(encoding="utf-8")
    assert "委托 `aind-worktree-audit`" in text
    assert "inventory_source" in text  # 实态口径：复用 / 自跑并记因（change closeout-residue-surface 6.1） in text


def test_discard_consumes_inventory_report():
    text = DISCARD.read_text(encoding="utf-8")
    assert "环境盘点报告" in text
    assert "aind-worktree-audit" in text
