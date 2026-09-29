# Proposal

## Why

治理 skill 把 openspec change 当纯只读数据源（盘点状态做门控），但 change 生命周期的终点——归档——完全不在治理范围内，依赖人工执行。而归档规范（`AGENTS-openspec.md` §五）要求归档必须在 master 分支执行，治理恰好在 master worktree 执行（门禁 G1），两者天然契合。治理补齐归档动作后，change 生命周期可在治理内闭环：complete → 归档 → spec 合并 → 分支清理。

## What Changes

- **新增** change 归档执行能力：治理盘点时发现 complete 状态 change，若其关联分支已合并 master（或无关联分支），SHALL 执行 openspec 归档流程（`openspec archive`，走 openspec 原生流程含归档前 5 项钩子检查）。
- **分支门控**：change complete 但关联分支未合并 master → 不归档，标注「待合并（建议交审核）」，与既有 pending_merge 语义一致。
- **归档产物纳入 master 提交链**：归档产生的工作区改动（change 移入 archive/ + spec 合并进主 spec）纳入「master 工作区提交」M 链收口提交。
- **前置检查**：归档前执行 `AGENTS-openspec.md` §二 归档阶段的全部 5 项钩子检查（三类任务完成 / 文档验证 / config.yaml 目录结构一致 / config.yaml 协议技术栈一致 / master 分支），master 分支项由治理门禁天然满足。

## Capabilities

### New Capabilities

<!-- 无：不引入新 capability，全部落在既有 and-worktree-governance 行为契约内 -->

### Modified Capabilities

- `and-worktree-governance`:
  - ADDED「change 归档执行」需求（complete + 分支已合并 → 走 openspec 归档流程，5 项前置检查，产物纳入 M 链）
  - MODIFIED「master 工作区提交」需求（触发源扩展：除工作区脏外，归档产生的 spec/change 目录变更同样纳入提交链）

## Impact

- `openspec/specs/and-worktree-governance/spec.md`：新增/修改需求（行为契约）
- `norms/AGENTS-worktree-governance.md`：新增归档触发口径，引用 `AGENTS-openspec.md` §二 归档钩子表
- `skills/and-worktree-governance/SKILL.md`：新增归档步骤（Step 5 前置或独立 Step），调用 `openspec archive` + 5 项检查
- `skills/and-worktree-governance/references/report-template.md`：报告增加「归档」小节
- `skills/_shared/worktree_inventory.py` / `worktree_classify.py`：`changes` 数据已有 name/status，归档判定可复用 `correlations.change_to_branch`（分支合并状态）——预计仅 classify 判定增强，不新增数据源
- `norms/AGENTS-openspec.md`：不改（归档钩子表已是权威源，治理侧引用）
