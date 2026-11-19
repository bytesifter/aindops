# Design

## Context

见 `proposal.md` - Why。设计侧三个事实：

1. `harvest-standards.md` 当前结构是「范围 → 五轮 → docs 是投影 → D/F 判据 → **消费既有审计报告** → 只读红线 → 报告落点」，其中 §五 与 §四、§二第 4 轮存在与 ledger 的重叠。
2. `and-workitem-ledger` 的 `register` 义务是「读入待登记清单 + 逐条查重」，没有明确「最终判型」这一条；判型实际散落在调用方。
3. `and-upstream-audit` 已占用 L1 / L2 / L3 三个层名（引用完整性 / 结构质量 / 一致性核查），harvest 的三层必须另起名。

## Goals / Non-Goals

**Goals：**

- harvest 独立性：证据全部自采，不读他轮审计报告；
- 判据单份：D/F 最终判型与查重只在 ledger 一处；
- 三层对账有明确命名，且不与 upstream 的 L1/L2/L3 撞名。

**Non-Goals：**

- 不改 harvest 的只读红线、报告落点、七节结构；
- 不改五轮方法的实质（只改轮次命名与 §五 删除）；
- 不改 ledger 的评分 / 档位 / 状态闭集；
- 不新增 skill、不改 mode 表。

## Decisions

### D1 删除「消费既有审计报告」义务

- `harvest-standards.md` §五 整节删除（保留「[禁止] 调用审计 skill」的边界句，移入 §五「边界」或 §一 范围）。
- 理由：读报告会把结论绑到别人的树状态与口径；harvest 的价值是横向独立对账。
- 备选与否决：保留「可选读取」（现状）——独立性仍不足，且无法解释为何要有两份判据。

### D2 三层定名：规划层 / 迭代层 / 实现层

| 层 | 输入 | 判什么 |
|---|---|---|
| 规划层 | `docs/charter.md`、`docs/architecture/**`、`docs/technical/**`、`docs/reference/**` | 声明了什么能力 / 方向 / 边界 |
| 迭代层 | `dev-notes/feature/**` 三件套与 README、`openspec/changes/**` 工件 | 本轮计划覆盖了什么、是否与声明一致 |
| 实现层 | `skills/**`、`code`、`cli/`、`deploy/` | 现状是否兑现声明 |

- 理由：与 `and-upstream-audit` 的 L1/L2/L3（同一 change 内的引用 / 结构 / 一致性）语义正交，避免同名不同义。

### D3 判型与查重归 ledger

- harvest 只出「候选 + 证据 + **建议**类型（D / F）+ 建议去向」；
- `ledger-standards.md` 的 `register` 义务补两条：「最终判型（D 进 backlog / F 进 issues）」与「查重（同证据 / 同影响面合并）」；
- 理由：判据单份，避免 harvest 与 register 得出不同结论；ledger 是唯一写台账者，天然是判型的最终裁决点。

### D4 报告结构不变

- `harvest-report.md` 七节保持；第 3 节标题改为「实现层对账」，第 2 节「规划层声明」；其余节不动。
- 理由：报告是冻结产物，改结构会让历史报告不可复算。

## Risks / Trade-offs

- **harvest 自采成本上升**：不再蹭审计报告，单次采集耗时增加；换取独立性与可复现。
- **ledger register 负担上升**：判型从「调用方给的」变成「ledger 判的」；风险是 ledger 变成隐性 gate——明确记「判型不是 gate，只是写入分类」。
- **历史报告口径**：既有 analysis 报告里的「消费报告」描述会与新版标准不一致；按冻结原则不回改，只在标准里标注「2026-11-19 起」。
