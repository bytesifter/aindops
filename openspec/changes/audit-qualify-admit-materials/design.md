# Design

## Context

审计对象是 qualify/admit 材料链的一致性：`norms/AGENTS-*.md`（规范语义权威）↔ `skills/_shared/`（共享引擎，判定执行者）↔ `skills/and-feature-{qualify,admit}/`（skill 标准）↔ `skills/_shared/templates/`（报告模板）↔ `openspec/changes/archive/`（归档裁定）。三个种子 finding 已在提案阶段完成根因定位（见 proposal.md - Why），本 design 只定审计协议与边界，不重述种子内容。

硬约束：审计全程只读——写入面仅 `dev-notes/analysis/gate-material-alignment/` 与本 change 自身产物；报告体例遵循 `./norms/AGENTS-docs.md` §1.8（基调「假设 → 数据 → 判决」，判决须含被证伪项与残留疑点）。

## Goals / Non-Goals

**Goals:**

- 一次性、可复核的系统性审计：每个 finding 附 `<file>:<行号>` 证据 + 判定依据，判定态可三态（证实 / 证伪 / 无法判定）
- 种子 finding 连同合并事故链（`a810f6d` → `5a8a8ab` → `4eed2ab`）作为已核证据入册
- 产出修复种子清单：future change 候选 + 机器可判定一致性断言的落点建议，作为后续 change 的移交物

**Non-Goals:**

- 不修复任何实现或规范（不含检查器脚本落地——只建议落点）
- 不新增审计 skill：`and-norm-audit` / `and-implementation-audit` / `and-design-audit` 家族的协议对象分别是规范体系自审、设计↔代码自洽、设计文档体系合理性，均不以「规范↔引擎↔模板↔裁定」跨面一致性为对象；常设化是否值得，本身作为种子清单建议项交后续 change
- 不裁决修复方向：种子清单给选项与证据，方向由各修复 change 提案时拍板
- 不追查 `4eed2ab` 之外的无关历史合并（范围锚定材料链现状）

## Decisions

**D1 承载形态：change 驱动的一次性审计，产物 = analysis 报告。** 缺口枚举是一次性清账，不是可常设的能力面；「把一致性校验常设化（扩 `check_norms.py` / 引擎单测）」是修复种子清单的建议项而非本 change 交付物。备选「直接跑既有审计 skill」被否：协议对象不覆盖跨面一致性与裁定↔树核对。

**D2 五维判定协议：**

| 维 | 对象 | 证据收集法 | 判定方式 |
|----|------|-----------|---------|
| 1. 规范↔引擎常量 | §3.2 指纹排除语义 vs `FINGERPRINT_EXCLUDES`；§1.3 表态三态 vs `extract_declared_stances`；层枚举 vs 引擎 `LAYERS` | 机器比对优先：解析规范括注排除清单 vs 常量字面；以合法/畸形表态样例喂引擎解析器核对行为 | 逐条对照，不一致即证实 |
| 2. skill 标准↔引擎行为 | `integration-standards.md` G3 判据 vs `judge()` 输出面；`qualify SKILL.md` 门禁声明 vs 引擎 CLI 暴露面（已知疑点：L51 声明「由 `docs_triad` 判定」，CLI 无独立 triad 入口） | 声明面逐条 → 引擎 JSON 字段 / CLI 参数核对 | 逐条对照 |
| 3. 模板↔标准↔产物 | `_shared/templates/` 三份模板 vs 对应标准体例 vs master 最新真实报告各一份（test-reports / governance / integration） | 字段清单三方比对 | 缺字段 / 多字段 / 语义漂移 |
| 4. 消费链完整性 | `skills/` 全文语义引用 | 悬空引用扫描：被引用而无定义读点 / 生产者的条款（种子：表态消费三处）；AI 判定 + 留痕 | 每条附引用原文与「读点缺失」判据，可复核 |
| 5. 归档裁定↔树现状 | 合并信息含「宽松模式」的归档 change 的 `archive-ruling.md` | 「已落地」声称逐条对实际树核对（种子：`4eed2ab`） | 声称与树不符即证实 |

**D3 种子证据固化：** 审计报告引用提案阶段已核证据时，apply 期逐条复核一遍再入册（行号可能漂移）；引用同时给提交号 / 函数与常量名作锚，不只给行号。

**D4 判定态与报告结构：** 每条 finding 判定态 ∈ {证实（不一致实锤）、证伪（口径实际一致，种子误报）、无法判定（证据不足，入残留疑点）}；报告按 §1.8 基调组织，被证伪项与残留疑点独立成节；正文单 `README.md`，超长再拆篇。

**D5 审计基线：** 报告记开工基线 commit（apply 时 master 最新），所有证据相对该基线；审计期间 master 前进不回溯重审。

## Risks / Trade-offs

- [审计期树漂移：其他 change 合入 master 改动材料链] → apply 在本 change 专属 feature worktree 内执行，证据锚定 D5 基线 commit；报告显式声明基线与时效
- [行号漂移导致证据失效] → D3 双锚（提交号 + 符号名）
- [只读边界失守（审计顺手修）] → tasks 全部为文档任务，无实现代码任务；写入面在 proposal 清单化，逐任务附「验证」核对写入位置
- [五维穷尽性存疑（枚举不完）] → 残留疑点节显式承载未覆盖面；种子清单逐条标置信度
- [维 4 AI 判定主观性] → 判定必须附引用原文 + 缺失判据，人人可复核；无位置证据的判「无法判定」而非硬下结论

## Migration Plan

不适用——纯文档产物，无部署与回滚面；报告入 `dev-notes/analysis/` 即终态。

## Open Questions

- 归档裁定勘误的合法路径（archive 冻结原则 vs 勘误追加机制）：留给种子清单，不在本 change 裁决。
- 维 1 机器断言最终落点（`check_norms.py` 扩展 vs 引擎单测 vs 新守卫）：种子清单给建议与理由，落点由后续 change 定。
