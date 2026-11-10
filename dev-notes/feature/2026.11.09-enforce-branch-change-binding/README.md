# 迭代索引：enforce-branch-change-binding

合并门禁机械断言「分支绑定基数」（分支携带 change 数 ≤ 1，fail-closed），使 `AGENTS-openspec.md` 幂等键与绑定判定的 1:1 假设从「写了没人查」变为确定性拦截并左移到准出；随车落审计种子 S3（收口报告声称对树核对 + 冻结文件历史快照语义）。

- 迭代产物：`openspec/changes/enforce-branch-change-binding/`（proposal / design / tasks）
- 上游：`norms/AGENTS-openspec.md` §六（幂等键与绑定判定）、`skills/_shared/worktree_branch_changes.py`（口径单一权威）、`dev-notes/analysis/gate-material-alignment/README.md` §11.2（种子 S3）

## 在途分支绑定预检（apply 首步，2026-11-09）

以 `worktree_branch_changes.py` 口径（命名 ∪ 三点 diff ∪ 工作树未提交/未跟踪）实测两个在途分支（判定脚本与口径取本 worktree 引擎，`git -C` 锁定各分支 worktree）：

| 分支 | 关联 change 集 | 基数 | 结论 |
|------|----------------|------|------|
| `feature/converge-dev-notes-strata` | converge-dev-notes-strata | 1 | 无绑定违规 |
| `feature/define-audience-faces-converge-templates` | define-audience-faces-converge-templates | 1 | 无绑定违规 |

义务向前生效不触发拆分：两分支基数均为 1，无未处置违规。

---

**分支**：feature/enforce-branch-change-binding
**批次**：2026.11.09
