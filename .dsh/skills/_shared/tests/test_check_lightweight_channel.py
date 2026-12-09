"""check_lightweight_channel.py 契约测试（change define-openspec-admission-criteria）。"""
import json
import subprocess
import sys
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check_lightweight_channel.py"

ADMISSION_YAML = """admission:
  lightweight:
    paths:
      - "docs/"
      - "articles/"
      - "dev-notes/"
    exclude:
      - "dev-notes/issues.md"
      - "dev-notes/backlog.md"
      - "dev-notes/milestones.md"
      - "dev-notes/tasks.md"
      - "dev-notes/ledger/"
    max_files: 3
    max_changed_lines: 60
    trailer: "Lightweight-Channel"
"""


def _git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def _repo(tmp_path, files, *, trailer="Lightweight-Channel: 措辞修订"):
    """建基线提交（含 admission 取值面），再提交被测改动，使 HEAD 只含被测文件。"""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "tester")
    (tmp_path / "norms").mkdir(parents=True, exist_ok=True)
    (tmp_path / "norms" / "agents-defaults.yaml").write_text(ADMISSION_YAML, encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "chore: baseline")

    for rel, content in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    _git(tmp_path, "add", "-A")
    message = "docs: 小改"
    if trailer is not None:
        message += "\n\n" + trailer
    _git(tmp_path, "commit", "-q", "-m", message)
    return tmp_path


def _run(root, *extra):
    return subprocess.run(
        [sys.executable, str(CHECK), "--root", str(root), *extra],
        capture_output=True, text=True, encoding="utf-8",
    )


def _lines(n):
    return "".join(f"line {i}\n" for i in range(n))


def test_compliant(tmp_path):
    """① 合规提交（trailer + 白名单 + 阈值内）-> rc=0。"""
    root = _repo(tmp_path, {"docs/guide.md": _lines(5)})
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is True
    assert data["trailer"] == "措辞修订"
    assert data["files"] == 1
    assert proc.returncode == 0


def test_missing_trailer(tmp_path):
    """② 缺 trailer -> rc=1。"""
    root = _repo(tmp_path, {"docs/guide.md": _lines(1)}, trailer=None)
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("trailer" in item.lower() for item in data["findings"])
    assert proc.returncode == 1


def test_empty_reason(tmp_path):
    """③ trailer 理由为空 -> rc=1。"""
    root = _repo(tmp_path, {"docs/guide.md": _lines(1)}, trailer="Lightweight-Channel:")
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert proc.returncode == 1


def test_outside_whitelist(tmp_path):
    """④ 触碰路径越白名单 -> rc=1。"""
    root = _repo(tmp_path, {"norms/core/AGENTS-test.md": "x\n"})
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("白名单" in item for item in data["findings"])
    assert proc.returncode == 1


def test_excluded_path(tmp_path):
    """⑤ 触碰排除面（台账）-> rc=1。"""
    root = _repo(tmp_path, {"dev-notes/issues.md": "x\n"})
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("排除" in item for item in data["findings"])
    assert proc.returncode == 1


def test_too_many_files(tmp_path):
    """⑥ 文件数超阈值 -> rc=1。"""
    root = _repo(tmp_path, {f"docs/f{i}.md": "x\n" for i in range(4)})
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("文件数" in item for item in data["findings"])
    assert proc.returncode == 1


def test_too_many_lines(tmp_path):
    """⑦ 行数超阈值 -> rc=1。"""
    root = _repo(tmp_path, {"docs/big.md": _lines(61)})
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("行数" in item for item in data["findings"])
    assert proc.returncode == 1


def test_behavior_contract_touch(tmp_path):
    """⑧ 含行为契约面（skills/**/SKILL.md）-> rc=1。"""
    root = _repo(tmp_path, {"skills/aind-x/SKILL.md": "x\n"})
    proc = _run(root)
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("行为契约" in item for item in data["findings"])
    assert proc.returncode == 1


def test_boundary_errors(tmp_path):
    """边界：空 commit / 非 git / admission 缺失 -> 明确 JSON + rc=2。"""
    empty = _run(tmp_path, "--commit", "")
    assert empty.returncode == 2
    assert json.loads(empty.stdout)["error"]

    plain = _run(tmp_path)
    assert plain.returncode == 2
    assert json.loads(plain.stdout)["error"]

    (tmp_path / "norms").mkdir(parents=True, exist_ok=True)
    (tmp_path / "norms" / "agents-defaults.yaml").write_text("toolchain: {}\n", encoding="utf-8")
    missing = _run(tmp_path)
    assert missing.returncode == 2
    assert "admission" in json.loads(missing.stdout)["error"]
