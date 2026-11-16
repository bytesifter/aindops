# change↔代码一致性核对：wire-session-ops

- 时间：2026-11-16 12:30
- 档位（profile）：delivery
- change：`wire-session-ops`（`skip_specs: true`，无 delta spec）
- 代码指纹：`b6600d52cf9d8f01a0247784a712eebd67dc498b18627bd77bcd9762fa0629bf`
- 核对对象：`openspec/changes/wire-session-ops/`（proposal / design / tasks）

## 结论

**可复核 CRITICAL 数：0**

- 任务完成度：15/15（`openspec instructions apply` 与 `worktree_merge_check` 的 `task_completeness` 一致）。
- spec 面检查：**不适用**（`skip_specs: true`，本仓 openspec 不设 specs，AGENTS.md §六.9；行为权威在 `skills/_shared/references/`）。
- 设计决策与实现：7 条决策逐条有落点，无矛盾。
- finding：CRITICAL 0 / WARNING 0 / SUGGESTION 1（无位置证据，记账继续）。

## 设计决策 → 实现落点

| 决策 | 实现证据 |
|---|---|
| D1 能力以当前会话可用工具为准，缺失回退 | `skills/_shared/references/inventory-contract.md:173-176`（`tool` / `host-ui` 回退）；admit / tidy / discard 标准含「通道不可用」 |
| D2 归档 owner 扩到 admit + tidy | `lifecycle-object-contract.md` B 表 `archive-session` executor = `and-feature-admit / and-env-tidy（经宿主工具）；人（回退）`；§五 tidy 动作集含 `archive-session` |
| D3 删除只在 discard，新增 `delete-session` | B 表新增行（phase=discard、requires=archive-session）；`discard-standards.md` 第 4 步含 `dry_run:true` → `dry_run:false` |
| D4 tidy 只归档不删除 | `and-env-tidy/SKILL.md` 与 `governance-standards.md` 均含「只归档」「[禁止] 调用 delete_session」 |
| D5 cleanup 四态入报告 | `and-feature-admit/SKILL.md` 与 `integration-standards.md` 含 `wait_cleanup_ms` 与 `cleanup` 四态；`governance-report.md` 含「已归档（cleanup=…）」 |
| D6 §六.4 改为宿主工具通道 | `lifecycle-object-contract.md` §六.4「host 对象只能经宿主工具通道 archive / delete」 |
| D7 契约文本断言 + 既有守卫 | `skills/_shared/tests/test_session_ops_wiring.py` 12 条；checkers 全 rc=0（见验证报告） |

## Findings

### CRITICAL（带 `<file>:<lines>` 证据才停下）

- 无。

### WARNING

- 无。

### SUGGESTION

- **C 表实例示例仍只展示 `archive-session`**（无位置证据）：`lifecycle-object-contract.md` §4.1 的 JSON 示例没有 `delete-session` 形态。不影响判定，后续更新契约时可补一条 discard 示例。
- 记账继续：不改本轮产物，避免取证后改动全树指纹。

## 判定

无带 `<file>:<lines>` 证据的 CRITICAL；继续验证闭环。
