# 集成验证证据：wire-ledger-push-after-append

**change**：`wire-ledger-push-after-append`（台账 F-176）
**迭代**：2026.11.29-inflight-ledger-closeout
**运行位置**：feature worktree `D:\code\andops\.agents\worktrees\inflight-ledger-closeout`（HEAD `410d3e70` + 本 change 未提交改动）
**引擎入口**：`skills/_shared/scripts/ledger/ledger.py`（源）与 `.dsh/skills/_shared/scripts/ledger/ledger.py`（宿主镜像，已同步）
**日期**：2026-11-29
**fixture 形态**：`skills/_shared/tests/test_ledger_push.py` 内本地 bare 仓做 origin（真实 git 语义；[禁止] 桩化 subprocess）

## 1. 写链推送五档复算（单元 + CLI）

| # | 场景 | 断言结果 |
|---|---|---|
| ① | 有 upstream、无分歧 | `push.status=pushed`、`ahead_before=1`、`pushed_commits=1`、bare `master` = 本地 HEAD |
| ② | 他方先推进（non-FF） | `push.status=deferred`、`ok` 仍 true、事件行与 `docs(ledger):` 提交保留；实现体无 `--force` 参数 |
| ③ | origin 不可达（url 指向不存在路径） | `deferred` + `reason` 非空，本地提交保留 |
| ④ | 无 upstream | `skipped_no_upstream`、`attempted=false` |
| ⑤ | `--no-push` 与 `ANDOPS_LEDGER_NO_PUSH=1` | 均 `skipped_by_request` |
| ⑥ | `--no-commit` | 输出无 `commit` / `push` 段，`rev-list --count HEAD` 不变 |
| ⑦ | 真链（连续两笔 + 分歧 + 人工 rebase 后补推） | `pushed` → `pushed` → `deferred` → `pulled --rebase` → `pushed` |

单测：`python -m pytest skills/_shared/tests/test_ledger_push.py -q` → **7 passed**。

## 2. 全量守卫

| 命令 | rc |
|---|---|
| `python skills/_shared/tests/check_issue_ledger.py .` | 0 |
| `python skills/_shared/tests/check_demand_backlog.py .` | 0 |
| `python skills/_shared/tests/check_skill_contracts.py` | 0 |
| `python skills/_shared/tests/check_skill_copy_sync.py .` | 0 |
| `python skills/_shared/tests/check_norms.py .` | 0 |
| `python skills/_shared/tests/check_bom_free.py .` | 0 |
| `python -m pytest skills/_shared/tests -q` | 0（**782 passed**，163.40s） |

## 3. 实现面变更清单

- `skills/_shared/scripts/ledger/ledger.py`：新增 `_upstream_ref` / `_push_reason` / `_push_ledger`；`commit_event` 增 `disable_push` 参数并在提交后调用推送、返回体带 `push` 段（`deferred` 时 findings 记一条「远端待补推」）；`append` CLI 新增 `--no-push`，输出**顶层** `push` 段。
- `skills/and-workitem-register/references/ledger-standards.md` §9.1-4 写实执行者与两档失败；§9.2 落库验收补推送面判据（0.6.0 → 0.7.0 → **0.8.0**，本 change 与 F-184 连改两版）。
- `skills/and-feature-admit/SKILL.md` 台账归口条补 `deferred` 语义指针（version `.0.6.5` → **0.6.6**，顺手复位首点畸变；与台账 F-123 同向、不冲突）。
- 镜像：`local_copy_sync.py` 同步 4 件，`check_skill_copy_sync.py` rc=0。

## 4. 偏差与未在本轮执行

- **真机写链复算（master 侧落一笔事件 + 推送）** 属 Workflow follow-up：本 feature 树写台账违反 §9.2 落点纪律，故未执行；已以 fixture 真链（第 1 节 ⑦）替代验证引擎行为，真机由下一次 master 侧写动作顺带完成。
- 推送目标取 upstream 而非 `origin/master`（design D2）；本仓 master 的 upstream 已配置，故真机行为与 fixture 一致（真机验证待 follow-up）。
