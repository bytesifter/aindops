# 迭代需求：session-domain-closeout（2026.11.27）

- 分支：feature/session-domain-closeout
- 批次：2026.11.27

## 需求清单

| 编号 | 需求 | 来源 |
|---|---|---|
| R-1 | 会话实删 owner 单值收回到 `and-feature-discard`，tidy 不再持有实删授权 | F-172 / `restore-session-delete-ownership` |
| R-2 | 会话入删除批须过闲置门（`idle ≥ idle_days`），删除时刻逐条复验实时值 | F-172 |
| R-3 | tidy 会话义务收敛为「归档 + 出候选批清单 + 显式交接」三件可恢复动作 | F-172 |
| R-4 | 归属口径三处对齐：A 表 `close_disposition` 为唯一声明位、B 表 executor 同值、`safety-redlines` §三 通道列举同收窄 | F-172 |
| R-5 | `blocked` 闭集增 `blocked-shell`（载体被进程占用 / 可退避重试），与 `blocked-env` 区分 | F-159 / `fix-legacy-lifecycle-instances` |
| R-6 | 存量 `lifecycle.json` 表征归一：`next_action "-"→null`、`feature-branch owner machine→repo`；语义字段不动 | F-159 |
| R-7 | 能力登记表扩 4 槽位列（`worktree_write` / `scheduled_trigger` / `subagent_orchestration` / `child_session_archive`） | F-160 / `declare-host-capability-slots` |
| R-8 | 边界表 §五 两行缺口注记收编为新列指针，本节不复制格值 | F-160 |

## 优先级

三 change 的台账总分（74 / 62 / 38）决定批次内顺序：R-1..R-4（F-172，P0）为不可逆动作的安全面，先落；R-5..R-6（F-159，P1）解除门禁存量噪音；R-7..R-8（F-160，P2）为登记面收编，最后落。迭代内不再重排优先级——三 change 同树顺序实施，无并行竞争。

## 判据摘要

| 编号 | 可机械判定的判据 |
|---|---|
| R-1 | `delete-session` 行 executor 不含 `and-env-tidy`；`check_lifecycle_object_list.py` 新增「B 表 executor 与 A 表 `close_disposition` 一致」断言转绿 |
| R-2 | `discard-standards.md` §四 含「复验实时 `idle`」与 `blocked-human` 拒收记法；契约 B 表 `requires` 含闲置门 |
| R-3 | `governance-standards.md` §五 检索「tidy 删除」0 命中，且含「出候选批清单」与「显式交接」 |
| R-4 | `实删唯一` 在契约两处命中（A 行 + 履历）；`safety-redlines.md` §三 该句不含 `tidy` |
| R-5 | `BLOCKED_REASONS` 含 `blocked-shell`；闭集外值仍判红（用例 `test_blocked_out_of_set_still_flagged`） |
| R-6 | `check_lifecycle_object_list.py .` rc=0（全仓 28 个实例）；`git diff --numstat` = 22 + 1 行 |
| R-7 | 登记表表头 9 列、两行各 9 格；`child_session_archive` 含 `N/A` 与 F-138 指针 |
| R-8 | `host-boundary.md` §五 表体 `tool` / `N/A（dsh` 0 命中；`check_host_boundary_rows.py` rc=0 |

## 下游承接项

- 台账 F-172 / F-159 / F-160 的关闭归 `and-feature-admit`（master 侧）；F-159 证据列须按本次实测更正（24 处 / 2 文件，原「docs-restructure 17 处」已失效）。
- F-151（子会话模型缺类）合并后 [必须] 摘除 `host-boundary.md` §六 的预留白名单 `child-session`。
- F-138（子会话通道处置口径）以本迭代 `child_session_archive = N/A` 为事实锚继续在途。
- D-19（回收触发面）仍独立立项，本迭代只交付「谁删、何时可删」。
