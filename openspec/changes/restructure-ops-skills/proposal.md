# Proposal

## Why

`and-worktree-governance` 单 skill 职责过载：它把「feature 侧的工作固化」「master 侧的 feature→master 集成收口」「master 侧的本地环境看管」三类职责挤在一个 master 侧 skill 里，执行上下文与职责边界都模糊。同时，「开发完成后按规范完成验证与测试、推送可合并分支」这一环完全空白——测试规范（`./norms/AGENTS-test.md`）与治理合并门禁 G3（测试完整性）已定义数据源（`dev-notes/test-plans|test-reports/`），却没有 skill 去生产这些证据。

拆成职责单一、执行上下文明确的三个 skill，让「验证 → 集成 → 环境看管」各归其位，并把验证证据的生产与消费接起来。同时把「本地环境看管」能力改名为 **`and-local-governance`**（skill 名与 OpenSpec 能力名保持一致，`worktree` 偏窄、且需区别于「部署环境」）。

> 迭代需求（权威）见 `dev-notes/requirements/restructure-ops-skills/README.md`；本 change 引用之，不复述需求正文（`./norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。

## What Changes

- 新增 `and-verify`（feature 侧）：在当前会话所在 worktree（非 master，feature 分支或游离态）内完成「固化（游离态先落 `feature/<change>` 分支）→ 同步主干（merge master）→ 冲突解决 → 部署目标环境 → 分层测试 → 生成测试报告 → 推送分支」的验证闭环。部署经项目声明的部署入口驱动（skill 引导实现，`myagent/deploy` 为实践样例）。
- 新增 `and-integrate`（master 侧）：在 master worktree 内完成「合并门禁（消费测试报告）→ feature→master 合并 → 推送 master → 变更归档 → master 收口提交（M 链）」的集成收口。
- **重命名并收窄** `and-worktree-governance` → `and-local-governance`（master 侧）：本地环境看管——盘点 → 门禁 → 处置判定 → 游离态固化 → 清理/回收（仅干净对象）→ 报告；不再拥有 feature 态固化与 feature→master 合并。
- 执行上下文门禁镜像：`and-verify` 拒绝在 master worktree 执行；`and-integrate` / `and-local-governance` 拒绝在非 master worktree 执行。
- 冲突解决原则（`and-verify`）：判定锚定业务逻辑、尽可能 AI-native——无冲突尝试自动解决，有冲突停下由人工解决（AI 给建议）。
- **回归修复**：修复组 8-9 收敛后复核发现的逻辑接缝——`and-verify` 游离态口径未对齐 R7、`and-local-governance` master 侧入口接线断链与手写门禁、`and-integrate` 归档时序沿用合并前快照、`and-verify` 报告未随分支入库、游离态归属未落 `_shared` 引擎、共享模块注释与 `andops-cli` spec 旧名残留（详见 `tasks.md` 组 11）。
- **BREAKING**：`and-worktree-governance` 能力重命名（采用声明与指针迁至 `and-local-governance`）；其行为边界改变——feature 态固化移出、feature→master 合并移出、遇 feature 态脏对象保留报告。

## Capabilities

### New Capabilities
- `and-verify`: feature 侧的开发后验证能力——固化工作、同步主干、冲突解决、部署到目标环境、按分层测试、生成测试报告、推送可合并分支。
- `and-integrate`: master 侧的集成收口能力——合并门禁判定、feature→master 合并、推送 master、变更归档、master 收口提交（M 链）。
- `and-local-governance`: 本地环境看管能力——worktree/分支/会话的盘点、游离态固化、清理、回收与报告（原 `and-worktree-governance` 收窄并改名）。

### Removed Capabilities
- `and-worktree-governance`: 重命名为 `and-local-governance`（skill 名与能力名保持一致）；采用声明与指针迁移到新能力。其原「合并能力采用声明」由 `and-integrate` 承接。

## Impact

- **skills/**：新增 `skills/and-verify/`、`skills/and-integrate/`；`skills/and-worktree-governance/` 重命名为 `skills/and-local-governance/` 并收窄（`references/governance-standards.md` 按域拆分）。
- **共享引擎 `skills/_shared/`**：四类对象盘点分属两 skill 消费；合并门禁检查（`worktree_merge_check.py`）归 `and-integrate`。
- **openspec/**：新增 `specs/and-verify`、`specs/and-integrate`、`specs/and-local-governance`；移除 `specs/and-worktree-governance`（归档时以 REMOVED + ADDED 落地，避免能力改名冲突）。
- **规范引用**：`AGENTS.md`、`norms/AGENTS-docs.md` §1.8、`norms/AGENTS-openspec.md`（归档钩子）、`norms/agents-defaults.yaml`、`openspec/specs/andops-cli/spec.md`（举例）中对治理 skill 的指针同步为 `and-local-governance`。
- **CLI**：`cli/` 按 `skills/` 目录自动派生 command；改名后 `and update` 自动生成新 command 并 prune 旧项（registry 无需手改）。
- **不涉及**：`and-*` 审计类 skill 行为、应用程序代码。
