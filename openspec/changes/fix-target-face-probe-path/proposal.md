# Proposal

## Why

盘点引擎的目标机取数面自 `rename-aindops-surface`（2026-12-01）起**每轮全空但记 `observed`**：repo 路径按 `_project_namespace` 派生为 `~/.andops/repos/<namespace>.git`，而目标机实际仓目录名仍是 `andops.git`（namespace 已改为 `aindops`），`git -C` 必然失败；同时整段 ssh 脚本以 `echo` 收尾，ssh rc 恒为 0，git 失败被吞。结果是「目标机分支残留（无主）」等乙 / 丙档候选系统性缺失，且以空集冒充已观测，治理报告不可复核。

## What Changes

- **repo 定位**：不再由 namespace 拼路径。改为「声明优先 → 实存探测兜底」：先按目标机声明（若声明面存在 repo 字段）取根，否则依次探测 `~/.aindops/repos/<repo>.git`、`~/.andops/repos/<repo>.git`（旧根保留兼容），并用 `git -C <repo> rev-parse --is-bare-repository` 验证；全部不中记 `unobserved:repo-not-found`。
- **面板逐段失败显式化**：ssh 脚本三段（refs / worktree list / ls）各自尾带哨兵 rc（`echo <MARK>-rc=$?`），解析逐段 rc；某段失败只把该面记 `None` + 记因，其余面照常返回。
- **source 三态**：`observed`（三面全成）／`partial:<faces>`（部分面失败）／`unobserved:<reason>`（整体不可达）；`branches` / `worktrees` 失败面必须为 `None`，[禁止] 用 `[]` 冒充空集。
- **测试**：补「repo 不存在但 ssh rc=0」「git 段失败但末段 echo 成功」「实存探测命中旧根 / 新根」三类用例；现有 ssh 整体失败用例保持。
- **非 BREAKING**：`fetch_target_side` 返回结构保留 `source` / `branches` / `worktrees` / `summary`，新增逐面 rc 与 reason 字段；消费方按 `source` 前缀分支即可。

## Capabilities

无 spec 变更（本仓 `openspec/` 不设 specs，`.openspec.yaml` 置 `skip_specs: true`，见 `AGENTS.md` §六.9）。行为面权威落 `skills/_shared/worktree_inventory.py` 的 `fetch_target_side` 与其测试；契约口径（`source` 枚举 / 空集语义）以 `skills/_shared/references/inventory-contract.md` 为准，若该文件记录 source 枚举则在实现阶段同步。

## Impact

- `skills/_shared/worktree_inventory.py`（含 `.dsh/skills/` 镜像）：`fetch_target_side`、新增 repo 定位与面板 rc 解析函数。
- `skills/_shared/tests/test_worktree_inventory.py`：新增 / 调整目标机用例。
- 下游消费面只读：`aind-env-tidy`（治理报告「目标机分支残留」小节）、`aind-worktree-audit`、`aind-feature-admit`（回收前置复核）。
- 不做：目标机双根迁移（D-47 `unify-andops-home-root`）、目标机 stash 盘点（F-158 已交付）、本地面取数改造。
