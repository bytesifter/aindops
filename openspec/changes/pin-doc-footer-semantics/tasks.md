# Tasks

## 1. 语义钉死（根 AGENTS.md §六.2）

- [ ] 1.1 根 `AGENTS.md` §六.2「元数据标准」条目按 design D2 定稿插入判据句：位置 = 版本格式分派分句（「……语义见 `./norms/core/AGENTS-docs.md` §1.4」）之后、SKILL 双锚分句之前；文本 = 「最后更新」= 最后实质修订（内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订）；验证：`check_norms` rc=0 且插入文本与 design D2 逐字一致、§四（`AGENTS-norm-authoring.md`）零改动
- [ ] 1.2 根 `AGENTS.md` 页脚 bump（最后更新 → 实施日、版本 4.19 → 4.20）；验证：`check_norms` rc=0

## 2. docs 面同源对齐（AGENTS-docs.md §1.4）

- [ ] 2.1 `norms/core/AGENTS-docs.md` §1.4 版本句（:92）行末随行追加同源对齐句（文本按 design D3：「最后更新」与「版本」同源：同锚该文档最后实质修订（本条「内容变更」即 `./AGENTS.md` §六.2 判据下的「实质修订」）——「最后更新」取其日，「版本」取其所属发布）；验证：`check_norms` rc=0 且引用锚 `./AGENTS.md` §六.2 可达、判据排除闭集未在本文件复述
- [ ] 2.2 `norms/core/AGENTS-docs.md` 页脚 bump（最后更新 → 实施日、版本 3.17 → 3.18）；验证：`check_norms` rc=0

## 3. 守卫回归与权威核对

- [ ] 3.1 全套守卫回归：check_norms / check_norm_map / check_bom_free / check_skill_contracts / check_skill_copy_sync / check_docs / check_trigger_load 全 rc=0（本 change 未触碰 skills / contracts 面，按归档前全套惯例补跑防漂移）；验证：逐条贴 rc
- [ ] 3.2 `docs/reference/norm-map.md` 主题行核对：元数据主题仍指根 `AGENTS.md` §六.2（预期零改动，判据落 §六.2 不新增主题）；验证：核对结论记本行，零改动即验收
- [ ] 3.3 判据读法语义复核：C1 判据行（`norms/core/AGENTS-audit.md` §四「页脚『最后更新』≥ 最后实质修订日」）术语由 §六.2 新判据供锚，行文零改动；按新判据回看 fbcbeb73 例——三篇 technical README 的「最后更新」应等于 2026-12-09（刷新动作归件1，本行只确认判据读法成立）；验证：复核结论记本行

## 4. 迭代三件套（norms 面改动 → 全三件套）

- [ ] 4.1 迭代 `dev-notes/feature/2026.12.13-open-ledger-sweep/` 三件套补本 change 项：requirements 登记本 change 需求项（R-<n>）、design 决策摘要引本 change design D1-D5、test-plan 计划逐项映射对应 R 项；验证：三件套机械判据（`norms/core/AGENTS-docs.md` §2 齐备判据）通过，test-plan 对本 change 项逐项 R-<n> 引用
- [ ] 4.2 迭代 README 页脚核对：本 change 名入迭代承载清单；不声明纯文档豁免（norms 行为面照常全三件套）；验证：页脚与清单核对结论记本行

## Workflow follow-up

- 合并顺序（已定案 design D5）：本 change 先合并（先立先合并）；姊妹 change `refresh-doc-footer-freshness` 起草时，刷页脚判据引用本 change 产出（根 `AGENTS.md` §六.2 判据句）并在其 tasks 声明对本件的依赖。
- 台账 F-205 行关闭注记按两件合并视角交 admit 复核（本 change 关「钉死语义」子项）。
- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链（批次迭代 2026.12.13-open-ledger-sweep）。
- 下轮 `aind-project-audit` C1 复跑预期：候选 29 篇在件1 刷新前保持不变（本 change 只钉语义、不刷页脚，候选数不减属预期）；语义格按 §六.2 判据复核。
