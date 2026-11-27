# 规范面审计（session-domain-closeout）

> 内容面取值 `mixed`（迭代页脚）→ 按 `closeout-orchestration.md` §三 逐个调用命中面：`norm` = 本报告（`and-norm-audit` 八维）；`code` = 无独立审计面，按 `norms/team/AGENTS-code.md` 既有纪律，机器判定按「不适用（无 audit 面）」（判据 `gate-rubric.md`）。
> 审计对象 = 本轮改动的规范与契约文本（`norms/flow/governance-standards.md`、`norms/flow/discard-standards.md`、`skills/_shared/references/{lifecycle-object-contract,safety-redlines,inventory-contract,host-boundary}.md`）。只读复核，不改正文。

## 机械面

| 检查器 | 结果 |
|---|---|
| `check_norms.py .` | rc=0；advisory 11 条 = master 基线同数（⑤ 环境示例平台提示 1、⑪ 跨层承载引用清单 10），**未新增** |
| `check_skill_copy_sync.py` | rc=0（0 处不一致） |
| `check_lifecycle_object_list.py .` | rc=0（全仓 29 实例；含本迭代） |
| `check_host_boundary_rows.py` | rc=0（A=26 / 边界表对象行 27（预留 1）/ 设施 2） |
| `check_issue_ledger.py` / `check_demand_backlog.py` | rc=0 |

## 八维语义复核

| 维度 | 结论 |
|---|---|
| ① 归属与加载 | 通过：本轮未移动规范文件，层归属不变（`norms/flow` 两件仍属流程层；`_shared/references` 四件仍为随包契约） |
| ② 交叉引用 | 通过：新增引用均为相对路径 + §锚（如 `../../_shared/references/lifecycle-object-contract.md` §三）；`check_norms` 的 norm-ref advisory 数与基线同值，未新增断链 |
| ③ 边界与重复 | **1 条 WARNING**（见下） |
| ④ 内部一致性 | 通过：契约 A 表 `close_disposition` 与 B 表 `executor` 由新增断言（`check_lifecycle_object_list.py`）机械对拍为单值一致；tidy 阶段 owner 表与 B 表 executor 同步（无残留 `discard / tidy`） |
| ⑤ 可执行性 | 通过：每条新规则带可机械判据（`delete-session` 行字段、`BLOCKED_REASONS`、登记表列数/格数）；单测 21→760 全绿 |
| ⑥ 元数据 | 通过：6 份受管文件页脚「最后更新 / 版本」均已刷新（contract 0.6、governance-standards 2.8、discard-standards 2.0、inventory-contract 0.5、host-boundary 0.2；两个 SKILL frontmatter `0.4.0` / `0.14.0`） |
| ⑦ 语言政策 | 通过：新增正文为简体中文，技术术语（`delete_session` / `idle_days` / `blocked-shell`）保留英文属正当例外 |
| ⑧ 时效性 | 通过：事实性判断均带当日实测或台账指针；「`blocked-shell` 在本仓反复出现」以 F-182 为证，未作无据断言 |

## 发现

**WARNING（③ 边界与重复）**：会话删除闲置门在四处出现——契约 B 表 `requires`（规则正文，权威）、`discard-standards` §四（执行细则 + 拒绝处置）、`governance-standards` §五（tidy 出清单侧过滤）、`safety-redlines` §三（安全地板前置列举）。四处**职责不同**（契约判据 / 执行编排 / 对侧义务 / 安全地板），不构成同层同主题双正文；但 `safety-redlines` 的前置列举与契约 `requires` 在字面上重复一句。建议（不阻断）：后续轮将 `safety-redlines` 该句改为指针（「前置见契约 §三 `delete-session` 行」），消除字面重复。

**SUGGESTION（契约内部缺口，非本轮引入）**：契约 §二 A 表 `generated-file` 的 `consumed_by` = `sync`，但 §三 B 表无 `sync` 动作——A→B 悬空。校验器只校实例行 `last_action ∈ B`，不校 A 表 `consumed_by`，故长期未发现。建议登记台账并二选一修（B 表补 `sync` / A 表改指既有动作）。

## 判定板

| 维度 | 结果 |
|---|---|
| 阻断项 | 0 |
| WARNING | 1（字面重复，可后续收敛） |
| SUGGESTION | 1（契约 A→B 悬空，非本轮引入） |

**结论**：规范面通过准出（无阻断）。

**最后更新**：2026-11-27
