# Proposal

## Why

盘点与报告面只看得见「有载体的对象」：本地 worktree / 分支、目标机 worktree、ns / 镜像。三类对象恒不进面，导致治理报告「已清干净」的结论与盘面事实不符：

- **目标机 bare 仓里无工作树的分支 ref**：主回收按 `分支` 派生的三对象回收（目标机工作树 / ns / 镜像 tag），而盘点只做 `git worktree list` 求差 —— 没有工作树的分支永远不会被枚举，也不会被回收。2026-11-16 快照（按现值核对）：andops 仓非 master 分支 124 条 = 19 条被工作树占用 + 103 条无工作树已合并孤儿 + 2 条无工作树未合并（后两条经内容核对已被 master 取代，属旧落点遗留，不是丢工作）。
- **已归档会话**：`skills/_shared/dsh_sessions.py` 的 `build_sessions` 对 `archived is True` 直接 `continue` 丢弃，归档态会话从不进入对象表；三个候选小节都不含会话，`and-feature-discard` 的会话候选**恒为空集**（2026-11-16 快照：可删候选 9 条 / 1.45 MB，按现值核对）。
- **`git stash`**：收口时为保全滞留工作区留下的 stash 长期无人对账（2026-11-16 快照：2 条，均为 2026-10-24 `and-feature-admit` 收口保全）。

后果不是「少数漏项」，而是**结论不可复核**：连续两轮治理都只能描述当下快照，无法解释存量去向，读者无法判断「没清」与「不存在」的区别（关联台账 F-52 会话归属折叠、F-28 源降级 fail-open）。现在做，是因为 closeout 链正在加固，补面是**纯只读增量**：只加枚举与报告小节，不动任何删除通道与安全红线，风险最低、可独立验收。

## What Changes

- **盘点引擎增三类只读枚举**（`skills/_shared/worktree_inventory.py` / `dsh_sessions.py`）：
  - `target_branches`：经 ssh 目标机只读 `git -C ~/.andops/repos/<project>.git for-each-ref refs/heads` + `worktree list --porcelain` 求差，逐条带尖端 SHA；每条含 `worktree_attached` / `merged_to_master`，三类（占用 / 已合并孤儿 / 未合并）由这两个字段投影得出。
  - `archived_sessions`：`archivedSessionIds` ∩ 目录存在，产出可删候选（id / title / 目录 / 大小 / 归档态）；`build_sessions` 的 `sessions` 语义**不变**。
  - `stashes`：`git stash list` + 每条改动文件面 + 「可由 git 还原」判定（复用 `skills/_shared/references/safety-redlines.md` §三 的机械投影）。
- **报告模板增三个契约小节**（`skills/_shared/templates/governance-report.md`）：`## 目标机分支残留（无主）`、`## 已归档会话（可删候选）`、`## stash 残留`；稳定名、禁改名，空集也 [必须] 落行。
- **候选来源同步**：`skills/and-env-tidy/references/governance-standards.md` 的报告要求、`skills/and-feature-discard/references/discard-standards.md` 的候选来源，从「三小节」扩为「六小节」（会话候选不再恒为空集）。
- **tidy 的委托口径改实态**：`skills/and-env-tidy/SKILL.md` 的「[必须] 委托 `and-worktree-audit`，无报告即停」改为复用最近一份盘点报告、缺失则自跑引擎并记因（现状是两轮都直接跑引擎，规则名存实亡）。
- **五段近重复收编**：四份 SKILL（`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`）的「安全红线摘要 / 长动作异步 / 内容面审计路由 / 标准驱动 / 门禁三件套」收编到 `skills/_shared/references/` 单一正文，SKILL 只留钩子与指针。

**非目标（本 change 明示不做）**：不做任何删除动作、不改 `worktree_classify.py` / `worktree_gate.py` 的判定、不新增删除通道、不放宽安全红线、不改部署域与入口动词。

## Capabilities

### New Capabilities

无。本 change 的 `.openspec.yaml` 已声明 `skip_specs: true`：只改盘点 / 报告 / skill 编排的**读取面**，不改变任何 spec 级行为（无新增或变更的用户可见能力）。

### Modified Capabilities

无（同上）。

## Impact

**受影响实现**：

- `skills/_shared/worktree_inventory.py`（新增 `fetch_target_branches` / `fetch_stashes` 与输出字段）
- `skills/_shared/dsh_sessions.py`（新增 `build_archived_sessions`，抽单次扫描）
- `skills/_shared/references/inventory-contract.md`（输出 JSON 结构增三字段；字段语义与降级三态）
- `skills/_shared/templates/governance-report.md`（三个契约小节 + 填写规则）
- `skills/and-env-tidy/references/governance-standards.md`、`skills/and-env-tidy/SKILL.md`
- `skills/and-feature-discard/references/discard-standards.md`
- `skills/_shared/references/`（新增收编正文一份）+ 四份 SKILL.md 的钩子替换
- 守卫：`skills/_shared/tests/`（新增 / 扩充用例）与 `check_skill_contracts.py`

**不变项**（[禁止] 触碰）：`skills/_shared/references/safety-redlines.md` 的正文与强度、`worktree_classify.py` / `worktree_gate.py` 的处置与门禁语义、`deploy/` 入口契约、`norms/` 任何正文。

**兼容性**：inventory JSON 只增字段、不改既有字段语义；`build_sessions` 返回签名不变；模板只增小节、不改既有小节名与列语义 —— 存量报告不回改。

**关联台账**（只读引用，本 change 不改台账）：F-52（`projcache` 会话折叠）、F-28（源降级 fail-open）、F-26（无 EOL 策略）、F-51（C 表 `blocked` 行终态流转）、F-58（§九 机器取值口径）。
