# Proposal

## Why

`and-worktree-governance` skill 的治理标准目前三处重复维护——`norms/AGENTS-worktree-governance.md`（规范层，`[必须]` 模态）、`skills/and-worktree-governance/SKILL.md`（执行层，SHALL 模态）、`openspec/specs/and-worktree-governance/spec.md`（契约层，SHALL+Scenario）。同一套判定规则三份正文、两套权威（规范抽取 vs 以 spec 为准）、强度不一，违反体系元规则 §六.7「主题单一权威」，且 `AGENTS-worktree-governance.md` 残留 SHALL 违反 §六.3。更关键的是：skill 运行时依赖项目 norms（规范 + 默认值），复制到其他项目即因规范缺失卡死，无法作为可分发 skill 闭环。

## What Changes

- **新建** `skills/and-worktree-governance/references/governance-standards.md`：承载治理标准唯一权威正文（双信号模型 / 固化 / 清理 / 回收 / change 门控 / 合并边界 / 停止纪律 / 报告要求），从 `norms/AGENTS-worktree-governance.md` 迁移并统一为 `[必须]/[禁止]/[推荐]` 模态。
- **删除** `norms/AGENTS-worktree-governance.md`：治理标准是 skill 私有执行标准，非横切规范，从规范体系移除。
- **修改** `skills/and-worktree-governance/SKILL.md`：治理标准权威源指向 `references/governance-standards.md`（skill 内部闭环），不再经 `AGENTS.md` §二 抽取外部规范；默认值改为 skill 内置兜底 + 执行时手动输入覆盖（`session_idle_days` 默认 15、报告目录默认 `dev-notes/governance`），不再依赖 `agents-defaults.yaml`。
- **重写** `skills/and-worktree-governance/references/norm-extraction.md`：由「运行时抽取外部规范」改为「skill 内部标准引用」说明。
- **修改** `AGENTS.md` §二：触发层移除 `AGENTS-worktree-governance.md` 条目，改为指向 skill 内标准（或直接移除该层项）。
- **修改** `norms/AGENTS-docs.md` §1.8：引用治理标准处改指 skill 内 `references/governance-standards.md`。
- **修改** `openspec/specs/and-worktree-governance/spec.md`（方案乙）：瘦身为指针声明——保留 capability 存在性，正文改为「本项目已采用 and-worktree-governance skill，行为标准唯一权威见 skill 内部 `references/governance-standards.md`」，不再重复 17 条需求正文。
- **修改** `norms/agents-defaults.yaml`：移除 `worktree_governance` 段（默认值已内置 skill）；或保留但标注「仅本项目覆盖用，skill 不再依赖」。
- **同步** `.opencode/skills/` 副本（`and-worktree-governance/` 与 `_shared/`）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `and-worktree-governance`: 行为标准唯一权威从「项目 norms + spec」迁移到「skill 内部 references/governance-standards.md」；spec.md 由 17 条完整需求瘦身为指针声明；默认值由外部 `agents-defaults.yaml` 改为 skill 内置 + 执行时输入覆盖。

## Impact

- **规范体系**：`norms/` 减少一个文件；`AGENTS.md` §二 触发层、`AGENTS-docs.md` §1.8 引用改向；`agents-defaults.yaml` §worktree_governance 段移除或标注。
- **skill**：`skills/and-worktree-governance/` 新增 `references/governance-standards.md`，SKILL.md 与 norm-extraction.md 重写；`.opencode/skills/` 副本同步。
- **openspec**：`openspec/specs/and-worktree-governance/spec.md` 指针化（行为变更，需 delta spec）；归档于 archive/ 的历史 change 产物不追溯修改。
- **可移植性**：skill 复制到其他项目后自包含运行（标准 + 默认值均在 skill 内部），不再依赖项目 norms/agents-defaults.yaml。
- **无代码/API 变更**：`skills/_shared/` 判定模块（inventory/gate/classify）逻辑不变，仅标准引用来源变化。
