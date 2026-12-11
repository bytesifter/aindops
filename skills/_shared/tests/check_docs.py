#!/usr/bin/env python3
"""check_docs.py —— 2.x 文档地图 / 元数据 / 链接 / 旧 taxonomy 残留校验（纯标准库）

判据：
  - `docs/README.md` 含 6 类文档行；
  - `docs/**/*.md` 均有 `**最后更新**` 与 `**版本**`；
  - 相对链接可达；
  - 不含旧 taxonomy 残留（business.md / application.md / data.md / skill-system / ops-skills-manual / 四业务域 / 13 skill / 三时间线）；
  - 产品 tag 命名符合 `norms/core/AGENTS-project.md` §5.3（`<主>.<次>.<补>`，无 `v` 前缀）；仅当仓库存在产品形态 tag 时校验，否则跳过。

用法：python check_docs.py [root]
退出码：0 通过；1 findings；2 根/地图缺失。
"""

import re
import subprocess
import sys
from pathlib import Path

DOC_TYPES = ("charter", "architecture", "technical", "guide", "reference", "getting-started")
LEGACY = (
    "business.md",
    "application.md",
    "data.md",
    "skill-system/",
    "ops-skills-manual",
    "四业务域",
    "13 skill",
    "三时间线",
)
LINK_RE = re.compile(r"\]\(([^)]+)\)")
# 产品 tag 形态（`norms/core/AGENTS-project.md` §5.3）：`<主>.<次>.<补>`，无 `v` 前缀。
PRODUCT_TAG_RE = re.compile(r"^v?\d+\.\d+\.\d+")
# 技术方案两项写作义务（AGENTS-docs §1.7）：决策摘要组成 + 上游架构章节锚。
TECH_DECISION_MARK = "决策摘要"
TECH_UPSTREAM_RE = re.compile(r"system-model\.md[^\n]*?§\s*\d")


def check_technical_docs(root: Path) -> tuple[list[str], str]:
    """`docs/technical/<topic>/README.md` 的写作义务（目录不存在即 skipped，不报错）。

    只校验组成与锚形态，不判决策内容质量（语义面归 `aind-project-audit` 文档面组）。
    依据：F-146 教训——把声明位写死会让不含该目录的目标项目每轮假红。
    """
    tech = root / "docs" / "technical"
    if not tech.is_dir():
        return [], "skipped"
    findings: list[str] = []
    for readme in sorted(tech.glob("*/README.md")):
        text = readme.read_text(encoding="utf-8")
        rel = readme.relative_to(root)
        if TECH_DECISION_MARK not in text:
            findings.append(f"{rel}：缺「决策摘要」组成（`AGENTS-docs.md` §1.7）")
        if not TECH_UPSTREAM_RE.search(text):
            findings.append(f"{rel}：缺上游架构章节锚（`system-model.md` §N，`AGENTS-docs.md` §1.7）")
    return findings, "checked"


def check_product_tag_naming(root: Path) -> tuple[list[str], str]:
    """产品 tag 命名守卫（有产品形态 tag 才校验，无则 skipped，不报错）。

    依据：§5.3 裁决为无前缀形态；F-146 教训——把"必须有 tag"写死会让未发布项目每轮假红，
    故只对既存的产品形态 tag 校验，非产品 tag（如里程碑标记）不收。
    """
    proc = subprocess.run(
        ["git", "-C", str(root), "tag", "-l"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        return [], "skipped"
    tags = [t.strip() for t in (proc.stdout or "").splitlines() if PRODUCT_TAG_RE.match(t.strip())]
    if not tags:
        return [], "skipped"
    findings: list[str] = []
    for tag in tags:
        if tag.startswith("v"):
            findings.append(f"产品 tag 命名不符 §5.3（应为「<主>.<次>.<补>」，禁 `v` 前缀）：{tag}")
        elif not re.match(r"^\d+\.\d+\.\d+$", tag):
            findings.append(f"产品 tag 命名不符 §5.3（形态应为「<主>.<次>.<补>」）：{tag}")
    return findings, "checked"


def check(root: Path) -> tuple[list[str], int]:
    docs = root / "docs"
    readme = docs / "README.md"
    findings: list[str] = []
    if not docs.is_dir():
        return [f"docs 目录缺失：{docs}"], 2
    if not readme.is_file():
        return [f"文档地图缺失：{readme}"], 2
    readme_text = readme.read_text(encoding="utf-8")
    for doc_type in DOC_TYPES:
        if f"| **{doc_type}** |" not in readme_text:
            findings.append(f"docs/README.md：缺文档类型行 {doc_type}")

    for path in sorted(docs.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "**最后更新**" not in text:
            findings.append(f"{path.relative_to(root)}：缺「最后更新」")
        if "**版本**" not in text:
            findings.append(f"{path.relative_to(root)}：缺「版本」")
        for match in LINK_RE.finditer(text):
            link = match.group(1).strip()
            if link.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = link.split("#", 1)[0]
            if not target:
                continue
            if not (path.parent / target).resolve().exists():
                findings.append(f"{path.relative_to(root)}：链接不可达 {link}")
        for legacy in LEGACY:
            if legacy in text:
                findings.append(f"{path.relative_to(root)}：旧 taxonomy 残留 {legacy}")
    tech_findings, _tech_status = check_technical_docs(root)
    findings.extend(tech_findings)
    tag_findings, _tag_status = check_product_tag_naming(root)
    findings.extend(tag_findings)
    return findings, (1 if findings else 0)


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) >= 2 else Path(__file__).resolve().parents[3]
    findings, rc = check(root)
    for finding in findings:
        print(f"[docs] {finding}")
    if rc == 0:
        print("[docs] OK")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
