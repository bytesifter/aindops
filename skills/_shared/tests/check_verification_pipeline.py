#!/usr/bin/env python3
"""验证流水线契约一致性检查器。

判据：
  ① 共享契约存在，含偏序 / 前置闭包 / 失败即停 / 证据产出点四段，且语义全部为指针；
  ② qualify / admit 的 SKILL.md 与标准文件引用契约，且不再保留旧 build-before-unit 顺序句；
  ③ admit 的 `smoke` 档位已改名 `unit-only`（入口 `smoke` 动词不动）；
  ④ 契约步骤覆盖 deploy §三 的 `test --layer` 取值，且 deploy 不再保留 `[推荐]` 顺序；
  ⑤ 引用 `norms/AGENTS-*.md` 的 skill 文件声明引用基准，引用可解析、章节锚存在。

退出码：0 = 全部通过；1 = 存在违规。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONTRACT = ROOT / "skills" / "_shared" / "references" / "verification-pipeline.md"
QUALIFY_STD = ROOT / "skills" / "aind-feature-qualify" / "references" / "verify-standards.md"
QUALIFY_SKILL = ROOT / "skills" / "aind-feature-qualify" / "SKILL.md"
ADMIT_STD = ROOT / "skills" / "aind-feature-admit" / "references" / "integration-standards.md"
ADMIT_SKILL = ROOT / "skills" / "aind-feature-admit" / "SKILL.md"
DEPLOY = ROOT / "norms" / "flow" / "AGENTS-deploy.md"

REQUIRED_SECTIONS = [
    "## 一、步骤与偏序",
    "## 二、前置闭包",
    "## 三、失败即停",
    "## 四、证据产出点",
]
REQUIRED_STEPS = ["unit", "build", "up", "systest", "e2e"]
CONTRACT_NEEDLES = [
    "unit < build < up < systest < e2e",
    "本文件不复述",
    "引用基准：AINDops 仓库根",
    "AGENTS-test.md",
    "AGENTS-deploy.md",
    "safety-redlines.md",
]
QUALIFY_OLD_ORDER = ["6. 检出+部署", "build / up", "7. 测试", "单元在本地跑"]
ADMIT_OLD_ORDER = [
    "`build` / `up`，再经入口 `test --layer` 运行**完整测试**",
    "再经入口 `test --layer` 运行**完整测试**",
]
ADMIT_PROFILE_HEADER = "| 检查项 | delivery（默认） | smoke |"
ADMIT_PROFILE_NOTE = "`smoke` 只放宽"
ADMIT_SKILL_SMOKE = "`smoke` 仅 unit"

RE_NORM_REF = re.compile(r"\./norms/(?:[a-z0-9-]+/)?AGENTS-[a-z-]+\.md")
RE_ANCHOR = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*|[一二三四五六七八九十]+(?:\.[0-9]+)*)")
# 路径 token（认领边界，design D3）：含 `/` 且末段带已知扩展名。保守判定——
# 漏判方向安全（维持旧行为），普通代码段（`smoke`、`test --layer` 等）不构成边界。
RE_PATH_TOKEN = re.compile(r"[^\s`]*/[^\s`]*\.(?:md|py|sh|yaml|yml|json|toml|txt|env)\b")
RE_CN_HEADING = re.compile(r"^#{2,4}\s*([一二三四五六七八九十]+)、")
RE_NUM_HEADING = re.compile(r"^#{2,4}\s*(\d+(?:\.\d+)*)\b")
RE_DEPLOY_LAYER = re.compile(r"test --layer\s*<([^>]+)>")
CN_DIGITS = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
             "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def contains_ordered(text: str, needles: list[str]) -> bool:
    pos = -1
    for needle in needles:
        nxt = text.find(needle, pos + 1)
        if nxt < 0:
            return False
        pos = nxt
    return True


def norm_num(raw: str) -> str:
    parts = raw.split(".")
    head = CN_DIGITS.get(parts[0], parts[0])
    return ".".join([head] + parts[1:])


def headings(path: Path) -> set[str]:
    keys: set[str] = set()
    if not path.is_file():
        return keys
    for line in read(path).splitlines():
        m = RE_CN_HEADING.match(line)
        if m:
            keys.add(norm_num(m.group(1)))
            continue
        m = RE_NUM_HEADING.match(line)
        if m:
            keys.add(m.group(1))
    return keys


def check_contract() -> list[str]:
    hits: list[str] = []
    if not CONTRACT.is_file():
        return [f"契约缺失：{CONTRACT.relative_to(ROOT)}"]
    text = read(CONTRACT)
    for section in REQUIRED_SECTIONS:
        if section not in text:
            hits.append(f"契约缺段：{section}")
    for needle in CONTRACT_NEEDLES:
        if needle not in text:
            hits.append(f"契约缺指针 / 声明：{needle}")
    for step in REQUIRED_STEPS:
        if f"`{step}`" not in text:
            hits.append(f"契约缺步骤身份：{step}")
    if "2N+1" in text:
        hits.append("契约复述了 2N+1 义务（应指针引用 test §1.1）")
    if "summary.json" in text:
        hits.append("契约复述了 summary.json 字段（应指针引用 test §3.2）")
    return hits


def check_skills() -> list[str]:
    hits: list[str] = []
    for name, path in (("qualify", QUALIFY_STD), ("qualify", QUALIFY_SKILL),
                       ("admit", ADMIT_STD), ("admit", ADMIT_SKILL)):
        if not path.is_file():
            hits.append(f"{name} 文件缺失：{path.relative_to(ROOT)}")
        elif "verification-pipeline.md" not in read(path):
            hits.append(f"{name} 未引用流水线契约：{path.relative_to(ROOT)}")

    if QUALIFY_STD.is_file() and contains_ordered(read(QUALIFY_STD), QUALIFY_OLD_ORDER):
        hits.append("qualify 仍保留 build-before-unit 步骤块（6 检出+部署 -> 7 测试 单元）")
    if ADMIT_STD.is_file():
        text = read(ADMIT_STD)
        for old in ADMIT_OLD_ORDER:
            if old in text:
                hits.append("admit §九 仍保留 build/up -> 完整测试的旧顺序句")
                break
        if ADMIT_PROFILE_HEADER in text:
            hits.append("admit 档位仍名为 smoke（与入口 smoke 动词冲突）")
        if "unit-only" not in text:
            hits.append("admit 档位未出现 unit-only")
        if ADMIT_PROFILE_NOTE in text:
            hits.append("admit 档位说明仍写 smoke")
    if ADMIT_SKILL.is_file() and ADMIT_SKILL_SMOKE in read(ADMIT_SKILL):
        hits.append("admit SKILL.md 仍写 smoke 仅 unit")
    return hits


def check_deploy_layers() -> list[str]:
    hits: list[str] = []
    if not DEPLOY.is_file():
        return [f"deploy 规范缺失：{DEPLOY.relative_to(ROOT)}"]
    text = read(DEPLOY)
    m = RE_DEPLOY_LAYER.search(text)
    if not m:
        return ["deploy §三 未找到 test --layer <...> 接口"]
    layers = [x.strip() for x in m.group(1).split("|") if x.strip()]
    contract = read(CONTRACT) if CONTRACT.is_file() else ""
    for layer in layers:
        if layer not in contract:
            hits.append(f"契约未覆盖 deploy test --layer 层：{layer}")
    return hits


def check_deploy_order() -> list[str]:
    if not DEPLOY.is_file():
        return []
    for line in read(DEPLOY).splitlines():
        if "test --layer" in line and "[推荐]" in line:
            return ["deploy §三 的 test --layer 仍保留 [推荐] 顺序"]
    return []


def pair_anchor_refs(line: str) -> list[tuple[str | None, str]]:
    """锚点配对纯函数（design D1–D3）：返回行内 [(认领 norm 引用 | None, 锚原文)] 序列。

    边界认领语义：每个 §锚 绑给「与本锚之间无其他路径 token」的最近 norm 引用；
    任意路径 token 终止前一 norm 引用的认领；无认领者的锚返回 (None, 锚)。
    与 norm 引用同起点或起点落在其跨度内的 path 匹配（RE_PATH_TOKEN 会把
    `./norms/AGENTS-x.md` 整体当路径）归 norm token，不构成边界。
    """
    norm_spans = [(m.start(), m.end(), m.group()) for m in RE_NORM_REF.finditer(line)]
    path_starts = [
        m.start()
        for m in RE_PATH_TOKEN.finditer(line)
        if not any(s <= m.start() < e for s, e, _ in norm_spans)
    ]
    # 同位置时先认领（norm）后边界（path）再锚，保证读取顺序确定性
    events = sorted(
        [(pos, 0, ref) for pos, _, ref in norm_spans]
        + [(pos, 1, None) for pos in path_starts]
        + [(m.start(), 2, m.group(1)) for m in RE_ANCHOR.finditer(line)],
        key=lambda t: (t[0], t[1]),
    )
    pairs: list[tuple[str | None, str]] = []
    claim: str | None = None
    for _, kind, val in events:
        if kind == 0:
            claim = val
        elif kind == 1:
            claim = None
        else:
            pairs.append((claim, val))
    return pairs


def check_norm_refs() -> list[str]:
    hits: list[str] = []
    base = ROOT / "skills"
    if not base.is_dir():
        return hits
    for path in sorted(base.rglob("*.md")):
        text = read(path)
        if not RE_NORM_REF.search(text):
            continue
        rel = path.relative_to(ROOT).as_posix()
        if "引用基准：AINDops 仓库根" not in text:
            hits.append(f"未声明引用基准：{rel}")
        for n, line in enumerate(text.splitlines(), 1):
            if not RE_NORM_REF.search(line):
                continue
            for ref, araw in pair_anchor_refs(line):
                if ref is None:
                    continue
                if ref.endswith("AGENTS-x.md"):
                    continue
                target = (ROOT / ref[2:]).resolve()
                if not target.is_file():
                    hits.append(f"规范引用不可解析：{rel}:{n} -> {ref}")
                    continue
                key = norm_num(araw)
                if key not in headings(target):
                    hits.append(f"章节锚不存在：{rel}:{n} -> {ref} §{araw}")
    return hits


def scan() -> list[str]:
    hits: list[str] = []
    hits += check_contract()
    hits += check_skills()
    hits += check_deploy_layers()
    hits += check_deploy_order()
    hits += check_norm_refs()
    return hits


def main() -> int:
    hits = scan()
    for h in hits:
        print(f"[pipeline] {h}")
    print(f"[pipeline] 验证流水线一致性：{len(hits)} 处违规")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
