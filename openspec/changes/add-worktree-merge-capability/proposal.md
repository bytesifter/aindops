# Proposal

## Why

治理 skill `and-worktree-governance` 当前把 feature→master 合并划为审核能力（人守出口）：只标注「待合并（建议交审核）」，不执行合并，归档也因此被卡住（归档要求分支已合并）。这使 change 生命周期在「complete → 合并 → 归档 → 清理」之间存在一个必须人工介入的断点。本 change 把合并能力并入治理：由治理在**门禁通过后自动执行** feature→master 合并，让 complete change 在单次治理中走完 合并 → 归档 → 清理 全生命周期。

## What Changes

- **治理 skill 增加 feature→master 自动合并**：`and-worktree-governance` 对 `pending_merge` 对象在合并门禁通过后自动执行 `feature→master merge`（替代现状「只标注待合并、交审核」）。
- **合并门禁前移（检查与动作分离）**：归档 5 项前置检查中可前移的质量判据（三类任务勾选 / 文档差异 / config 一致性）前移到**合并门禁**，在 **feature worktree** 侧执行（读 feature 产物：specs/design/tests/报告）；归档**动作**（`openspec archive`）仍在 master、合并之后执行，openspec 工具原生校验作为第二道防线。第 5 项「master 分支」属归档动作位置约束，不前移。
- **新增测试完整性判据（G3）**：合并门禁增加「计划承诺 → 报告兑现」判定——按 change 测试计划（`dev-notes/test-plans/<feature>/`）声明的层级，对照测试报告（`dev-notes/test-reports/<feature>/`）逐层校验「声明需要的层有报告且 0 失败」。测试报告缺失是该有的没有 → 阻断合并。
- **报告新增「未合并原因」**：治理报告区分「自动已合并」与「未合并 + 为什么」；未合并原因只列门禁拦下的质量类原因（测试报告缺失 / 任务未勾完 / 文档豁免失效 / config 不一致），skill 能自愈的 git 状态类（未推送 / 未提交 / 游离）由固化链自动处理，不进原因区。
- **e2e 按需豁免由 change 测试计划声明决定**：门禁不硬编码「e2e 豁免」；测试计划声明需要 e2e 而报告缺失 → 阻断，声明不需要 → 不拦。
- **归档后移至合并之后**：治理 Step 时序从「归档 → 固化 → 合并(交人工)」重构为「固化(自愈) → 合并门禁(检查) → 合并 → 归档 → master 提交 → 清理」。

## Capabilities

### New Capabilities

无：不引入新 capability，合并能力并入现有 `and-worktree-governance`。

### Modified Capabilities

- `and-worktree-governance`：spec 采用声明中的行为描述由「合并 feature→master 划出」更新为「治理门禁自动合并」；行为正文仍维护在 skill 内部 `references/governance-standards.md`（遵循 spec「行为标准变更不同步 spec」的指针原则，spec 不复制行为正文）。

## Impact

- `skills/and-worktree-governance/SKILL.md`：执行步骤新增合并门禁 + 自动合并，时序重排（归档后移）。
- `skills/and-worktree-governance/references/governance-standards.md`（行为标准唯一权威）：§七 合并边界重写为门禁自动合并；新增 G3 测试完整性判据；报告要求更新。
- `skills/and-worktree-governance/references/report-template.md`：「待合并（建议交审核）」区改为「未合并（原因）」区。
- `skills/_shared/worktree_classify.py` + `references/classify-contract.md`：`pending_merge` 判定增加原因字段（`reasons`），区分可自愈 / 阻断原因。
- `skills/_shared/`：新增合并门禁检查（G3 测试完整性判定）的共享模块（若判据需确定性检查）。
- `norms/AGENTS-openspec.md`：归档钩子表（§三 openspec-archive-change 阶段）与归档时机（§六）随「检查前移」修订。
- `norms/AGENTS-test.md`：不改正文（§3.2「未执行阶段不阻塞其他阶段」保持为文档产物层规则）；若需明确「计划承诺→报告兑现」口径，仅作指针性引用。
- `openspec/specs/and-worktree-governance/spec.md`：采用声明描述更新（合并边界措辞）。
- 无依赖与数据迁移；不改变 master worktree 自保护。
