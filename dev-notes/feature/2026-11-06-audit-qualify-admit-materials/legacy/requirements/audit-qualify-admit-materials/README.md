# 迭代需求：audit-qualify-admit-materials

> 本迭代对 qualify/admit 材料链（规范 ↔ 共享引擎 ↔ skill 标准 ↔ 报告模板 ↔ 归档裁定）做一次性只读审计，系统性穷尽「规范语义 ↔ 引擎实现」口径不一致缺口；三个种子 finding 已在提案阶段完成根因定位（见 openspec change `audit-qualify-admit-materials` 的 proposal.md - Why），审计只出报告与修复种子清单，[禁止] 修复任何实现或规范。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `audit-qualify-admit-materials` 引用本文档。
> 最后更新：2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | 五维审计覆盖 | 高 | 报告按五维协议逐维成节：规范↔引擎常量、skill 标准↔引擎行为、模板↔标准↔产物、消费链完整性（悬空引用）、归档裁定↔树现状；每维 finding 判定态三选一（证实 / 证伪 / 无法判定），逐条附 `<file>:<行号>` + 提交号 + 符号名证据 |
| R-2 | 种子 finding 连根因入册 | 高 | 三个种子 finding（F1 指纹口径三方矛盾 / F2 表态消费条款悬空 / F3 裁定书与树不符）连同合并事故链（`a810f6d` → `5a8a8ab` → `4eed2ab`）逐条复核后入册；apply 期行号复核并补双锚，无仅行号的引用 |
| R-3 | 修复种子清单移交物 | 高 | 每个证实的 finding 归入修复种子清单：候选 change 粒度 + 机器可判定一致性断言落点建议 + 置信度；本迭代 [禁止] 实施修复，方向由后续 change 提案时拍板 |
| R-4 | 报告体例与只读边界合规 | 高 | 报告落 `dev-notes/analysis/gate-material-alignment/README.md`，按 `norms/AGENTS-docs.md` §1.8 基调（假设 → 数据 → 判决）组织，被证伪项与残留疑点独立成节；写入面仅 `dev-notes/` 三方案 + analysis 报告 + change 自身产物，`skills/`、`norms/`、引擎脚本零改动 |

## 二、判据摘要（可判定性自检）

1. 五维缺一 → 报告不足五节即不满足 R-1（对照 change design.md D2 表逐维点验）。
2. 种子引用无双锚 → R-2 不满足（每条必须能以提交号 + 符号名复核，不依赖易漂移的行号）。
3. 种子清单缺候选 change 或落点建议 → R-3 不满足（移交物必须是后续 change 可直接认领的粒度）。
4. `git status` 出现 `skills/`、`norms/` 或引擎脚本改动 → R-4 不满足（只读边界失守，审计自身即事故）。

## 三、非目标

- 不修复任何实现或规范（§3.2 排除面对齐、表态读面重落、裁定勘误均移交后续 change）。
- 不新增常设审计 skill（常设化是否值得作为种子清单建议项交后续评估）。
- 不裁决修复方向与归档勘误路径（种子清单只给选项与证据）。
- 不追查 `4eed2ab` 之外的无关历史合并（范围锚定材料链现状）。

## 四、下游承接项

无（纯内部只读审计，无对外接口、契约或下游项目影响；`norms/AGENTS-docs.md` §三 映射表无命中行）。唯一移交物是 R-3 修复种子清单，由后续 change 认领，不构成下游承接义务。

## 五、引用关系

- 技术方案：`../proposals/audit-qualify-admit-materials/README.md`（决策摘要，沉淀 change design D1-D5）；测试计划：`../test-plans/audit-qualify-admit-materials/README.md`（层表态：纯文档审计三层 `not_needed`）。
- openspec change `audit-qualify-admit-materials` 的 proposal.md / design.md / tasks.md 引用本文档。
- 判据唯一权威：`norms/AGENTS-docs.md` §1.8（analysis/ 迭代层定位）、`norms/AGENTS-test.md` §1.3（表态段 fence 格式）。
