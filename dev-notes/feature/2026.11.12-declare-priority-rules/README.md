# 迭代索引：declare-priority-rules

为工作项（迭代需求 `R-x` 与问题台账 `F-xx`）建立 **AI-native 优先级打分判据**：五维标签制加权记分（含保底与分带）、行内自解释记法、按分数降序取数的排序协议。判据正文落在 `norms/AGENTS-priority.md`（触发层），数值落 `norms/agents-defaults.yaml` 的 `priority:` 段，加载入口 = 根 `AGENTS.md` 触发层一行 + 台账头部就近指针。落地契约见 `../../openspec/changes/declare-priority-rules/`。

## 产物索引

- 三件套：`requirements.md`（R-1~R-5）/ `design.md`（D1-D5 决策摘要）/ `test-plan.md`（分层表态 + 通过标准）
- 判据正文：`../../norms/AGENTS-priority.md`（新建，触发层）
- 数值段：`../../norms/agents-defaults.yaml`（`priority:` 段）
- 落地契约：`../../openspec/changes/declare-priority-rules/`（proposal / design / tasks；design 含 29 行校准表）

**批次**：2026.11.12
**change 清单**：declare-priority-rules
**内容面**：norm
**分支**：feature/declare-priority-rules

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位迭代目录与证据落点），规范按「旧行读入忽略」处理，不参与迭代身份判定（身份由 `**批次**` + `**change 清单**` 声明）。
