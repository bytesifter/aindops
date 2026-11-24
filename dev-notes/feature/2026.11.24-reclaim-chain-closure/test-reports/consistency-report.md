# 一致性核对报告（change ↔ 代码）

- 时间：2026-11-24 15:33
- 分支：`feature/reclaim-chain-closure`
- 代码指纹：`e5a1c94b1b7c65c1342aa0c2b7208bd12b5c56ddcd92911aec80c451f84c87aa`
- 范围：5 条 change 的 tasks 验收项 ↔ `master...HEAD` 实际改动

## 逐条核对

| change | tasks 声称 | 代码/skill 证据 | 结论 |
|---|---|---|---|
| fix-dsh-scan-miss-reason | 枚举面 + 记因 | `skills/_shared/dsh_source.py`（project_session_dirs 全域前缀）、`dsh_sessions.py`（`orphan-dirs` / `skipped` / `_under`）、`worktree_inventory.py` 调用点传 `project_root` | 一致 |
| scan-target-stash-inventory | 双源 + 三态 + 判据修正 | `worktree_inventory.py`（`fetch_target_stashes` / `_stash_files` / `_reachable_objects` 排除 `refs/stash`）、`data_plane.py`（stashes 子源聚合） | 一致 |
| enumerate-target-detached-worktrees | detached/非注册/三态/identity | `worktree_inventory.py`（`_parse_worktree_records` / `fetch_target_side` / `_target_worktree_summary` / `FILTER_TYPES` / `_SUMMARY_FACES`）、`lifecycle-object-contract.md` A 表 `<worktree-name>` | 一致 |
| fix-target-reclaim-baseline | 基线对齐 + 两态归因 + authorized 复用 | `skills/and-feature-admit/references/integration-standards.md` §五.1、`skills/and-feature-discard/references/discard-standards.md` §五 / §八 | 一致 |
| close-residue-ref-loop | 授权单元 + 候选面 + 成员四态 | `discard-standards.md` §五 / §八、`integration-standards.md` §五、`skills/_shared/templates/governance-report.md` 候选节 | 一致 |

## 判定

- **带 `<file>:<lines>` 证据的 CRITICAL：0** → 不触发停止条件（`closeout-orchestration.md` §一 语义面）。
- 非 CRITICAL findings：2 条（目标机 stash `base_branch` 正则不一致；两处回归路径未触发），已记入验证报告「实施发现」。

**最后更新**：2026-11-24
**版本**：0.1.0
