#!/usr/bin/env python3
"""生命周期对象清单检查器（A/B/C 引用闭包 + 跳过 / blocked 合法性 + 一行一对象）。

用法：python check_lifecycle_object_list.py [root]
- 解析 `skills/_shared/references/lifecycle-object-contract.md` 的 A（对象表）/ B（动作表）/ 状态闭集；
- 校验所有 `lifecycle.json` 实例文件（迭代目录 + 治理轮目录；无实例文件 = 合法通过）：
  * object_type ∈ A；last_action / next_action ∈ B（可空）；
  * lifetime / owner 与 A 行一致；state ∈ 状态闭集；
  * required 动作 [禁止] skipped；skipped(waived) 必须带 reason+authority；blocked 必须有原因；
  * 一行一对象：host 对象（session / child-session）identity_value 单值禁聚合、object_id 文件内唯一；
  * child-session [必须] 带 parent_object_id，且父行在同文件、object_type=session
    （父行缺席仅限 blocked=blocked-host，F-138 例外）；
  * 实例级 scope ∈ iteration / governance（iteration scope 必带 iteration）。
rc=0 通过；任何违例 rc=1。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TAG = "[lifecycle-object-list]"

LIFETIMES = {"ephemeral", "durable", "released"}
OWNERS = {"repo", "host", "machine"}
PHASES = {"qualify", "abandon", "admit", "tidy", "discard", "release"}
REQUIREMENTS = {"required", "conditional", "optional", "manual"}
BLOCKED_REASONS = {"blocked-host", "blocked-env", "blocked-human", "blocked-policy", "blocked-shell"}
# host 对象：一行一对象严格面（child-session 建模，F-151）
HOST_TYPES = {"session", "child-session"}
AGG_MARKERS = ("×", " / ", "、")
SCOPES = {"iteration", "governance"}
# 状态闭集（契约 §4.2）
STATES = {
    "created", "active", "pending-promote", "promoted", "pending-archive",
    "archived", "pending-reclaim", "reclaimed", "deleted",
    "not_applicable", "skipped(waived)", "blocked", "failed", "kept",
}
# 冻结实例历史动作别名（F-191）：只对终态行生效；新增别名 [必须] 附历史实例证据。
ACTION_ALIASES = {"recycle": "reclaim"}
FROZEN_STATES = {"reclaimed", "deleted", "archived", "kept", "not_applicable"}


def _split_row(line: str) -> list[str]:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def _is_table_row(line: str) -> bool:
    return line.strip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line)


def parse_contract(path: Path) -> tuple[dict, dict, list[str], list[str]]:
    """返回 (objects, actions, issues, c_columns)。objects: type->(lifetime, owner)。"""
    objects: dict[str, tuple[str, str]] = {}
    actions: dict[str, dict] = {}
    issues: list[str] = []
    section = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## 二、"):
            section = "A"
            continue
        if line.startswith("## 三、"):
            section = "B"
            continue
        if line.startswith("## 四、"):
            section = "C"
            continue
        if not _is_table_row(line) or line.startswith("| object_type |") or line.startswith("| action_id |"):
            continue
        cells = _split_row(line)
        if section == "A" and len(cells) >= 4:
            otype, lifetime, owner = cells[0], cells[1], cells[2]
            lt = lifetime.split("（")[0].strip()
            owners = [t.strip() for t in owner.split("/")]
            objects[otype] = (lt, owner)
            if lt not in LIFETIMES:
                issues.append(f"A 表 `{otype}` lifetime 非法：{lt}")
            bad_owners = [t for t in owners if t not in OWNERS]
            if bad_owners:
                issues.append(f"A 表 `{otype}` owner 非法：{owner}")
        elif section == "B" and len(cells) >= 9:
            aid = cells[0]
            phase_raw = re.sub(r"（[^）]*）", "", cells[1]).strip()
            phases = [t.strip() for t in phase_raw.split("/")]
            req = re.sub(r"（[^）]*）", "", (cells[6] if len(cells) > 6 else "")).strip()
            executor = (cells[4] if len(cells) > 4 else "").strip()
            actions[aid] = {"phase": phase_raw, "requirement": req, "executor": executor}
            bad = [t for t in phases if t != "全阶段" and t not in PHASES]
            if not phases or bad:
                issues.append(f"B 表 `{aid}` phase 非法：{cells[1]}")
            if req not in REQUIREMENTS:
                issues.append(f"B 表 `{aid}` requirement 非法：{req}")
    if not objects:
        issues.append("A 表未解析到任何对象行")
    if not actions:
        issues.append("B 表未解析到任何动作行")
    # 会话实删的归属唯一性：A 表 session `close_disposition` 声明「discard 实删唯一」，
    # B 表 `delete-session` 必须单 owner（phase=discard、executor 不含 tidy）。
    dele = actions.get("delete-session")
    if dele:
        phase = dele.get("phase", "")
        executor = dele.get("executor", "")
        if phase != "discard" or "tidy" in executor:
            issues.append(
                "B 表 `delete-session` 与 A 表 session `close_disposition`「discard 实删唯一」不一致："
                f"phase={phase}，executor={executor}"
            )
    return objects, actions, issues, []


def validate_instance(
    obj: dict,
    idx: int,
    objects: dict,
    actions: dict,
    source: str,
    issues: list[str],
    siblings: dict | None = None,
) -> None:
    where = f"{source}#objects[{idx}]"

    def need(key: str) -> str:
        if key not in obj:
            issues.append(f"{where} 缺字段 `{key}`")
            return ""
        return obj[key]

    otype = need("object_type")
    state = need("state")
    lifetime = need("lifetime")
    owner = need("owner")
    need("object_id")
    need("identity_value")
    need("evidence")
    for k in ("last_action", "next_action", "blocked", "skip_reason", "skip_authority"):
        if k not in obj:
            issues.append(f"{where} 缺字段 `{k}`")

    if otype and otype not in objects:
        issues.append(f"{where} object_type 未在 A 表声明：{otype}")
        return
    if lifetime and lifetime not in LIFETIMES:
        issues.append(f"{where} lifetime 非法：{lifetime}")
    if owner and owner not in OWNERS:
        issues.append(f"{where} owner 非法：{owner}")
    if otype in objects and lifetime and lifetime != objects[otype][0]:
        issues.append(f"{where} lifetime 与 A 表不一致：{lifetime} ≠ {objects[otype][0]}")
    if otype in objects and owner:
        a_owners = [t.strip() for t in objects[otype][1].split("/")]
        if owner not in a_owners:
            issues.append(f"{where} owner 与 A 表不一致：{owner} ∉ {objects[otype][1]}")
    if state and state not in STATES:
        issues.append(f"{where} state 未在状态闭集：{state}")

    if otype in HOST_TYPES:
        identity = str(obj.get("identity_value") or "")
        if any(marker in identity for marker in AGG_MARKERS):
            issues.append(
                f"{where} identity_value 含聚合分隔（host 对象 [必须] 一行一对象）：{identity[:60]}"
            )
    if otype == "child-session":
        parent = obj.get("parent_object_id")
        if not parent:
            issues.append(f"{where} child-session 缺 parent_object_id")
        elif siblings is not None:
            parent_row = siblings.get(str(parent))
            blocked = str(obj.get("blocked") or "")
            if parent_row is None:
                if blocked != "blocked-host":
                    issues.append(
                        f"{where} parent_object_id 指向不存在的行"
                        f"（父行缺席仅允许 blocked-host）：{parent}"
                    )
            elif str(parent_row.get("object_type")) != "session":
                issues.append(
                    f"{where} parent_object_id 指向的对象不是 session：{parent}"
                    f"（{parent_row.get('object_type')}）"
                )

    for key in ("last_action", "next_action"):
        act = obj.get(key)
        if act in (None, ""):
            continue
        if act not in actions:
            aliased = ACTION_ALIASES.get(str(act))
            if aliased and aliased in actions and str(state) in FROZEN_STATES:
                # 冻结实例的历史动作名：按别名归一后视为合法（契约 §4.3 注记）。
                continue
            issues.append(f"{where} {key} 未在 B 表声明：{act}")
        elif state == "skipped(waived)":
            reason = obj.get("skip_reason")
            authority = obj.get("skip_authority")
            if not reason or not authority:
                issues.append(f"{where} skipped(waived) 缺 skip_reason / skip_authority")
            req = actions[act]["requirement"]
            if req == "required":
                issues.append(f"{where} required 动作 `{act}` [禁止] skipped")

    blocked = obj.get("blocked")
    if state == "blocked":
        if not blocked:
            issues.append(f"{where} state=blocked 缺 blocked 原因")
        elif blocked not in BLOCKED_REASONS:
            issues.append(f"{where} blocked 原因非法：{blocked}")
    elif blocked:
        issues.append(f"{where} 非 blocked 状态却填了 blocked：{blocked}")


def iter_json_files(root: Path, iteration: str | None = None) -> list[Path]:
    """实例文件集：缺省全仓（审计 / 治理面）；给定 `iteration` 只取该迭代目录（门禁用）。

    门禁只校当前迭代（change scope-iteration-gates D2）：历史实例由审计 / 治理面统一
    记录与修复，不阻塞后续迭代。
    """
    if iteration:
        p = root / "dev-notes" / "feature" / iteration / "lifecycle.json"
        return [p] if p.is_file() else []
    files: list[Path] = []
    for pattern in (
        "dev-notes/feature/*/lifecycle.json",
        "dev-notes/feature/*/test-reports/**/lifecycle.json",
        "dev-notes/governance/*/lifecycle.json",
    ):
        files.extend(p for p in root.glob(pattern) if p.is_file())
    return files


def main(argv: list[str]) -> int:
    args = list(argv[1:])
    root_arg: str | None = None
    iteration: str | None = None
    i = 0
    while i < len(args):
        if args[i] == "--iteration":
            iteration = args[i + 1] if i + 1 < len(args) else None
            i += 2
            continue
        if root_arg is None:
            root_arg = args[i]
        i += 1
    root = Path(root_arg).resolve() if root_arg else Path(__file__).resolve().parents[3]
    scope = f"迭代 {iteration}" if iteration else "全仓"
    contract = root / "skills" / "_shared" / "references" / "lifecycle-object-contract.md"
    issues: list[str] = []
    if not contract.is_file():
        print(f"{TAG} 契约缺失：{contract}")
        return 1
    objects, actions, issues, _ = parse_contract(contract)

    json_files = iter_json_files(root, iteration)
    if not json_files:
        print(f"{TAG} OK（{scope}；A={len(objects)} 对象类型 / B={len(actions)} 动作 / 0 个实例文件）")
        return 0
    for path in json_files:
        rel = str(path.relative_to(root))
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            issues.append(f"{path} 解析失败：{exc}")
            continue
        if not isinstance(data, dict):
            issues.append(f"{rel} 实例文件必须是 JSON 对象")
            continue
        scope = data.get("scope", "iteration")
        if scope not in SCOPES:
            issues.append(f"{rel} scope 非法：{scope}")
        elif scope == "iteration" and not data.get("iteration"):
            issues.append(f"{rel} scope=iteration 缺 iteration 字段")
        objs = [o for o in data.get("objects", []) if isinstance(o, dict)]
        siblings = {str(o.get("object_id")): o for o in objs if o.get("object_id")}
        seen: set[str] = set()
        for idx, obj in enumerate(objs):
            oid = str(obj.get("object_id") or "")
            if oid and oid in seen:
                issues.append(f"{rel}#objects[{idx}] object_id 重复：{oid}")
            seen.add(oid)
            validate_instance(obj, idx, objects, actions, rel, issues, siblings)

    if issues:
        print(f"{TAG} {len(issues)} 处问题：")
        for item in issues:
            print(f"{TAG} - {item}")
        return 1
    print(
        f"{TAG} OK（{scope}；A={len(objects)} 对象类型 / B={len(actions)} 动作 / "
        f"{len(json_files)} 个实例文件）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
