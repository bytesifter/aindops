# Proposal

## Why

盘点的目标机分支面只按 `refs/heads` 投影（`worktree_inventory.py` 的 `fetch_target_branches`：`for-each-ref refs/heads` → `worktree_attached`），detached 工作树与「非工作树目录」不在任何投影里，于是它们的残留既不可见也不进候选。F-85 实测：目标机 `git worktree list` 多出 3 棵 detached 树（`converge-dev-notes-strata` / `master-t2-20261115-001218` / `master-t2-20261115-103758`，dirty 22–31 件）与 2 个非工作树目录（`worktrees/andops/dev-notes`、`worktrees/andops/feature`），而治理报告的「已合并载体残留」只列 20 棵分支承载树——未枚举的对象无法进入废弃授权，回收候选面系统性失真。

## What Changes

- 目标机侧投影补两类对象：**detached 工作树**（`git worktree list --porcelain` 中无 `branch` 行者）与**非工作树目录**（`~/.andops/worktrees/<project>/` 下不在 worktree 注册表内的子目录）。
- 新增盘点字段 `target_worktrees`（含 `path` / `branch` / `detached` / `head_sha` / `locked` / `prunable` / `dirty_files` / `machine`）与计数投影 `target_worktree_summary`；`unobserved:<reason>` 三态沿用（[禁止] 用空集冒充）。
- 治理报告稳定小节补「目标机游离工作树（detached / 非工作树目录）」；C 表按 A 表 `target-worktree` 投影逐对象落行（`identity_kind = path`）。
- **A 表 identity 口径泛化**：`skills/_shared/references/lifecycle-object-contract.md` A 表 `target-worktree` 的 `identity_pattern` 由 `~/.andops/worktrees/<project>/<branch>` 改为 `~/.andops/worktrees/<project>/<worktree-name>`——detached 树没有 `<branch>` 可填，现措辞装不下它；对象语义与 `object_type` 均不变，只把写窄的占位符泛化（裁决 A，见 design D5）。
- 契约面：`skills/_shared/references/inventory-contract.md` 数据面增该字段与记因口径；`skills/and-env-tidy/references/governance-standards.md` 沿用交办口径（不改删除归属）。
- 复用同一 ssh 轮次：现有脚本已取 `worktree list --porcelain`，本 change 只把该面板的未用部分投影出来，不新增远端往返。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_inventory.py`（`fetch_target_branches` → 面板解析扩展 + 新字段 + 计数投影）
- `skills/_shared/tests/test_worktree_inventory.py`（新增 detached / 非工作树目录用例）
- `skills/_shared/references/inventory-contract.md`（数据面与记因口径）
- `skills/_shared/references/lifecycle-object-contract.md`（A 表 `target-worktree` 的 `identity_pattern` 泛化；`object_type` 不变）
- `skills/_shared/templates/governance-report.md`（稳定小节）
- 台账承接：F-85

## 上游引用

- 愿景：`docs/charter.md` §七（环境环）
- 架构：`docs/architecture/lines/environment.md`、`docs/architecture/system-model.md`
- 契约：`skills/_shared/references/lifecycle-object-contract.md`（A 表 `target-worktree`）、`docs/reference/contracts/reclaim.md`
- 规范：`norms/AGENTS-deploy.md` §八（目标机盘点口径）
