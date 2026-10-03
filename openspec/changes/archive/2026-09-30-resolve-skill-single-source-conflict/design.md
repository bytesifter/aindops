# Design

## Context

`feature/consolidate-governance-standard` 合并 master 后处于冲突态：3 个 unmerged 文件 + 2 个 and-* 复活残留 + `_shared` 待清理。动机见 proposal.md — Why。本设计记录冲突解决的关键决策与依据。

**当前 merge 状态（已核实）**：

```
unmerged (3):
  .opencode/skills/and-worktree-governance/SKILL.md               UU both modified
  .opencode/skills/and-worktree-governance/references/norm-extraction.md  UD deleted by them
  openspec/specs/and-worktree-governance/spec.md                  UU both modified

复活残留 (master tree 17f7531 带回过 8c3c37f 已删文件):
  .opencode/skills/and-worktree-governance/references/report-template.md
  .opencode/skills/and-norm-audit/references/audit-dimensions.md

master 意图 (and-skills-single-source 8c3c37f):
  删除 .opencode/skills/ 下 6 个 and-* 目录 + _shared 4 项
  保留 _shared 中 worktree_ops_gate.py / skill_cache.py
```

## Goals / Non-Goals

**Goals:**
- 解决全部 unmerged 冲突，merge 提交可完成
- 消除 and-* 双份副本（单一来源 = `skills/`），含复活残留
- 保留本分支「治理标准收进 skill 内部」的指针化 spec
- 修订 `consolidate-governance-standard-into-skill` 规划产物中方向反转的任务 5.1

**Non-Goals:**
- 不修改 `skills/_shared/`（唯一权威源，本分支已同步）
- 不追溯修改 master 已归档/已删除的历史（8c3c37f 之前的旧版本不回补）
- 不改变 and-worktree-governance 行为契约（skip_specs: true）
- 不处理其他 4 个已正常删除的 and-*（design-system / implementation / openspec-upstream / validate-article，staged D 已完成）

## Decisions

### D1: 冲突文件按「master 单一来源 + 本分支指针化」双原则裁决

| 文件 | 冲突 | 裁决 | 依据 |
|---|---|---|---|
| `.opencode/skills/.../SKILL.md` | UU | 删除 | master 意图删 6 个 and-*；本分支不应再往副本写 |
| `.opencode/skills/.../norm-extraction.md` | UD | 删除 | master 已删（deleted by them），本分支修改作废 |
| `openspec/specs/.../spec.md` | UU | 保留本分支（--ours） | 指针化是本分支核心产出；master 侧是旧完整版 |

- 备选：保留 `.opencode/skills/` 副本 → 否决（违背 master 单一来源化，回到双版本路由不确定的老问题）

### D2: 复活残留一并删除

`report-template.md`、`audit-dimensions.md` 是 8c3c37f 已删、被 17f7531 merge 带回来的文件——它们是 master 删除意图的「回归」，非有意保留。随单一来源化一并清除，使 `.opencode/skills/` 回到 8c3c37f 后的干净状态。

### D3: `_shared` 保留边界按依赖分析

- 删除：worktree_gate.py / worktree_classify.py / worktree_inventory.py / references/（仅 and-* 引用，and-* 从 skills/ 加载后不再需要）
- 保留：worktree_ops_gate.py / skill_cache.py（openspec-apply/new/propose 官方 skill 依赖；and-worktree-governance 执行 openspec 行为时也使用 worktree_ops_gate.py 门禁）

### D4: 规划产物同步修正

`consolidate-governance-standard-into-skill/tasks.md` 任务 5.1「同步 .opencode/skills 副本」与 master 单一来源化矛盾 → 反转为「删除 .opencode/skills 副本」。作为 merge 揭示的设计修正记录，供该 change 后续 apply 时参照。

## Risks / Trade-offs

- **[风险] `.opencode/skills/` 与 `skills/` 再次漂移** → 缓解：单一来源化后 and-* 只从 `skills/` 加载，`.opencode/skills/` 不再承载 and-*，漂移面收敛到 openspec-* 官方 skill；同步机制留待后续 change
- **[风险] 删除后某处仍引用 `.opencode/skills/and-*` 路径** → 缓解：删除后全仓 grep 验证零引用（对 and-worktree-governance / and-norm-audit / _shared 待删文件）
- **[权衡] spec.md 指针化依赖 `skills/` 内 standards**：若该文件未来被移出 skill，指针失效 → 可接受，standards 已随 skill 分发且是唯一权威

## Migration Plan

1. 解决 3 个 unmerged（git rm × 2 + checkout --ours × 1）
2. 删除复活残留（git rm × 2）
3. 清理 `_shared`（git rm × 3 + git rm -r references/）
4. 修订 `consolidate-governance-standard-into-skill/tasks.md` 任务 5.1
5. 全仓 grep 验证无 `.opencode/skills/and-*` 残留引用
6. `git add -A` + commit（merge 完成，message 引用单一来源化依据）
7. 回滚路径：merge 冲突态可用 `git merge --abort` 回到合并前分支状态

## Open Questions

无（决策均已核实事实支撑，无待定项）。
