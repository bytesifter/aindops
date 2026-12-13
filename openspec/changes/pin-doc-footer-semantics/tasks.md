# Tasks

## 1. 语义钉死（根 AGENTS.md §六.2）

- [x] 1.1 根 `AGENTS.md` §六.2「元数据标准」条目按 design D2 定稿插入判据句：位置 = 版本格式分派分句（「……语义见 `./norms/core/AGENTS-docs.md` §1.4」）之后、SKILL 双锚分句之前；文本 = 「最后更新」= 最后实质修订（内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订）；验证：`check_norms` rc=0 且插入文本与 design D2 逐字一致、§四（`AGENTS-norm-authoring.md`）零改动
- [x] 1.2 根 `AGENTS.md` 页脚 bump（最后更新 → 实施日、版本 4.19 → 4.20）；验证：`check_norms` rc=0

## 2. docs 面同源对齐（AGENTS-docs.md §1.4）

- [x] 2.1 `norms/core/AGENTS-docs.md` §1.4 版本句（:92）行末随行追加同源对齐句（文本按 design D3：「最后更新」与「版本」同源：同锚该文档最后实质修订（本条「内容变更」即 `./AGENTS.md` §六.2 判据下的「实质修订」）——「最后更新」取其日，「版本」取其所属发布）；验证：`check_norms` rc=0 且引用锚 `./AGENTS.md` §六.2 可达、判据排除闭集未在本文件复述
- [x] 2.2 `norms/core/AGENTS-docs.md` 页脚 bump（最后更新 → 实施日、版本 3.17 → 3.18）；验证：`check_norms` rc=0

## 3. 守卫回归与权威核对

- [x] 3.1 全套守卫回归：check_norms / check_norm_map / check_bom_free / check_skill_contracts / check_skill_copy_sync / check_docs / check_trigger_load 全 rc=0（本 change 未触碰 skills / contracts 面，按归档前全套惯例补跑防漂移）；验证：逐条贴 rc。触发面加载清单：norms/core/AGENTS-norm-authoring.md、norms/flow/AGENTS-workbench.md、norms/flow/AGENTS-test-flow.md（apply 轮按触发条件已加载消费：改 AGENTS-* 规范正文 / openspec change 作业 / test-plan 写作）。回归留痕（2026-12-13 终态跑，触碰面含三件套）：check_norms rc=0 / check_norm_map rc=0 / check_bom_free rc=0 / check_skill_contracts rc=0 / check_skill_copy_sync rc=1 / check_docs rc=0 / check_trigger_load rc=0（--paths 本 change 触碰集 + --report 本文件，missing=0）。copy_sync rc=1 红项 = `.dsh/skills/_shared/tests/test_workitem_ledger.py` 副本未同步，归因同批并行 change `ledger-reversal-linkage` 的 skills 侧 146 行未提交改动（本 change 未触碰 skills 面，改前基线该项 rc=0）；属副本同步类，本行保持未勾，交 lead 统一执行复跑（并行代理完成 .dsh 副本同步后七项应全 rc=0，补勾即可）。**lead 收口复跑（2026-12-13，ledger-reversal-linkage 已完成 .dsh 副本同步）：七项全 rc=0——check_norms errors=0 / check_norm_map OK / check_bom_free 0 处 / check_skill_contracts 0 命中 / check_skill_copy_sync 0 处不一致 / check_docs OK / check_trigger_load rc=0，补勾。**
- [x] 3.2 `docs/reference/norm-map.md` 主题行核对：元数据主题仍指根 `AGENTS.md` §六.2（预期零改动，判据落 §六.2 不新增主题）；验证：核对结论记本行，零改动即验收。核对结论：norm-map §3 主题清单无「元数据」独立主题行（元数据语义权威本就在根 `AGENTS.md` §六.2；norm-map §3 只列 norms/ 规范文件主题行，判据落 §六.2 不产生新主题行义务）——norm-map 零改动（git diff 0 行），check_norm_map rc=0，验收成立
- [x] 3.3 判据读法语义复核：C1 判据行（`norms/core/AGENTS-audit.md` §四「页脚『最后更新』≥ 最后实质修订日」）术语由 §六.2 新判据供锚，行文零改动；按新判据回看 fbcbeb73 例——三篇 technical README 的「最后更新」应等于 2026-12-09（刷新动作归件1，本行只确认判据读法成立）；验证：复核结论记本行。复核结论：AGENTS-audit.md 零改动（git diff 0 行），「最后实质修订日」由 §六.2 新判据句供锚；footer_freshness.py 实跑扫描 34 篇、候选 29 条与 proposal 预期一致；其中 docs/technical/{assessment,mode-system,report-renderer}/README.md 三篇 = fbcbeb73（2026-12-09）新增「决策摘要」而页脚仍 2026-11-22，按新判据页脚应等于 2026-12-09，刷新动作归件1，判据读法成立（同提交另两篇 norm-ownership / shared-engine 页脚 2026-12-10 ≥ 2026-12-09，满足 ≥ 判据不出候选）

## 4. 迭代三件套（norms 面改动 → 全三件套）

- [x] 4.1 迭代 `dev-notes/feature/2026.12.13-open-ledger-sweep/` 三件套补本 change 项：requirements 登记本 change 需求项（R-<n>）、design 决策摘要引本 change design D1-D5、test-plan 计划逐项映射对应 R 项；验证：三件套机械判据（`norms/core/AGENTS-docs.md` §2 齐备判据）通过，test-plan 对本 change 项逐项 R-<n> 引用。执行留痕：三件套此前不存在，按 `skills/_shared/templates/dev-notes/` 三份模板创建并登记本 change 项（R-1，标 change 名；同批其余 change 项留待各自实施补登）；机械判据逐项过——三文件存在、三份二级标题集合均 ⊇ 模板骨架（需求清单/优先级/判据摘要/下游承接项；背景与约束/决策摘要/关键取舍/下游承接项；覆盖取舍/分层表态/通过标准）、各节去占位后非空、R-1 序号、test-plan 通过标准逐项引 R-1、三层 not_needed 均带理由+确认人+日期；check_docs rc=0
- [x] 4.2 迭代 README 页脚核对：本 change 名入迭代承载清单；不声明纯文档豁免（norms 行为面照常全三件套）；验证：页脚与清单核对结论记本行。核对结论：迭代 README `change 清单` 行（:8）已含 `pin-doc-footer-semantics`（派发时已登记，零改动核对成立）；README 无 `**形态**` 行、未声明纯文档豁免，norms 行为面照常全三件套（4.1 已补齐）；README 页脚 最后更新 2026-12-13 / 版本 1.3.0，与承载内容一致，零改动

## Workflow follow-up

- 合并顺序（已定案 design D5）：本 change 先合并（先立先合并）；姊妹 change `refresh-doc-footer-freshness` 起草时，刷页脚判据引用本 change 产出（根 `AGENTS.md` §六.2 判据句）并在其 tasks 声明对本件的依赖。
- 台账 F-205 行关闭注记按两件合并视角交 admit 复核（本 change 关「钉死语义」子项）。
- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链（批次迭代 2026.12.13-open-ledger-sweep）。
- 下轮 `aind-project-audit` C1 复跑预期：候选 29 篇在件1 刷新前保持不变（本 change 只钉语义、不刷页脚，候选数不减属预期）；语义格按 §六.2 判据复核。
