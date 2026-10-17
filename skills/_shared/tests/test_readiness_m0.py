#!/usr/bin/env python3
"""就绪面（M0）判据与位置态：以临时 fixture 仓库驱动 `check.sh --json`。

对应变更 `openspec/changes/align-readiness-with-entry-local-model`（决策 1 / 2）：

- 入口产出**合法 JSON** 且退出 0 → M0 **PASS**（环境就绪）
- 入口产出**合法 JSON** 但退出非 0 → M0 **FAIL**（环境未就绪）
- 入口**未产出 JSON**（加载期错误）→ M0 **SKIP**（位置态 / 无运行时）+ 原因 + 引导
- 位置态**不外溢**：入口 `--help` 正常而 `check --json` 无 JSON → 项目实现面 PASS、机器面 SKIP
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
CHECK = REPO / "skills" / "and-env-ready" / "scripts" / "checks" / "check.sh"


def _posix_shell() -> str | None:
    """找一个真正可用的 POSIX shell。

    优先 PATH 的 bash / sh；Windows 上 PATH 里的 `bash` 常是 WSL 占位（无发行版即失败），
    故追加 Git for Windows 自带 bash 作为兜底，并以探针实测可用性。
    """
    cands: list[str] = []
    for name in ("bash", "sh"):
        p = shutil.which(name)
        if p:
            cands.append(p)
    git = shutil.which("git")
    if git:
        base = Path(git).resolve().parent.parent
        cands += [str(base / "bin" / "bash.exe"), str(base / "usr" / "bin" / "bash.exe")]
    seen: set[str] = set()
    for c in cands:
        if c in seen:
            continue
        seen.add(c)
        try:
            r = subprocess.run([c, "-c", "echo __ok__"], capture_output=True, timeout=60)
        except Exception:
            continue
        out = r.stdout.decode("utf-8", errors="replace")
        if r.returncode == 0 and "__ok__" in out:
            return c
    return None


SHELL = _posix_shell()
pytestmark = pytest.mark.skipif(SHELL is None, reason="需要可用的 POSIX shell（bash）")

# 入口产出合法 JSON 且退出 0（环境就绪）
ENTRY_ENV_READY = """#!/usr/bin/env bash
case " $* " in
  *" --help "*) echo "build up check smoke recycle"; exit 0 ;;
esac
printf '{"overall":"PASS","node":"127.0.0.1","layers":{"reach":[],"app":[]}}\\n'
exit 0
"""

# 入口产出合法 JSON 但整体非 0（环境未就绪：应用层失败）
ENTRY_ENV_NOT_READY = """#!/usr/bin/env bash
case " $* " in
  *" --help "*) echo "build up check smoke recycle"; exit 0 ;;
esac
printf '{"overall":"FAIL","node":"127.0.0.1","layers":{"reach":[],"app":[]}}\\n'
exit 1
"""

# 入口在加载配置期即失败：无 JSON，stderr 为凭据 / 工具链类错误（位置态）
ENTRY_NO_JSON = """#!/usr/bin/env bash
case " $* " in
  *" --help "*) echo "build up check smoke recycle"; exit 0 ;;
esac
echo "需要 age 解密 deploy/envs/m1.secrets.env.age" >&2
exit 1
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _make_repo(root: Path, entry: str) -> Path:
    _write(root / ".opencode" / "andops.yaml", 'env: "auto"\n')
    _write(root / ".opencode" / "machines" / "active", "m1\n")
    _write(root / ".opencode" / "machines" / "m1.env", "HOST=127.0.0.1\n")
    _write(root / "deploy" / "deploy.sh", entry)
    return root


def _run(root: Path) -> dict:
    assert SHELL is not None
    env = dict(os.environ)
    env["PATH"] = str(Path(SHELL).resolve().parent) + os.pathsep + env.get("PATH", "")
    proc = subprocess.run(
        [SHELL, str(CHECK).replace("\\", "/"), "--repo", str(root).replace("\\", "/"), "--json"],
        capture_output=True,
        env=env,
        timeout=180,
    )
    # 不用 text 模式：Git Bash / MSYS 可能向 stderr 写入非 UTF-8 字节
    out = proc.stdout.decode("utf-8", errors="replace")
    err = proc.stderr.decode("utf-8", errors="replace")
    assert out.strip(), f"check.sh 无输出\nSTDERR:\n{err}"
    try:
        return json.loads(out)
    except json.JSONDecodeError as exc:  # pragma: no cover - 诊断用
        raise AssertionError(f"check.sh 输出非合法 JSON：{exc}\nSTDOUT:\n{out}\nSTDERR:\n{err}")


def _surface(data: dict, sid: str) -> dict:
    for s in data["surfaces"]:
        if s["id"] == sid:
            return s
    raise AssertionError(f"缺少面项 {sid}: {[s['id'] for s in data['surfaces']]}")


def test_m0_pass_when_entry_env_ready():
    with tempfile.TemporaryDirectory() as d:
        m0 = _surface(_run(_make_repo(Path(d), ENTRY_ENV_READY)), "M0")
        assert m0["status"] == "PASS", m0
        assert "环境就绪" in m0["detail"], m0


def test_m0_fail_when_entry_env_not_ready():
    with tempfile.TemporaryDirectory() as d:
        m0 = _surface(_run(_make_repo(Path(d), ENTRY_ENV_NOT_READY)), "M0")
        assert m0["status"] == "FAIL", m0
        assert "环境未就绪" in m0["detail"], m0


def test_m0_skip_when_entry_no_json_position_state():
    with tempfile.TemporaryDirectory() as d:
        m0 = _surface(_run(_make_repo(Path(d), ENTRY_NO_JSON)), "M0")
        assert m0["status"] == "SKIP", m0
        assert "age" in m0["detail"], m0
        assert "目标机" in m0["detail"], m0


def test_position_state_does_not_leak_to_impl_face():
    with tempfile.TemporaryDirectory() as d:
        data = _run(_make_repo(Path(d), ENTRY_NO_JSON))
        assert _surface(data, "I0")["status"] == "PASS", data
        assert _surface(data, "M0")["status"] == "SKIP", data
