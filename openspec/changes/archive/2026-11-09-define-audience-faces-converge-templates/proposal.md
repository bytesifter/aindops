# Proposal

## Why

本仓的产物受众概念已词汇大爆炸：至少 7 种叫法、4 种机制各自为政——「两件套」（AGENTS-test.md §3.2，双文件）、「双面结构」（governance / integration / qualify 三报告模板，人读层 + 契约层同文件）、「两面口径」（and-worktree-audit §七，结论页 + 证据附录，与"双面"同构却另立一套）、「机器读面」（env-ready / deploy recycle 的 `--json`）、「机读账本」（localenv-govern 的 `ledger.jsonl`）、「机器读表态段」（test-plan 内嵌 ` ```test-stances ` fence），外加词形撞车的「双层看板」「人话索引」。没有任何一处说清：一个产物有哪些读者面、各面的语言纪律是什么。

后果直接落在可读性上：AI 写的报告结构合规但语言密度失控——qualify-report 的"要点"每条 130+ 字、塞 6 个信息单元 + 括号嵌套 + 指针链，偏差记账表格单元格里塞完整论证段，**作者刚写完自己都无法扫读**。模板对此无约束：qualify 模板对人读面唯一规则是「结论先行，3 条以内」，只管结构不管密度；且模板本身是 few-shot——`<结论一句话>` 无长度锚，AI 照抄的是模板整体呈现的机读密度。更深一层，"契约层"没有自己的地盘：qualify / integration 的契约被定义为「各区固定列语义」，就住在人读的表格里，表格同时当人的账本和下游 AI 的比对字段，两边互相污染。

同时模板实体散落四处：`skills/_shared/templates/`（4 报告 + 三件套，2026-10-06 统一的产物）、`cli/templates/`（分发模板，受众与生命周期完全不同）、规范内嵌骨架（AGENTS-openspec.md §4.2 config.yaml 模板、AGENTS-docs.md §1.3 概念文档四段、AGENTS-article.md §3.2 类型骨架）、审计家族报告口径内嵌在五个 skill 的 references/audit-standards.md（第四处漏网——2026-10-06 迁移只覆盖了收口三件套报告）。

## What Changes

- **规范立「产物受众三面」条款**（`norms/AGENTS-writing.md` 新章）：每产物 [必须] 声明三类读者面的落点——**机器读面**（程序解析：json / fence / 账本，[禁止] 人话化）、**交接面**（下游 AI：契约小节或固定列 + 取值词表，稳定 [禁止] 改名）、**人读面**（人：短句、一句一断言、一单元格一事实、指纹 / 机械值 / 指针不进正文只留锚点）；人读面密度以**示范句驱动**（模板附填好的示例，不设字数硬线）。
- **词表收敛**：glossary 补三术语条目；现有「双面结构 / 两面口径 / 两件套 / 机器读面」等复述处改为指针（AGENTS-test.md §3.2、AGENTS-docs.md §1.8 及各 standards 的双面表述段）。
- **四份报告模板按三面重排**：`governance-report.md` / `integration-report.md` / `qualify-report.md` / `test-report.md`——头部增受众面声明行，交接面统一为独立小节（governance 已是，qualify / integration 的固定列语义从人读表格中拆出），人读面骨架附示范句；test-report 保持渲染面权威关系（`deploy.sh` `evidence_emit` 不改，模板对齐其既有产出）。
- **三件套模板补受众声明**：`dev-notes/` 三模板头部增声明行；结构仍以模板为唯一权威、判据仍读执行引擎旁模板（引擎旁信任锚不变，`docs_triad` 判据机械吸收新骨架）。
- **审计家族报告结构迁入共享模板根**：and-norm-audit / and-worktree-audit / and-upstream-audit / and-design-audit / and-implementation-audit 五家的报告结构段从各自 `references/audit-standards.md` 抽出，迁入 `skills/_shared/templates/` 为独立模板（延续 2026-10-06 收口报告迁移先例）；standards 只留规则、判定态词表与指针。
- **模板目录归置为双根**：声明 `skills/_shared/templates/` = skill 产物模板唯一根、`cli/templates/` = 分发模板唯一根（受众与生命周期不同，不强行合一），[禁止] 出现第三处模板实体；规范内嵌骨架声明「骨架即规则正文」定位、不迁出；dev-notes 三件套保持执行引擎旁不动。
- **机械守卫**：`check_norms.py` 增检查——`skills/_shared/templates/` 下模板文件 [必须] 含受众面声明行（沿用既有 templates 豁免边界的反面：豁免复述检查、不豁免声明检查）。

## Capabilities

### New Capabilities

- 无。本项目不设 `specs/`（`AGENTS.md` §六.9），本 change 为规范条款 + 模板/文档结构 + 仓库归置，无 spec 级行为变更——门禁机械契约（`summary.json` 消费面、`docs_triad` 判据机制）不变，报告结构权威本就在模板文件自身，`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- **规范**：`norms/AGENTS-writing.md`（新增受众三面章）、`norms/AGENTS-glossary.md`（机器读面 / 交接面 / 人读面三条目）、`norms/AGENTS-docs.md` §1.8（三件套判据口径补受众声明行判据、骨架即规则定位声明）、`norms/AGENTS-test.md` §3.2（两件套表述挂新词表指针）。
- **模板**：`skills/_shared/templates/` 四份报告模板重排 + 三件套声明行；新增审计家族报告模板 5 份（norm-audit-report / worktree-audit-report / upstream-audit-report / design-audit-report / implementation-audit-report）。
- **skill standards**：五家 audit-standards.md 结构段抽走留指针；`verify-standards.md` / `integration-standards.md` / `governance-standards.md` / `discard-standards.md` 的双面表述段改指针；相关 SKILL.md 描述句与指针同步（含 worktree-audit 描述中的「两面」措辞）。
- **引擎**：`dev_notes_layout.py` 零路径变化（三件套原地不动）；`worktree_merge_check.py` 判据零改动（模板骨架新增声明行由既有「文档 ⊇ 骨架」判据自然吸收）；`skills/_shared/tests/check_norms.py` 增模板声明行检查；`test_dev_notes_templates.py` / `test_integration_report_template.py` 断言同步。
- **装配面**：`skills/` 改动经 `local_copy_sync.py` 同步至 `.opencode/skills/`；`cli/templates/` 位置不动，CLI 安装逻辑零改动。
- **破坏面**：三件套模板骨架新增声明行后，未合并的在途迭代若沿用旧骨架需按新模板补课（当前无在途 change，风险窗口为零）；人读面示范句进入模板 fence 需显式标注「示例」，防占位判定误读与照抄成事实。
- 无外部 API、无依赖、无应用接口变化（本仓零工作负载）。

**最后更新**：2026-11-08
**版本**：0.1
