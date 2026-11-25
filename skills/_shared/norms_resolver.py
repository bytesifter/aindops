#!/usr/bin/env python3
"""norms_resolver —— 规范远引解析器（fail-closed，纯标准库）

解析 skill / 守卫引用的规范路径（形如 `AGENTS-test.md` 或 `AGENTS-test.md#§三`）到
物理文件，解析顺序（设计依据：openspec change `align-skill-norm-pointer` design D1）：

  1. 项目本地 `norms/<file>`（andops 仓自身 / 持有 norms 的项目）
  2. 项目根 `AGENTS.md` 的 `<!-- andops:pointer -->` 指针 → 目标仓库根 → 其 `norms/<file>`
     （单源远引：目标项目持指针不复制，指针由 `and init` 生成，见 cli/src/agents.ts）
  3. 均不可达 → NormUnreachableError（fail-closed）——[禁止] 静默降级或以旧文兜底：
     指针断链时停下报错比按旧规则继续更诚实，由守卫（check_norms 指针链健康检查）提前暴露。

锚验证（verify_anchor）：`#§三` / `#§1.2` 后缀在文件解析成功后校验锚指向的标题存在
（§三 → 中文序号标题「三、」；§1.2 → 「### 1.2」数字标题），锚不存在属 fail-closed。

用法:
    python3 norms_resolver.py <norm_ref> [--root <项目根>] [--no-anchor]
    # stdout 输出解析到的规范文件绝对路径；锚存在时另起一行输出 `anchor OK`。
    # 失败 stderr 输出中文原因并 exit 1（fail-closed，无降级路径）。

库用法:
    from norms_resolver import resolve, verify_anchor, NormUnreachableError
    path = resolve(Path("D:/code/myagent"), "AGENTS-test.md#§三")
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# 指针标记：与 cli/src/agents.ts 的 POINTER_MARKER 保持一致（跨语言无法 import，
# 消费侧副本；该字符串的唯一权威在 CLI 生成侧，改动须两侧同步）。
POINTER_MARKER = "<!-- andops:pointer -->"

# 锚引用：§1 / §1.2 / §三 / §三.2（与 check_norms.py RE_ANCHOR 同口径）
RE_ANCHOR = re.compile(
    r"^§\s*([0-9]+(?:\.[0-9]+)*|[一二三四五六七八九十]+(?:\.[0-9]+)*)$"
)
CN_DIGITS = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
             "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}
RE_MD_HEADING = re.compile(r"^#{1,6}\s+")


class NormUnreachableError(LookupError):
    """规范引用经全解析链仍不可达（fail-closed 信号）。"""


class AnchorNotFoundError(LookupError):
    """规范文件可达，但引用的 §锚 在其中不存在（指针链健康的锚级失败）。"""


@dataclass(frozen=True)
class NormRef:
    """解析后的引用：文件名与可选锚。"""

    file: str
    anchor: str | None

    @property
    def has_anchor(self) -> bool:
        return self.anchor is not None


def _find_norm(norms_root: Path, filename: str) -> Path | None:
    """在 `norms/` 下找规范文件：先顶层，再按层子目录（core / flow / defaults）。

    归属层目录（`norms/core` / `norms/flow` / `norms/defaults`）是四层模型的物理落点，
    skill / 守卫的远引仍按文件名消费（`AGENTS-test.md`），由本函数解析到实际落点。
    """
    direct = norms_root / filename
    if direct.is_file():
        return direct
    for layer in ("core", "flow", "defaults"):
        candidate = norms_root / layer / filename
        if candidate.is_file():
            return candidate
    for candidate in sorted(norms_root.glob("**/" + filename)):
        if candidate.is_file() and "business" not in candidate.parts:
            return candidate
    return None


def parse_norm_ref(norm_ref: str) -> NormRef:
    """拆分 `AGENTS-x.md#§y` 为文件名与锚；[禁止] 路径穿越（文件名仅取末段）。"""
    if "#" in norm_ref:
        file, anchor = norm_ref.split("#", 1)
    else:
        file, anchor = norm_ref, None
    # 防路径穿越：引用按约定是 norms 下的文件名（不带目录），出现分隔符只保留末段
    file = Path(file).name
    return NormRef(file=file, anchor=anchor)


def _pointer_target_root(project_root: Path) -> Path | None:
    """读项目根 AGENTS.md 的 andops:pointer，返回目标仓库根；无指针返回 None。"""
    agents_md = project_root / "AGENTS.md"
    if not agents_md.is_file():
        return None
    try:
        lines = agents_md.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise NormUnreachableError(
            f"项目根 AGENTS.md 不可读：{agents_md}（{exc}）"
        ) from exc
    seen_marker = False
    for line in lines:
        if line.strip() == POINTER_MARKER:
            seen_marker = True
            continue
        if not seen_marker:
            continue
        # marker 之后第一行「路径形式且以 AGENTS.md 结尾」即目标指针（与 cli 生成模板一致）
        candidate = line.strip()
        if candidate.endswith("AGENTS.md") and not candidate.startswith("#"):
            target = Path(candidate)
            return target.parent if target.is_absolute() else (project_root / target).parent
    return None


def resolve(project_root: Path, norm_ref: str) -> Path:
    """解析规范引用到物理文件路径；不可达抛 NormUnreachableError。

    Args:
        project_root: 项目根（含 norms/ 或 AGENTS.md 指针的目录）。
        norm_ref: 形如 `AGENTS-test.md` 或 `AGENTS-test.md#§三` 的引用。

    Returns:
        规范文件的绝对路径。

    Raises:
        NormUnreachableError: 本地 norms 与指针两步均不可达。
    """
    ref = parse_norm_ref(norm_ref)
    project_root = project_root.resolve()
    tried: list[str] = []

    # 步骤 1：项目本地 norms/（按层子目录解析）
    local = _find_norm(project_root / "norms", ref.file)
    tried.append(str(project_root / "norms" / ref.file))
    if local is not None:
        return local

    # 步骤 2：AGENTS.md 指针 → 目标仓库根 norms/
    target_root = _pointer_target_root(project_root)
    if target_root is not None:
        remote = _find_norm(target_root / "norms", ref.file)
        tried.append(str(target_root / "norms" / ref.file))
        if remote is not None:
            return remote

    raise NormUnreachableError(
        f"规范引用不可达（fail-closed）：`{norm_ref}`；解析链已试：{ ' -> '.join(tried) }；"
        f"项目根：{project_root}"
    )


def verify_anchor(norm_path: Path, anchor: str) -> bool:
    """校验 §锚 在规范文件中指向存在的标题。

    Args:
        norm_path: 规范文件路径（`resolve` 的返回值）。
        anchor: 形如 `§三` / `§1.2` / `§三.2` 的锚。

    Returns:
        锚存在返回 True；不存在抛 AnchorNotFoundError。

    Raises:
        AnchorNotFoundError: 锚不指向任何标题。
    """
    m = RE_ANCHOR.match(anchor.strip())
    if not m:
        raise AnchorNotFoundError(f"锚格式非法：`{anchor}`（期望 §1.2 或 §三 形式）")
    token = m.group(1)
    try:
        text = norm_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise AnchorNotFoundError(f"规范文件不可读：{norm_path}（{exc}）") from exc

    # 目标题集合：数字标题（## 1.2）→ "1.2"；中文标题（## 三、）→ "三" / "三.2"
    numeric_heads: set[str] = set()
    cn_heads: set[str] = set()
    for line in text.splitlines():
        if not RE_MD_HEADING.match(line):
            continue
        title = RE_MD_HEADING.sub("", line).strip()
        num = re.match(r"^(\d+(?:\.\d+)*)", title)
        if num:
            numeric_heads.add(num.group(1))
            continue
        cn = re.match(r"^([一二三四五六七八九十]+)(?:、|\.(\d+))?", title)
        if cn:
            base = cn.group(1)
            sub = cn.group(2)
            cn_heads.add(base)
            if sub:
                cn_heads.add(f"{base}.{sub}")

    if re.fullmatch(r"\d+(?:\.\d+)*", token):
        if token in numeric_heads:
            return True
    else:
        # 中文锚：纯章号（§三）或章.节（§三.2）；节号一律按数字比对
        parts = token.split(".", 1)
        base_cn = parts[0]
        if base_cn in CN_DIGITS:
            normalized = CN_DIGITS[base_cn]
            if len(parts) == 2:
                normalized = f"{normalized}.{parts[1]}"
                if normalized in numeric_heads:
                    return True
            elif base_cn in cn_heads or normalized in numeric_heads:
                return True
        elif token in cn_heads:
            return True
    raise AnchorNotFoundError(f"锚不存在：`{anchor}` 于 {norm_path}")


def main(argv: list[str] | None = None) -> int:
    """CLI 入口：stdout 输出解析路径（锚合法时附 `anchor OK`），失败 stderr 中文 + exit 1。"""
    parser = argparse.ArgumentParser(description="规范远引解析器（fail-closed）")
    parser.add_argument("norm_ref", help="规范引用，如 AGENTS-test.md 或 AGENTS-test.md#§三")
    parser.add_argument("--root", default=".", help="项目根目录（默认当前目录）")
    parser.add_argument(
        "--no-anchor", action="store_true", help="跳过锚存在性校验（仅解析文件）"
    )
    args = parser.parse_args(argv)
    try:
        path = resolve(Path(args.root), args.norm_ref)
        print(path)
        ref = parse_norm_ref(args.norm_ref)
        if ref.has_anchor and not args.no_anchor:
            verify_anchor(path, ref.anchor)
            print("anchor OK")
        return 0
    except (NormUnreachableError, AnchorNotFoundError) as exc:
        print(f"norms_resolver：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
