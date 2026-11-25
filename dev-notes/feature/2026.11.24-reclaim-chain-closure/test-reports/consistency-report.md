# 一致性核对报告（change ↔ 代码）

- 时间：2026-11-24 17:55
- 分支：`feature/reclaim-chain-closure`
- 代码指纹：`c512be354ae3…`（工作树 `9c8a887a`）
- 范围：6 条 change 的 tasks 验收项 ↔ `master...HEAD` 实际改动

## 逐条核对

| change | tasks 声称 | 代码/skill 证据 | 结论 |
|---|---|---|---|
| fix-dsh-scan-miss-reason | 枚举面 + 记因 | `skills/_shared/dsh_source.py`（全域前缀归属）、`dsh_sessions.py`（`orphan-dirs` / `skipped`）、`worktree_inventory.py` 传 `project_root` | 一致 |
| scan-target-stash-inventory | 双源 + 三态 + 判据修正 | `worktree_inventory.py`（`fetch_target_stashes` / `_stash_files` / `_reachable_objects` 排除 `refs/stash`）、`data_plane.py`（子源聚合） | 一致 |
| enumerate-target-detached-worktrees | detached / 非注册 / 三态 / identity | `worktree_inventory.py`（`_parse_worktree_records` / `fetch_target_side` / `_target_worktree_summary` / 过滤面登记）、`lifecycle-object-contract.md` A 表 `<worktree-name>` | 一致 |
| fix-target-reclaim-baseline | 基线对齐 + 两态归因 | `integration-standards.md` §五.1、`discard-standards.md` §五 / §八 | 一致 |
| close-residue-ref-loop | 授权单元 + 候选面 | `discard-standards.md` §五 / §八、`integration-standards.md` §五、`governance-report.md` 候选节 | 一致 |
| create-lifecycle-json-at-qualify | C 实例门禁 + 本轮实例 + 标准同步 | `worktree_merge_check.py`（`lifecycle_instance` / `judge` 接入）、`test_worktree_merge_check.py` 4 例、`and-feature-qualify/SKILL.md` 义务段、`verify-standards.md` 第 12 门、`lifecycle.json` 14 行 | 一致 |

## 判定

- **带 `<file>:<lines>` 证据的 CRITICAL：0** → 不触发停止条件（`closeout-orchestration.md` §一 语义面）。
- 非 CRITICAL findings：4 条（目标机 stash `base_branch` 正则不一致；两条回归路径未触发；`wait --job` 对已收证句柄挂死），已记入验证报告「实施发现」。

**最后更新**：2026-11-24
**版本**：0.2.0
