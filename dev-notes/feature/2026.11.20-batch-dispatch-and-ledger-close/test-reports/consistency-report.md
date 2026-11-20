# change↔代码一致性核对报告：batch-dispatch-and-ledger-close

- 核对对象：`batch-dispatch-and-ledger-close`（第 3/4 门口径携带集，本步重取）
- 核对档位：`profile=delivery`
- 核对方式：`openspec validate`（schema 机械面）+ 逐决策对照实现（AI 语义面）
- 核对时点：2026-11-20，HEAD = 本次固化提交 + 同步主干合并
- 可复核 CRITICAL 数：**0**

## 决策 ↔ 实现对照

| 决策 | 实现位置 | 结论 |
|---|---|---|
| D1 批次身份 = 批次日期 + `feat_dir` | `skills/and-workitem-dispatch/SKILL.md`（入参表 + 六步序列 3/5/6）；`skills/and-workitem-register/references/ledger-standards.md` §8.1 | 一致 |
| D2 取数不截断，`pick_n` 降为提示位 | `skills/_shared/scripts/ledger/ledger.py:163-192`（`candidates` 全量、`recommended_batch`） | 一致 |
| D3 在途从承接派生 + 树存在校验 | `ledger.py:135-160`（`derive_in_flight`）、`:190-213`（`_master_root`） | 一致 |
| D4 承接三段严格 + `历史` 豁免 | `skills/_shared/tests/check_issue_ledger.py:34-66`、`check_demand_backlog.py` 同构；`ledger.py:106-133`（`parse_carrier`） | 一致 |
| D5 关闭归口 admit（归档后、幂等） | `skills/and-feature-admit/SKILL.md`（义务节新增行）；`references/integration-standards.md`（实施发现段改写） | 一致 |
| D6 台账参与 = 可选、存在即必更 | `skills/and-feature-qualify/references/verify-standards.md:174`；`norms/AGENTS-docs.md` §1.8 台账句 | 一致 |
| D7 批次校验 + 全 ref 匹配 | `ledger.py:216-266`（`verify_dispatch_targets`）、`:256`（`branch refs/heads/`） | 一致 |

## Findings

### CRITICAL（带位置证据，停下判据）

- 无。

### WARNING

- `dispatch-verify` 保留旧 `--change` 入参作 `feat_dir` 别名，但 `ledger-standards.md` §八 未写明该别名只在兼容期有效——无位置证据（文档缺口），记账继续，不阻断。

### SUGGESTION

- `parse_carrier` 与两 checker 的 `carrier_problems` 为同判据双实现（引擎 / 守卫分居，与既有 `_rows` / `parse_open_rows` 双实现同型）；后续可抽共享模块，本轮不动——无位置证据，记账继续。

## 结论

- 机械面：`openspec validate` 通过（`skip_specs` 按仓内约定声明）。
- 语义面：七条设计决策全部有对应实现位置，**可复核 CRITICAL = 0**，闭环继续。
- 本报告不作为 `and-feature-admit` 合并门禁的输入（门禁只消费 `summary.json`）。
