# Proposal：撤出指纹排除面改动，回归准入基线

## Why

本批在 2026-11-21 合并 master 后的真实处境（均为实测）：

- **两面门禁都红**：同一棵合并后树 `7405cca3`，master 引擎期望指纹 `e4daaf0`、分支引擎期望 `a2cdfab`，而三份证据仍记 `901f4ce`（取证于 `6ed96a38`，其后合并了 77 个提交）。准入侧 `and-feature-admit` 的硬条款是「门禁未过 → [禁止] 合并」。
- **根因是门禁设计缺陷，不是本分支实现错**：指纹 = f(被测树, 引擎排除面)，而证据只记结果哈希、不记口径；任何改动排除面的 change 都无法在旧口径下被验证（自指），且引擎把「不可比」压成「证据缺失 / 过期」两类报错。形式化与实测记录见本轮 [qualify-report.md](../../../dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/test-reports/qualify-report.md) 的「已知缺陷记录（2026-11-21 追加）」。
- **缺陷修复属独立一轮**：需同时改证据 schema（`fingerprint_scheme`）、门禁比较语义（新增「不可比」第三态）与 gate-changing change 的 bootstrap 通道。它不应阻塞本批另外两个已完成的事项：`upgrade-session-delete-channel`（F-94）与 `converge-unclean-target-worktree-reclaim`（F-38）。

## What Changes

- **回退实现面三处到 master 基线**：`skills/_shared/worktree_merge_check.py`（`FINGERPRINT_EXCLUDES` 与上方注释块）、`skills/_shared/tests/test_worktree_merge_check.py`（本批新增用例与改写的断言）、`norms/AGENTS-test.md` §3.2 代码指纹段。回退后分支引擎与 master 引擎同口径（5 段排除面），指纹恢复可比。
- **撤出 change `converge-fingerprint-exclude-face`**：删除其 change 目录；迭代 `README.md` 页脚 `**change 清单**` 重声明为「会话通道 + 演练 + 本 change」；三件套把 R-1 / R-2 移入「已撤出」段并同步 design / test-plan。删除的工件在 git 历史（`06387278`、`69fa0702`）可完整还原——规避 D-22 所述「手工删除导致未入库内容永久丢失」的风险。
- **台账回写（master 侧，交 `and-workitem-register`）**：F-93 / F-79 由 `已派发(converge-fingerprint-exclude-face)` 回 `待修`、清空承接记录；并**新登记一条问题项**承接本缺陷（或并入 F-67 的既有裁决），[禁止] 只留在报告里。
- **按回退后的树重新取证**：经标准入口重跑 unit（`andops` + `cli`）与 static，使 `summary.json` 记录合并后树指纹；取证后冻结除 `test-reports/` 之外的树。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9）。

### Modified Capabilities

- 无。

## Impact

| 面 | 落点 |
|---|---|
| 实现回退 | `skills/_shared/worktree_merge_check.py`、`skills/_shared/tests/test_worktree_merge_check.py`、`norms/AGENTS-test.md` §3.2；`.dsh/skills` 镜像同步 |
| change 工件 | 删除 `openspec/changes/converge-fingerprint-exclude-face/`；迭代 `README.md` 页脚、`requirements.md`（R-1 / R-2 移段）、`design.md`、`test-plan.md` |
| 台账 | `dev-notes/issues.md` 的 F-93 / F-79 状态与去向（master 侧写）与新缺陷项 |
| 证据 | `dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/test-reports/` 重取 |
| 下游 | 无（本次只回退尚未合并的实现，不改变对外契约与版本） |
