# Proposal

## Why

`feature/consolidate-governance-standard` 分支在合并 master 时产生冲突：master 侧已通过 `and-skills-single-source`（提交 8c3c37f）删除 `.opencode/skills/` 下全部 and-* 僵尸副本，确立 `skills/` 为唯一权威源；但 master 后续 merge（17f7531）将 `cleanup-userlevel-skill-residue` 分支合入时，基于删除前旧 master 的 and-* 文件被部分「复活」（and-worktree-governance/SKILL.md、report-template.md、and-norm-audit/audit-dimensions.md）。本 change 解决该冲突：认同 master 单一来源化决策，清除复活残留，同时保留本分支「治理标准收进 skill 内部」的指针化 spec，避免当前迭代内容与 master 内容重复并存。

## What Changes

- **删除** `.opencode/skills/and-worktree-governance/` 副本（SKILL.md / norm-extraction.md / report-template.md / governance-standards.md）：跟随 master 单一来源化，and-* 从 `skills/` 唯一加载。
- **删除** `.opencode/skills/and-norm-audit/references/audit-dimensions.md`：master 已删的 and-norm-audit 复活残留。
- **清理** `.opencode/skills/_shared/`：删除仅被 and-* 引用的 worktree_gate.py / worktree_classify.py / worktree_inventory.py 与 references/ 契约；**保留** worktree_ops_gate.py / skill_cache.py（openspec-* 官方 skill 依赖，且 and-worktree-governance 执行 openspec 行为时使用）。
- **保留** `openspec/specs/and-worktree-governance/spec.md` 的指针化版本（本分支 `consolidate-governance-standard-into-skill` 的核心产出，master 侧为旧完整版）。
- **修订** `openspec/changes/consolidate-governance-standard-into-skill/tasks.md`：任务 5.1 由「同步 .opencode/skills 副本」反转为「删除 .opencode/skills 副本」，如实记录 merge 揭示的设计修正。

## Capabilities

### New Capabilities

无（纯 git 冲突解决 + 文件清理，不引入新行为契约）。

### Modified Capabilities

无（skill 行为契约不变；`skip_specs: true` 已声明）。

## Impact

- **`.opencode/skills/`**：恢复 `and-skills-single-source` 后的干净状态——仅保留 openspec-* 官方 skill 与 `_shared` 保留文件（worktree_ops_gate.py / skill_cache.py），and-* 全部从 `skills/` 唯一加载。
- **`skills/`（权威源）**：`skills/and-worktree-governance/` 完整保留（治理标准收内部 + 指针化 spec 是本分支产出），不受冲突影响。
- **openspec**：`openspec/specs/and-worktree-governance/spec.md` 指针化声明保留；规划产物 tasks.md 任务 5.1 方向修正。
- **无行为契约/代码逻辑变更**：仅目录结构与规划产物调整。
