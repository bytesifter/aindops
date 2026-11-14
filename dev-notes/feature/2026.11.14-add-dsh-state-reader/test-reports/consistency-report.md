# change↔代码一致性核对报告：add-dsh-state-reader

- 档位（profile）：delivery
- 核对时刻：2026-11-14
- 核对对象：`openspec/changes/add-dsh-state-reader`（单 change）
- 可复核 CRITICAL 数：0

## 核对方式

- `openspec validate add-dsh-state-reader --type change --strict`：通过（`skip_specs` 声明有效）。
- `openspec instructions apply --change add-dsh-state-reader`：26/26 complete，无剩余任务。
- 工件↔代码逐条映射：proposal「What Changes」与 design D1–D9 逐项对照实现文件、契约与测试断言（见下表）。
- 说明：本机 `openspec --help` 无 `verify` 子命令，因此以 `validate --strict` + 逐条映射替代；未调用外部 verify 能力（无位置证据的 WARNING，不阻断）。

## 逐条映射

| 工件声明 | 代码 / 契约证据 | 判定 |
|---|---|---|
| 源链按宿主探测，DSH 与 opencode 并列 | `worktree_inventory.py` 的 `dsh_source.detect_host` 分支；`test_build_inventory_dsh_branch` | 一致 |
| 项目锚点目录名 + cwd 校验，碰撞 fail-closed | `dsh_source.resolve_project` / `read_first_frame`；`test_dsh_source.py` | 一致 |
| 会话双形态（`session-<id>/` + 裸 UUID） | `dsh_source.session_dirs`；`test_dsh_source.py` 双形态用例 | 一致 |
| 投影缺失目录兜底 + `cache-miss` | `dsh_sessions.build_sessions`；`test_dsh_sessions.py` | 一致 |
| subagent `parentSession` → `parent_id` | `dsh_sessions.build_sessions`；`test_build_sessions_dual_form_parent_and_cache_miss` | 一致 |
| 归档态 top-level 查 workspace，subagent 继承父 / 父缺失 unknown | `workspace_archive_ids` + `archived` 字段；归档用例 | 一致 |
| 闲置取会话文件 mtime，输出 `idle_source` | `build_sessions` 的 `time_idle` 与 `idle_source`；`test_worktree_inventory` 断言 | 一致 |
| 工作树 `git worktree list --porcelain`，`worktree_source=git`，E3 N/A | `fetch_git_worktrees` + `unregistered_worktrees=null` 分支；`test_git_worktrees.py` | 一致 |
| 契约扩写 DSH 端点 / 映射 / 记因值 / 能力表 | `inventory-contract.md` DSH 源节与能力登记表 | 一致 |
| 消费方改指针、模板取值枚举 | audit / tidy / discard 与两个报告模板 | 一致 |
| §六 补 DSH 建树 step + 降级判据 | `norms/AGENTS-openspec.md` §六；`test_identity_chain_requires_feature_prefix` | 一致 |
| opencode 源链不回归 | `test_worktree_inventory.py` 既有用例、`test_worktree_db_plane.py` 全绿 | 一致 |

## Findings

### CRITICAL

- 无。

### WARNING

- 无位置证据：proposal「Impact」表预估盘点引擎触及 3 文件（含 `worktree_gate.py` / `worktree_classify.py`），实际只改 `worktree_inventory.py`。属实现面收敛，不影响契约与行为；不阻断。
- 无位置证据：proposal 测试面列出 `test_worktree_db_plane.py` 等 4 文件，实际新增 3 个独立测试文件并扩展 `test_worktree_inventory.py` / `test_worktree_merge_check.py`；覆盖面等价，不阻断。

### SUGGESTION

- 无。

## 结论

可复核 CRITICAL 数为 0；finding 均为无位置证据的 WARNING，按 qualify 标准记账继续，不阻断推送。
