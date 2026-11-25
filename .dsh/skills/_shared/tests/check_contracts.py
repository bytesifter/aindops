#!/usr/bin/env python3
"""check_contracts.py —— 共享契约文件结构与引用校验（纯标准库）

判据：
  - 期望契约文件存在；
  - 每份以 `# ` 标题起，含至少一个 `## ` 小节；
  - 2.x 契约（report / evidence / declaration / ledger / norm-ownership）与
    base-definition / safety-redlines / verification-pipeline 必须有
    `**最后更新**` 与 `**版本**`；
  - 相对链接可达（跳过 http / 锚点）。

用法：python check_contracts.py [root]
退出码：0 通过；1 有 findings；2 根目录缺失。
"""

import re
import sys
from pathlib import Path

CONTRACTS = (
    "base-definition.md",
    "safety-redlines.md",
    "classify-contract.md",
    "gate-contract.md",
    "inventory-contract.md",
    "reclaim-contract.md",
    "verification-pipeline.md",
    "report-contract.md",
    "evidence-contract.md",
    "declaration-contract.md",
    "ledger-contract.md",
    "norm-ownership-contract.md",
    "lifecycle-object-contract.md",
)

# 2.x 新增契约 + 已有元数据齐备的共享契约；legacy 契约暂豁免元数据。
METADATA_REQUIRED = {
    "base-definition.md",
    "safety-redlines.md",
    "verification-pipeline.md",
    "report-contract.md",
    "evidence-contract.md",
    "declaration-contract.md",
    "ledger-contract.md",
    "norm-ownership-contract.md",
    "lifecycle-object-contract.md",
}

LINK_RE = re.compile(r"\]\(([^)]+)\)")


def check_contract_file(path: Path, require_metadata: bool) -> list[str]:
    findings: list[str] = []
    if not path.is_file():
        return [f"契约缺失：{path.name}"]
    text = path.read_text(encoding="utf-8")
    if text.startswith("<!-- andops:snapshot"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
    if not text.startswith("# "):
        findings.append(f"{path.name}：缺 `# ` 标题")
    if "\n## " not in text and not text.startswith("## "):
        findings.append(f"{path.name}：缺 `## ` 小节")
    if require_metadata:
        if "**最后更新**" not in text:
            findings.append(f"{path.name}：缺「最后更新」")
        if "**版本**" not in text:
            findings.append(f"{path.name}：缺「版本」")
    for match in LINK_RE.finditer(text):
        link = match.group(1).strip()
        if link.startswith(("http://", "https://", "#", "mailto:")):
            continue
        target = link.split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            findings.append(f"{path.name}：链接不可达 {link}")
    return findings


def check(root: Path) -> tuple[list[str], int]:
    references = root / "skills" / "_shared" / "references"
    if not references.is_dir():
        return [f"契约目录缺失：{references}"], 2
    findings: list[str] = []
    for name in CONTRACTS:
        findings.extend(check_contract_file(references / name, name in METADATA_REQUIRED))
    return findings, (1 if findings else 0)


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) >= 2 else Path(__file__).resolve().parents[3]
    findings, rc = check(root)
    for finding in findings:
        print(f"[contracts] {finding}")
    if rc == 0:
        print("[contracts] OK")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
