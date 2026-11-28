# Proposal

## Why

收口链的入口只判**执行入口位置**（master / 非 master）与**改动门槛**（含文档 / 配置），不判对象是否携带**实质增量**。三类无实质对象因此照样被推进完整闭环：

- **空载体 worktree**：零提交、零未提交、未推送，却在册等待一轮 qualify + admit（`feature/closeout-report-conformance`、`dsh-e87f0e4b-0e97` 两棵实测均 `master..HEAD=0`、`status --porcelain -uall` 0 行、远端无 ref）。
- **只剩证据 / 文书补课的分支**：指纹过期被判「视同未执行」，于是要么重跑全层再重走一轮准入，要么卡在门禁红项上（`feature/reclaim-and-fingerprint-scope` 门禁 `reasons=2` 全为证据类）。
- **台账单写者动作**：register / grade / close / dispatch 的产物随 feature 分支承载进收口链，与「写动作以独立提交结束」的单写者口径冲突，并直接制造 `dev-notes/issues.md` / `dev-notes/backlog.md` 的准入冲突。

## What Changes

- **admit / qualify 增入口资格判定**：`已准出 ∧ 已推送 ∧（携带 ≥1 活跃 change ∨ 实质 diff ≠ 仅证据 / 台账面）`；不满足即停，不进入闭环。
- **空载体 → `no-closeout-object`**（一等结局，记因）：在册但不推进；载体交 `and-env-tidy` 回收审计，[禁止] 由收口链自行删除。
- **仅证据 / 文书增量 → 「证据刷新」轻路径**：同树重取证，不重走全层、T2 不重跑；结论记 `refreshed`，与「重跑全层」区分留痕。
- **台账写产物 [必须] master 侧独立提交**：register / grade / close / dispatch 四 skill 的产物 [禁止] 经 feature 分支承载进收口链。
- **顺序不变量**：入口资格判定先于改动性质短路（`skip-tests-for-non-program`）；资格不成立时不做短路判定。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`（入口资格判定与 `no-closeout-object` / `refreshed` 态输出）
- `skills/and-feature-admit/SKILL.md`、`skills/and-feature-qualify/SKILL.md`（入口义务段与停止条件）
- `skills/and-feature-admit/references/integration-standards.md`、`skills/and-feature-qualify/references/verify-standards.md`（资格判据与轻路径编排）
- `skills/_shared/references/closeout-orchestration.md`（资格判定在编排中的位置与顺序不变量）
- `skills/_shared/references/gate-rubric.md`（`no-closeout-object` / `refreshed` 判据行）
- `skills/and-workitem-register/references/ledger-standards.md`（台账写产物落点口径，与 §九 落库义务对齐）
- 台账承接：F-132（前置 F-108 / F-109 中，F-108 仍待修——见 design「已知限制」）

## 上游引用

- 收口链编排事实与三门禁：`skills/_shared/references/closeout-orchestration.md`
- 台账单写者与落库义务：`skills/and-workitem-register/references/ledger-standards.md` §九
- 证据按指纹寻址（「视同未执行」口径来源）：`norms/core/AGENTS-test.md`
- 门禁语义判据：`skills/_shared/references/gate-rubric.md`
- 台账：F-132
- 同批关系：`skip-tests-for-non-program`（D-16 / D-17 / D-18）——本 change 的资格判定为其前置
