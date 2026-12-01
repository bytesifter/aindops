"""声明面根探测（唯一原语）：以 marker（缺省 `aindops.yaml`，旧名 `andops.yaml` 兼容识别）为标记，候选宿主目录由
`norms/agents-defaults.yaml` 的 `hosts` 段给（唯一权威；本文件与 `declaration_root.sh` 读同一段）。

规则正文（唯一权威）：`skills/_shared/references/base-definition.md` §六。
- 命中一个 → 该目录即声明面根；
- 命中两个 → 声明面分裂（fail-closed，本工具不自动删，但 [必须] 给出处置三要素）；
- 都不命中 → 未安装（调用方按「未安装」处置）。

缺失 defaults 段或解析失败 → 回落内置兜底同值（`.opencode` / `.dsh` + `aindops.yaml`）并 stderr 记因，
[禁止] 静默采用其它值。旧名 `andops.yaml` 兼容识别（产品更名过渡期），命中时 stderr 记因。

退出码（CLI）：0 命中；2 分裂；1 未安装。
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repo_root  # noqa: E402  （共享原语：仓库根解析，判据来源 F-173）

DEFAULTS_REL = Path("norms") / "agents-defaults.yaml"
FALLBACK_DIRS = (".opencode", ".dsh")
FALLBACK_MARKER = "aindops.yaml"
LEGACY_MARKER = "andops.yaml"


def _repo_root() -> Path:
    """默认值文件的读取根：仓库根优先（`repo_root.resolve`），失败回模块位置兜底。

    本文件位于 `<repo>/skills/_shared/`；分发副本在 `<repo>/.dsh/skills/_shared/`——
    后者按模块位置推根会解析到 `.dsh/`、读不到 `norms/agents-defaults.yaml`（F-173 缺陷）。
    """
    return repo_root.resolve(Path(__file__)) or Path(__file__).resolve().parents[2]


def _hosts_config() -> tuple[tuple[str, ...], str]:
    """读 defaults `hosts` 段（dirs / marker）；不可得即回落兜底并记因。"""
    path = _repo_root() / DEFAULTS_REL
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        print(f"[declaration-root] 未读到 {DEFAULTS_REL}，回落内置兜底清单", file=sys.stderr)
        return FALLBACK_DIRS, FALLBACK_MARKER
    block = re.search(r"^hosts:\s*\n((?:[ \t]+.*\n)*)", text, re.M)
    if not block:
        print(f"[declaration-root] {DEFAULTS_REL} 缺 hosts 段，回落内置兜底清单", file=sys.stderr)
        return FALLBACK_DIRS, FALLBACK_MARKER
    body = block.group(1)
    dirs = re.search(r"^\s+dirs:\s*\[([^\]]*)\]", body, re.M)
    marker = re.search(r"^\s+marker:\s*[\"']?([^\"'\s#]+)", body, re.M)
    if not dirs or not marker:
        print(f"[declaration-root] {DEFAULTS_REL} hosts 段缺 dirs / marker，回落内置兜底清单", file=sys.stderr)
        return FALLBACK_DIRS, FALLBACK_MARKER
    items = tuple(d.strip().strip("\"'") for d in dirs.group(1).split(",") if d.strip())
    if not items:
        print(f"[declaration-root] {DEFAULTS_REL} hosts.dirs 为空，回落内置兜底清单", file=sys.stderr)
        return FALLBACK_DIRS, FALLBACK_MARKER
    return items, marker.group(1)


HOST_DIRS, MARKER = _hosts_config()


def detect(project_dir: str | Path) -> tuple[str | None, str]:
    """返回 `(宿主目录名, 状态)`；状态 ∈ `ok` / `split:<目录清单>` / `missing`。"""
    root = Path(project_dir)
    hits = [d for d in HOST_DIRS if (root / d / MARKER).is_file()]
    if not hits:
        legacy = [d for d in HOST_DIRS if (root / d / LEGACY_MARKER).is_file()]
        if legacy:
            print(
                "[declaration-root] 旧名 andops.yaml 兼容识别（已更名 aindops.yaml；aind update 将写新名）",
                file=sys.stderr,
            )
            hits = legacy
    if len(hits) == 1:
        return hits[0], "ok"
    if len(hits) > 1:
        return None, "split:" + ",".join(hits)
    return None, "missing"


def _face_facts(project: Path, host: str) -> str:
    """单面事实：marker / machines 是否非空 / manifest 是否在（处置依据）。"""
    machines = project / host / "machines"
    nonempty = machines.is_dir() and any(machines.iterdir())
    manifest = (project / host / ".andops-manifest.json").is_file()
    mtime = ""
    marker_path = project / host / MARKER
    try:
        mtime = f"，mtime={int(marker_path.stat().st_mtime)}"
    except OSError:
        pass
    return (f"{host}/{MARKER}（machines {'非空' if nonempty else '缺失/空'}，"
            f"manifest {'在' if manifest else '缺'}{mtime}）")


def split_disposal(project: Path, dirs: list[str]) -> str:
    """分裂处置三要素：保留哪一份 / 依据 / 删除命令（[禁止] 自动执行）。"""
    facts = {d: _face_facts(project, d) for d in dirs}
    def score(host: str) -> tuple[int, int]:
        machines = project / host / "machines"
        nonempty = 1 if (machines.is_dir() and any(machines.iterdir())) else 0
        manifest = 1 if (project / host / ".andops-manifest.json").is_file() else 0
        try:
            mtime = int((project / host / MARKER).stat().st_mtime)
        except OSError:
            mtime = 0
        return (nonempty + manifest, mtime)

    keep = max(dirs, key=score)
    drop = [d for d in dirs if d != keep]
    basis = "；".join(facts[d] for d in dirs)
    advice = "；".join(f"rm -rf {d}/" for d in drop)
    return (
        f"建议保留 {keep}/{MARKER}（判据：machines 非空 + manifest 在位优先，其次 marker 较新）。"
        f"依据：{basis}。处置：删除多余面 {advice}（[禁止] 本工具自动执行，须由人确认后手工删除）"
    )


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("用法：declaration_root.py <project_dir>", file=sys.stderr)
        return 2
    project = Path(argv[1])
    host, status = detect(project)
    if status == "ok":
        print(host)
        return 0
    if status.startswith("split:"):
        dirs = status.split(":", 1)[1].split(",")
        print(
            f"声明面分裂：{argv[1]} 下同时存在 {' / '.join(d + '/' + MARKER for d in dirs)}。"
            + split_disposal(project, dirs),
            file=sys.stderr,
        )
        return 2
    print(f"未安装：{argv[1]} 下没有 {' 或 '.join(d + '/' + MARKER for d in HOST_DIRS)}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
