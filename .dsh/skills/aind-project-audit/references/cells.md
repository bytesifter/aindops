# cells.md 审计行登记簿（aind-project-audit 能力资产）

本文件是审计行登记簿的**唯一权威**（`AGENTS.md` §六.11 宿主内容边界：单能力簿记进 skill，随能力演进，[禁止] 回迁规范）。维度模型、判定词汇与行生命周期规则的权威 = `norms/core/AGENTS-audit.md` §三 / §四 / §五，本文件 [禁止] 复述。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**行 schema（四列，[禁止] 增列）**：`编号 / 锚 / 引擎 / 状态`——锚 = 义务条款指针（`文件 §锚`）或判定细则文件指针（[禁止] 复述义务正文；矩阵自立法记 `—`）；引擎 = 审计对该引擎的消费声明（实现唯一权威在脚本本体）；状态承载 `blocked_by=<对象>`（行被阻塞及其条件，执行 [禁止] 并计入「未检查面」）与 `已沉淀（机械面→<引擎名>；语义面保留）`（机械面毕业、语义面复审义务不豁免）。断言 / 检查项 / 判定映射由锚指向的规则正文与 face 细则承载；T级 / 节奏·触发时机 / 检查项 / 判定映射在 face 细则自治理。

## 维度①：树模型审计

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| C4 | `AGENTS-audit.md` §2.1 | `scripts/tree_view.py`（孤立扫描） | 就绪 |
| BC1 | — | `scripts/tree_view.py`（叶在位） | 就绪（2026-12-12 转正；2026-12-11 两轮抽查盘点通过） |

## 维度②：符合 norms 定义

对象域子表即子点名口径（文档面 / 代码面 / change面 / 历史 / 跨对象，点名判据 = `AGENTS-audit.md` §3.1）。

**文档面**

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| D1 | `AGENTS-docs.md` §1.2；细则 `docs-face.md` | 运行时抽取 + 机械扫 | 迁移自 design-audit 位置关 |
| D2 | `AGENTS-docs.md` §1.7；细则 `docs-face.md` | 机械 + AI | 迁移自结构关 |
| D3 | `AGENTS-docs-flow.md` §二；细则 `docs-face.md` | AI | 迁移自内容关 |

**代码面**

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| I1 | 细则 `code-face.md` | AI | 迁移自 implementation-audit |
| I2 | 细则 `code-face.md` | 机械扫 + AI | 迁移自 |
| I3 | 细则 `code-face.md` | AI | 迁移自 |
| I4 | 细则 `code-face.md` | AI | 迁移自 |

**change面**

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| U1 | 细则 `change-face.md` | 机械脚本 | 迁移自 upstream-audit L1 |
| U2 | 细则 `change-face.md` | AI | 迁移自 L2 |
| U3 | 细则 `change-face.md` | AI | 迁移自 L3 |

**历史**

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| C1 | `AGENTS.md` §六.2；`AGENTS-docs.md` §1.4 | `footer_freshness.py` | 已验证（issues F-205） |
| C2 | `ledger-contract.md`（改判与反转链条款） | `git log -S` + `git show` 命令面 | 已验证（issues F-206） |
| C6 | 判据形态见引擎 | `tag_closeout.py` | 就绪 |
| C9 | `ledger-contract.md` | 台账事件流重放 | blocked_by=F-206 |
| C10 | — | 统计 + 对拍 | 就绪 |

**跨对象**

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| X1 | `AGENTS.md` §六.9；`AGENTS-workbench.md` §4.1；细则 `conformance-face.md` | AI | 就绪 |
| X2 | `AGENTS-docs.md` §1.8；`ledger-contract.md` | `check_issue_ledger.py` + `check_demand_backlog.py` | 就绪 |
| X3 | `AGENTS-test.md` §1.1；`AGENTS-deploy.md` §10.1；`AGENTS-test-flow.md` §1.2；细则 `conformance-face.md` | AI | 就绪 |
| X4 | `AGENTS.md` §2.2；`agents-defaults.yaml` triggers 段 | `check_trigger_load.py` | 就绪 |
| X5 | `declaration-contract.md`；`AGENTS-deploy.md` §10.1 | `check_declaration_keys.py` + `check_declaration_uniqueness.py` | 就绪 |
| X6 | `AGENTS.md` §三；细则 `conformance-face.md` | AI | 就绪 |
| X7 | `AGENTS-project.md` §1.1；细则 `conformance-face.md` | AI | 就绪 |

## 维度③：规范体系自洽（andops 特殊）

| 编号 | 锚 | 引擎 | 状态 |
|---|---|---|---|
| N1 | `AGENTS.md` §六.1 + §二；细则 `norm-face.md` | 机械扫 + AI | 已沉淀（机械面→check_norms；语义面保留） |
| N2 | `AGENTS.md` §六.4；细则 `norm-face.md` | 机械 link scan | 已沉淀（机械面→check_norms；语义面保留） |
| N3 | `AGENTS.md` §六.7 + §六.10；细则 `norm-face.md` | AI 语义（候选对由 `scripts/tree_view.py` 供给） | 迁移自维3 |
| N4 | 细则 `norm-face.md` | AI 语义 | 迁移自维4 |
| N5 | `AGENTS.md` §六.6；细则 `norm-face.md` | AI | 迁移自维5 |
| N6 | `AGENTS.md` §六.2；细则 `norm-face.md` | 机械 | 已沉淀（→check_norms） |
| N7 | `AGENTS-writing.md`；细则 `norm-face.md` | 机械 + AI | 已沉淀（机械面→check_norms；语义面保留） |
| N8 | `AGENTS.md` §六.4；细则 `norm-face.md` | 机械 + AI | 迁移自维8 |
| C3 | `AGENTS.md` §六（检查器声明） | `scripts/tree_view.py`（checker_map） | 就绪 |
| C5 | `AGENTS.md` §2.2 | `scripts/tree_view.py`（多源互检） | 就绪 |
| C7 | — | shingle 指纹 | blocked_by=白名单；沉淀归宿=N3 机械层 |
| C11 | — | `scripts/tree_view.py`（覆盖扫描） | 就绪 |

**最后更新**：2026-12-13
**版本**：1.0
**相关文件**：../SKILL.md、`../../../norms/core/AGENTS-audit.md`（维度模型 / 行生命周期 / §2.1 / §2.2）
