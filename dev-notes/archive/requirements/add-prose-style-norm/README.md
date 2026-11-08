# 迭代需求:add-prose-style-norm

> 本迭代为文风纪律立法与语言规范改名:词汇/语气层文风纪律进入规范正文(判据 + 豁免面 + 黑名单默认值),`AGENTS-language.md` 改名 `AGENTS-writing.md` 消除名实错位。动机与查证证据见 openspec change `add-prose-style-norm` 的 proposal.md(Why)。
> 本文件是**迭代层需求文档(权威)**(`norms/AGENTS-docs.md` §1.8);openspec change `add-prose-style-norm` 引用本文档。
> 最后更新:2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | 文风纪律立法(writing.md 新节 + 黑名单默认值) | 高 | writing.md 追加「词汇与语气纪律」节:判据一刀(删词信息不丢 → 删)、法理指针(article §3.4 只指针不复述)、豁免面五项、不猎杀修辞一句;黑名单落 `norms/agents-defaults.yaml` 新 `prose:` 段(六词初版,纯填充词),可 grep 机器可查 |
| R-2 | 语言规范改名 language → writing(名实对齐) | 高 | 8 活文件 13 处引用迁移清零 + 旧名台账登记(`norms/retired-names.yaml`)+ `check_norms.py` L63 豁免常量随改 + `.opencode` 镜像同步;`git mv` 保留历史 |

## 二、非目标

- 黑名单自动检查脚本(靠 and-norm-audit 语义维度 + grep 审计;工具化留待真实痛点)
- `AGENTS-article.md` 结构禁令的任何改动(结构层权威原样)
- 对话语气的 further 细化(判据已覆盖对话;更多语气细则留待实践反馈)

## 三、下游承接项

无(mynewapi 已核实零引用;分发面随 and init/update 自然继承,无 BREAKING)。

## 四、引用关系

- 技术方案:`dev-notes/proposals/add-prose-style-norm/README.md`(决策摘要,沉淀 change design D1-D8);测试计划:`dev-notes/test-plans/add-prose-style-norm/README.md`(层表态与场景矩阵)。
- openspec change `add-prose-style-norm` 的 proposal.md / design.md / tasks.md 引用本文档。
- 判据唯一权威:`norms/AGENTS-docs.md` §1.8「迭代三方案齐备与对齐」。
