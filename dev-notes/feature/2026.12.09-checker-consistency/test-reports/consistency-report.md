# change↔代码一致性核对报告（checker-consistency）

- 判定档位（profile）：`delivery`
- 核对对象（步骤 4 重取）：`align-governance-report-shape` / `define-audit-face-applicability` / `extend-machine-pin-scope` / `guard-norm-fact-claims`
- 核对方式：change 工件声明 ↔ 代码/规范实际状态的逐条机械对拍（只读）
- **可复核 CRITICAL 数：0**

## CRITICAL

- 无。

## WARNING

| # | finding | 判定依据 | 处置 |
|---|---|---|---|
| W1 | `check_skill_contracts.py` 存量 2 处旧名命中（`roadmap → charter`） | `norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51` | 存量（master 基线同红），本轮未引入、未修改；记账不改 |
| W2 | `dev-notes/governance/` 混放 integration（admit）报告 | `dev-notes/governance/20261209-190756/report.md:1`（标题「集成收口报告」） | 已在 `align-governance-report-shape` 的 proposal / design 明列为非目标；承接台账另议 |
| W3 | 报告 schema 的可选长尾节不参与机械校验（checker 只校验必填节与三表列） | `skills/_shared/tests/check_report_schema.py:74-79`（`sections（可选` 仅登记） | 设计选择（D2/D5），语义面由 `aind-env-tidy` 内部标准约束；非缺陷 |

## SUGGESTION

| # | finding | 判定依据 | 处置 |
|---|---|---|---|
| S1 | `norm-path-existence` 白名单含 5 项经验路径（外置层 / 下游文档类型 / 已删除别名） | `skills/_shared/tests/check_norms.py` 的 `_PATH_EXTERNAL_LAYERS` / `_PATH_DOWNSTREAM_LAYOUTS` / `_PATH_LEGACY_NAMES` | 已由单测锁定集合；新增需评审，后续可按噪音收敛 |

## 声明↔实现抽查（全绿）

| change | 声明 | 实测 |
|---|---|---|
| guard-norm-fact-claims | 新增 `norm-path-existence`、计数声明驱动、删除双锚页脚、§六.2 分派、docstring 对齐 | `CHECKS`/`SKILL_COUNT_DECLARATION`/`NORM_PATH_SEVERITY=error` 在；29 份 SKILL 页脚 0；`14 / 16 / 17` 已去；frontmatter 唯一锚在 |
| align-governance-report-shape | schema 2.1（必填 6 节 + 可选长尾 + 三表）、骨架补结果节 | `reports/governance.md` 节 6 项与 v2.1 在；`governance-report.md:223 ## 结果` 在；`check_report_schema --type governance` rc=0 |
| define-audit-face-applicability | 三态判据 + 豁免原则 + 报告口径 | `audit-standards.md` 三态与「跨条援引」在；`SKILL.md` 适用性结论义务在 |
| extend-machine-pin-scope | specs 扫域 + 声明豁免 + `via` 记法 | `_list_at` / `_machine_scope_at` / `exempted_via` 在；`AGENTS-deploy.md` 持久条目口径在 |

## 说明

- 本报告只作记账与交接，[禁止] 作为 `aind-feature-admit` 合并门禁输入（门禁只消费分层 `summary.json`）。
- 核对只读，未修改代码或 change 工件。
