#!/usr/bin/env python3
"""声明面唯一性守卫（change `harden-declaration-face-uniqueness`）。

两条不变量：

1. **候选宿主目录清单唯一权威** = `norms/agents-defaults.yaml` 的 `hosts` 段（`dirs` / `marker`）。
   代码面（`.py` / `.sh` / `.ts` / `.js` / `.mjs`）里出现的「`.opencode` + `.dsh` 成对清单」[必须]
   读该段或由其派生，或在白名单内（带 reason）。TS 侧 `cli/src/hosts.ts` 是 profile 权威，
   本守卫反向校验其 `hostDir` 与 defaults 一致。
2. **写点白名单化**：写 `aindops.yaml`（旧名 andops.yaml 兼容；含经 `declarationPath` 间接构造）的调用只允许在白名单内；
   新增写点 [必须] 登记 + reason。

用法：`python check_declaration_uniqueness.py`（rc=0 全绿；rc=1 有命中）。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULTS_REL = "norms/agents-defaults.yaml"
CODE_EXTS = (".py", ".sh", ".ts", ".js", ".mjs")
SKIP_PREFIXES = (
    "openspec/changes/",
    "dev-notes/",
    "node_modules/",
    "cli/dist/",
    ".dsh/",
    ".opencode/",
    ".agents/",
    "__pycache__/",
    ".git/",
)
# 允许保留清单字面的位置（带 reason；[禁止] 无 reason 放行）
LIST_ALLOW = {
    "norms/agents-defaults.yaml": "清单唯一权威",
    "skills/_shared/tests/check_declaration_uniqueness.py": "守卫自指（规则词表）",
    "skills/_shared/tests/test_declaration_uniqueness.py": "守卫测试夹具",
    "cli/src/hosts.ts": "TS 侧 profile 权威（由本守卫反向校验与 defaults 一致）",
}
# 允许整段放行的面（测试面可含字面夹具；语义由用例守护）
ALLOW_PREFIXES = {
    "skills/_shared/tests/": "测试面（夹具可含字面，语义由用例自重）",
    "cli/test/": "CLI 测试面（夹具可含字面）",
    "skills/aind-machine-provision/tests/": "机器域测试面（夹具可含字面）",
}
# 「已引用权威」标记：命中任一即视为派生而非内联副本
LIST_AUTHORITY_MARKERS = (
    "agents-defaults", "hosts 段", "hosts.dirs", "hosts:", "HOST_PROFILES", "hostDir",
    "回落内置兜底", "FALLBACK_DIRS",
)
# 写点白名单（带 reason）
WRITE_ALLOW = {
    "cli/src/opencode.ts": "声明面唯一写点（declarationPath → 计划写函数）",
    "skills/_shared/tests/test_declaration_uniqueness.py": "守卫测试夹具（写点形态样例，非真实写入）",
}
WRITE_CALL_RE = re.compile(r"writeFileSync\(|writeFile\(|copyFile\(|copyFileSync\(")
TARGET_HINT = ("aindops.yaml", "andops.yaml", "declarationPath", "plan.declaration")
WINDOW = 4


def _files() -> list[Path]:
    out = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in CODE_EXTS:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if any(rel.startswith(prefix) for prefix in SKIP_PREFIXES):
            continue
        out.append(path)
    return out


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _defaults_hosts() -> tuple[tuple[str, ...], str] | None:
    path = ROOT / DEFAULTS_REL
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    block = re.search(r"^hosts:\s*\n((?:[ \t]+.*\n)*)", text, re.M)
    if not block:
        return None
    dirs = re.search(r"^\s+dirs:\s*\[([^\]]*)\]", block.group(1), re.M)
    marker = re.search(r"^\s+marker:\s*[\"']?([^\"'\s#]+)", block.group(1), re.M)
    if not dirs or not marker:
        return None
    items = tuple(d.strip().strip("\"'") for d in dirs.group(1).split(",") if d.strip())
    if not items:
        return None
    return items, marker.group(1)


def _is_allowed(rel: str) -> bool:
    if rel in LIST_ALLOW:
        return True
    return any(rel.startswith(prefix) for prefix in ALLOW_PREFIXES)


def _code_lines(path: Path) -> list[tuple[int, str]]:
    """取代码行：剔除注释行与 Python 文档串（叙述性提及不参与内联清单判定），保留文件行号。"""
    text = path.read_text(encoding="utf-8", errors="ignore")
    ext = path.suffix
    out: list[tuple[int, str]] = []
    in_doc = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if ext == ".py":
            quotes = stripped.count('"""') + stripped.count("'''")
            if in_doc:
                if quotes:
                    in_doc = False
                continue
            if quotes and stripped.startswith(('"""', "'''")):
                if quotes == 1:
                    in_doc = True
                continue
            if quotes and not stripped.startswith(('"""', "'''")):
                # 行内赋值后的文档串：整行跳过（保守，不产假阳性）
                continue
            if stripped.startswith("#"):
                continue
        elif ext == ".sh":
            if stripped.startswith("#"):
                continue
        else:
            if stripped.startswith(("//", "/*", "*", "*/")):
                continue
        out.append((lineno, stripped))
    return out


def _has_bare(text: str, dir_name: str) -> bool:
    """候选目录名作为**独立目录**出现（`.opencode/skills` 这类路径不算）。"""
    return re.search(re.escape(dir_name) + r"(?![A-Za-z0-9_./-])", text) is not None


def _has_all_bare(text: str, dirs: tuple[str, ...]) -> bool:
    return all(_has_bare(text, d) for d in dirs)


def _looks_like_list_literal(line: str, dirs: tuple[str, ...]) -> bool:
    """是否形如「清单字面」（含 [ / ( / for-in / 行尾逗号的元组项）。"""
    text = line.strip()
    if not text or not any(d in text for d in dirs):
        return False
    if ("[" in text and "]" in text) or (text.count("(") >= 1 and text.count(")") >= 1):
        return True
    if text.rstrip().endswith(("(", "[", ",", ")", "]")):
        return True
    return "for " in text or " in " in text


def uniqueness_issues() -> list[str]:
    issues: list[str] = []
    config = _defaults_hosts()
    if config is None:
        return [f"{DEFAULTS_REL}：缺 hosts 段（dirs / marker）——候选清单唯一权威缺失"]
    dirs, _marker = config

    for path in _files():
        rel = _rel(path)
        if _is_allowed(rel):
            continue
        try:
            code_lines = _code_lines(path)
        except OSError:
            continue
        for index, (lineno, line) in enumerate(code_lines):
            if not _has_all_bare(line, dirs):
                continue
            # 候选一：同一行内成对 + 列表形态
            if _looks_like_list_literal(line, dirs) \
                    and not any(marker in line for marker in LIST_AUTHORITY_MARKERS):
                issues.append(
                    f"{rel}:{lineno}：内联候选清单副本（{' / '.join(dirs)}），"
                    f"[必须] 读 {DEFAULTS_REL} 的 hosts 段或由其派生（否则登记 LIST_ALLOW + reason）")
                break
            # 候选二：跨行元组 / 列表（开括号行 + 后续 3 行）
            if line.rstrip().endswith(("(", "[")):
                window = "\n".join(item for _n, item in code_lines[index:index + WINDOW])
                if _has_all_bare(window, dirs) and not any(
                        marker in window for marker in LIST_AUTHORITY_MARKERS):
                    issues.append(
                        f"{rel}:{lineno}：跨行内联候选清单副本（{' / '.join(dirs)}），"
                        f"[必须] 读 {DEFAULTS_REL} 的 hosts 段或由其派生")
                    break


    ts = ROOT / "cli" / "src" / "hosts.ts"
    if ts.is_file():
        host_dirs = sorted(set(re.findall(r'hostDir:\s*"([^"]+)"', ts.read_text(encoding="utf-8"))))
        expected = sorted(set(dirs))
        if host_dirs != expected:
            issues.append(
                f"{_rel(ts)}：HOST_PROFILES 的 hostDir（{host_dirs}）与 {DEFAULTS_REL} hosts.dirs"
                f"（{expected}）不一致（漂移即分裂风险）")
    return issues


def write_point_issues() -> list[str]:
    issues: list[str] = []
    for path in _files():
        rel = _rel(path)
        if rel in WRITE_ALLOW or any(rel.startswith(prefix) for prefix in ALLOW_PREFIXES):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for index, line in enumerate(lines):
            if not WRITE_CALL_RE.search(line):
                continue
            window = "\n".join(lines[max(0, index - 2):index + 3])
            if not any(hint in window for hint in TARGET_HINT):
                continue
            issues.append(
                f"{rel}:{index + 1}：`aindops.yaml` 写点未白名单化，"
                "[必须] 收口到唯一写点或登记 WRITE_ALLOW + reason")
            break
    return issues


def main() -> int:
    tag = "[declaration-uniqueness]"
    list_issues = uniqueness_issues()
    write_issues = write_point_issues()
    for issue in list_issues:
        print(f"{tag} 清单权威：{issue}")
    for issue in write_issues:
        print(f"{tag} 写点：{issue}")
    total = len(list_issues) + len(write_issues)
    print(f"{tag} 守卫：{total} 处命中（清单权威 {len(list_issues)} / 写点 {len(write_issues)}）")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
