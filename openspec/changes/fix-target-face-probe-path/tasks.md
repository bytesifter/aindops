# Tasks

## 1. 探针协议改造（`skills/_shared/worktree_inventory.py`）

- [x] 1.1 把 `fetch_target_side` 的单段脚本改为三段哨兵协议（每段 `echo <MARK>` → 命令 → `echo "<MARK>-rc=$?"`），新增 `_parse_panel_rc(out, mark)`；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -k "target"` 通过，且旧用例 `test_target_branches_ssh_failure_recorded` 仍绿。
- [x] 1.2 新增 `_resolve_target_repo(remote, coords)`：在**一次** ssh 内探测根 × 仓名候选（`~/.aindops`、`~/.andops` × `aindops`、`andops`），命中判据 `test -d` + `git -C … rev-parse --is-bare-repository`；返回 `{root, repo_name, repo_path, worktrees_root, candidates}`，全不中返回 `None`；验证：新增单测覆盖新根命中 / 旧根命中 / 全不中三态。
- [x] 1.3 `source` 改三态并新增 `faces`：`observed`（三面全成）/ `partial:<faces>` / `unobserved:<reason>`；失败面 `branches` / `worktrees` 置 `None`；验证：单测断言新三态取值，`check_env_inventory_contract.py`（若存在）绿。
- [x] 1.4 worktree 目录前缀改由（根, 仓名）派生（不再用 namespace），保持 `registered_paths` 前缀对齐逻辑；验证：`test_fetch_target_side_worktrees_detached_and_unregistered` 泛化后通过。
- [x] 1.5 更新 `fetch_target_side` docstring 与 `source` 枚举说明；若 `skills/_shared/references/inventory-contract.md` 记录了 `source` 枚举 / 空集语义则同步（`grep -n "source" skills/_shared/references/inventory-contract.md`）；验证：`python skills/_shared/tests/check_contracts.py` 绿。

## 2. 测试补齐（`skills/_shared/tests/test_worktree_inventory.py`）

- [x] 2.1 新增「repo 不存在但 ssh rc=0」用例：refs 段 rc≠0 → `branches is None`、`source` 含 `refs`；验证：该用例单跑通过。
- [x] 2.2 新增「git 段失败但末段 echo 成功」用例（复现现行 bug）：断言不再产出 `branches == []`；验证：单跑通过。
- [x] 2.3 新增「探测命中旧根 / 新根」两用例：`probe.repo_candidates` 留痕、worktrees 前缀与命中根一致；验证：单跑通过。
- [x] 2.4 保留并复核「ssh 整体不可达」用例语义（`unobserved:ssh-failed:` 前缀不变）；验证：`-k ssh_failure` 通过。

## 3. 同步与回归

- [x] 3.1 同步 `.dsh/skills/_shared/worktree_inventory.py` 镜像（若仓内走 `local_copy_sync`）；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 绿。
- [x] 3.2 跑全量相关测试：`python -m pytest skills/_shared/tests/test_worktree_inventory.py skills/_shared/tests/test_env_inventory_contract.py`；验证：0 failed。
- [ ] 3.3 交付面复核：`aind-env-tidy` 一轮只读跑通，目标机三面 source 不再全 `observed` 假绿（无目标机可达时记 `unobserved` 并带因）；验证：治理报告「目标机分支残留」小节有非空 `source` 记因。

## Workflow follow-up

- 实施顺序：本 change 在 D-47（`unify-andops-home-root`）之后（迭代 README）；分支需 rebase 到含 D-47 的 HEAD 后重跑目标机用例。
- 合并后由 `aind-env-tidy` 重测目标机三面，对照 `dev-notes/governance/20261128-223600/report.md` 的 100 条基线（F-187 原验收条件），差异记入治理报告。
