# Tasks

> 逐篇统一判据（design.md D2/D3）：页脚「最后更新」= 该文件最后实质内容修订日——`git log --follow --format='%cs %h %s' -- <file>` 自新向旧核对，跳过纯格式 / 锚点 / 元数据类提交（页脚自身改动 / 锚修正 / frontmatter 与元数据 / 纯排版），取首个实质修订提交日期；「版本」行按 design D3 映射（提交日期对照 `docs/architecture/compatibility.md` §7 版本线）。逐篇验证 = 复核表行落档（文件 / 原页脚 / 实质修订提交 SHA+日期 / 新页脚 / 版本行取值 / 排除提交注记 / 判定）+ diff 仅页脚两行；复核表落本轮迭代 test-reports。

## 1. 前置与执行清单基准

- [x] 1.1 确认件2 `pin-doc-footer-semantics` 已合并、其页脚日期语义条款可用作判据（**实施顺序依赖：件2 先合并**）；验证：件2 归档记录或完成标注在场，语义条款引用登记入复核表表头。执行留痕：件2 tasks.md 8/9 项完成标注在场（1.1/1.2/2.1/2.2/3.2/3.3/4.1/4.2 均 [x]；3.1 未勾为守卫复跑留痕项，rc=1 红项归因并行 change 的 .dsh 副本同步、交 lead 统一复跑，与本 change 判据无关）；语义条款 = 根 `AGENTS.md` §六.2「最后更新」= 最后实质修订（内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订），已登记入复核表表头
- [x] 1.2 首跑机械快照：`python skills/aind-project-audit/scripts/footer_freshness.py --root . --format json`，输出落本轮迭代 test-reports 作候选基线（起草基线 29 条 / 扫描 34 篇）；验证：快照 JSON 在场且候选数已记录。执行留痕：`dev-notes/feature/2026.12.13-open-ledger-sweep/test-reports/footer-freshness-snapshot-before.json`（scanned=34 / findings=29，与起草基线一致；快照外已合规 5 篇：compatibility / product-philosophy README / norm-map / technical norm-ownership README / technical shared-engine README）
- [x] 1.3 如实记录（mixed 批）：本批次为 mixed 批（含 D-52 cli 代码改动），迭代级纯文档豁免不适用，T2 由迭代统一跑，本 change 不声明豁免；验证：本行声明即记录，T2 执行由迭代统一举证

## 2. technical/（5 篇；F-2「三篇 technical README 各 17d」，mode-system 已核实命中，其余命中篇目以 1.2 快照为准）

- [x] 2.1 `docs/technical/assessment/README.md` 逐篇刷新（判据见篇首统一判据）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-12-09（fbcbeb73 新增「决策摘要」实质）；diff 1 行（最后更新行）
- [x] 2.2 `docs/technical/mode-system/README.md` 逐篇刷新（F-2: 17d，fbcbeb73 命中——页脚 2026-11-22 / 实证提交 2026-12-09）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-12-09（fbcbeb73「决策摘要」实质，与实证一致）
- [x] 2.3 `docs/technical/norm-ownership/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：快照外（机械 delta=0 假阴性）——语义面页脚 2026-12-10 > 实质 2026-12-09（fbcbeb73「决策摘要」；ab7a5869 上游锚行维护 + 26cf948e BOM 清理均排除），按 design D2 改提前 → 2026-12-09；diff 1 行
- [x] 2.4 `docs/technical/report-renderer/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-12-09（fbcbeb73「决策摘要」实质）
- [x] 2.5 `docs/technical/shared-engine/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：快照外（机械 delta=0 假阴性）——语义面页脚 2026-12-10 > 实质 2026-12-09（fbcbeb73「决策摘要」；ab7a5869 锚行 / 26cf948e BOM 排除），按 design D2 改提前 → 2026-12-09；diff 1 行

## 3. getting-started/（2 篇）

- [x] 3.1 `docs/getting-started/installation.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-30 → 2026-12-10（eb5dec1f 示例路径去个人化 2 行正文实质；版本行 1.1.0→1.3.0 属元数据排除）
- [x] 3.2 `docs/getting-started/quick-start.md` 逐篇刷新（F-2: 20d，eb5dec1f 命中——页脚 2026-11-20 / 实证提交 2026-12-10）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-20 → 2026-12-10（eb5dec1f 示例路径 1 行实质，与实证一致）

## 4. architecture/（6 篇）

- [x] 4.1 `docs/architecture/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-29 → 2026-11-30（9a20b2df 更名实质）
- [x] 4.2 `docs/architecture/system-model.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：12-10 → 2026-12-11（33325dff 审计表行实质 4 处）
- [x] 4.3 `docs/architecture/technology.md` 逐篇刷新（F-2: 21d）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-20 → 2026-12-11（33325dff checker 调用名实质 1 行）
- [x] 4.4 `docs/architecture/compatibility.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：免刷——页脚 2026-12-10 = 实质 2026-12-10（b4d3c2b5 宿主分类实质；后置 26cf948e BOM 同日排除），零改动
- [x] 4.5 `docs/architecture/data-model.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-29 → 2026-11-30（f3974857 更名实质；同日 9a20b2df 亦实质）
- [x] 4.6 `docs/architecture/deployment.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-20 → 2026-11-30（f3974857 更名实质；同日 9a20b2df 亦实质）

## 5. user-guide/（3 篇）

- [x] 5.1 `docs/user-guide/maintainer.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-11-30（9a20b2df 更名实质）
- [x] 5.2 `docs/user-guide/operator.md` 逐篇刷新（F-2: 21d）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-20 → 2026-12-11（33325dff 审计传感器行实质）
- [x] 5.3 `docs/user-guide/project-owner.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：免改——页脚 2026-11-30 = 实质 2026-11-30（250ec2fe 旧名标注实质；后置 eb5dec1f 仅版本行校正属元数据排除），零改动（机械 delta 10 属残差形态 b）

## 6. reference/ 根（6 篇；norm-map.md 页脚 2026-12-11 近期已刷，预期快照免刷，仍逐篇核实质修订日确认）

- [x] 6.1 `docs/reference/loops.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-30 → 2026-12-11（33325dff 审计传感器行实质 2 处）
- [x] 6.2 `docs/reference/mode-matrix.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：12-09 → 2026-12-11（33325dff mode 清单收缩实质；5d66e268 / eb5dec1f 页脚与 BOM 行均排除）
- [x] 6.3 `docs/reference/norm-map.md` 逐篇核对；验证：复核表行落档（刷新或「已合规，免刷」）。留痕：已合规，免刷——页脚 2026-12-12 = 实质 2026-12-12（5aee4c5a 表行词族实质 + 页脚同提交；eb5dec1f 仅版本行排除），零改动
- [x] 6.4 `docs/reference/objects.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：12-09 → 2026-12-11（33325dff 审计传感器行实质 2 处）
- [x] 6.5 `docs/reference/report-schemas.md` 逐篇刷新（F-2: 19d）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-12-11（33325dff audit 行实质）
- [x] 6.6 `docs/reference/skill-map.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：12-09 → 2026-12-11（33325dff 审计 skill 9→2 清单收缩实质 4+/7-）

## 7. reference/contracts/（9 篇）

- [x] 7.1 `docs/reference/contracts/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：免改——页脚 2026-11-30 = 实质 2026-11-30（9a20b2df 更名实质；后置 eb5dec1f 仅页脚行校正排除），零改动（机械 delta 10 属残差形态 b）
- [x] 7.2 `docs/reference/contracts/declaration.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-11-30（9a20b2df 声明文件名实质 2 行）
- [x] 7.3 `docs/reference/contracts/evidence.md` 逐篇刷新（F-2: 19d）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-12-11（33325dff 审计传感器行实质）
- [x] 7.4 `docs/reference/contracts/ledger.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-11-30（f3974857 派发动作更名实质）
- [x] 7.5 `docs/reference/contracts/lifecycle-object.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：免改——页脚 2026-11-22 = 实质 2026-11-22（8ae130a3 建档实质；后置 c2827f45 权威基址链接修正属链接修正排除），零改动（机械 delta 4 属残差形态 b）
- [x] 7.6 `docs/reference/contracts/loop.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-11-30（9a20b2df 环表更名实质）
- [x] 7.7 `docs/reference/contracts/norm-ownership.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：免改——页脚 2026-11-30 = 实质 2026-11-30（f3974857 最后实质；同日 9a20b2df 亦实质；后置 eb5dec1f 仅页脚行校正排除），零改动（机械 delta 10 属残差形态 b）
- [x] 7.8 `docs/reference/contracts/reclaim.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-11-30（f3974857 兜底 skill 更名实质）
- [x] 7.9 `docs/reference/contracts/report.md` 逐篇刷新（F-2: 19d）；验证：复核表行落档 + diff 仅页脚两行。留痕：11-22 → 2026-12-11（33325dff audit 表行实质）

## 8. concepts/（1 篇）

- [x] 8.1 `docs/concepts/product-philosophy/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：免刷——页脚 2026-12-10 = 实质 2026-12-10（8660c3b0 命名口径实质 + 页脚同提交；后置 26cf948e BOM 同日排除），零改动

## 9. docs/ 根（2 篇）

- [x] 9.1 `docs/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：11-29 → 2026-11-30（9a20b2df 更名实质 3 行）
- [x] 9.2 `docs/charter.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行。留痕：12-10 → 2026-12-11（33325dff 五环表审计实质 4 行；8660c3b0 命名口径为前一实质）

## 10. 验收与证据（29 篇差值归零）

- [x] 10.1 逐篇复核表成册落档（29 行齐备），逐行满足「新页脚 = 最后实质修订日」、差值（页脚 vs 实质修订日）归零；验证：复核表在迭代 test-reports 落档且逐行齐备。留痕：`dev-notes/feature/2026.12.13-open-ledger-sweep/test-reports/refresh-doc-footer-freshness-复核表.md`——34 篇全量复核（29 快照候选 + 5 快照外），27 篇实际刷新（含 2 篇按 D2 改提前）、7 篇免改，差值逐行归零；语义条款引用已登记复核表表头（件2 判据）
- [x] 10.2 机械面对拍：补刷后复跑 `python skills/aind-project-audit/scripts/footer_freshness.py --root .`，残差逐条归因且仅允许 design D4 两类形态（补刷提交自身造成的 delta / 实质修订之后的后置格式·锚点·元数据提交）；验证：复跑输出落档 + 残差归因逐条对照，无两类之外的未解释残差。留痕：复跑 scanned=34 / findings=6（基线 29），6 条残差全部形态 b（后置排除类提交：eb5dec1f ×3、c2827f45 ×1、ab7a5869+26cf948e ×2），逐条归因见复核表 §三；刷新改动工作区未提交，提交后形态 a 残差（delta = 补刷提交日 − 页脚日）按 D4 预先声明
- [x] 10.3 格式面回归：`python skills/_shared/tests/check_docs.py .` rc=0；验证：贴输出。输出：`[docs] OK`，rc=0（复核表 §五）
- [x] 10.4 预排与快照差异修正：与 1.2 基线对拍，快照外篇目（已合规）在复核表记「已合规，免刷」，快照新增候选按统一判据补执行；验证：差异记录落档。留痕：快照外 5 篇中 2 篇（tech norm-ownership / tech shared-engine）语义面页脚 > 实质日 1 天、机械 delta=0 属假阴性，按 tasks 2.3/2.5 预排与 D2 改提前条款补执行刷新；3 篇（norm-map / product-philosophy README / compatibility）语义面合规记「已合规，免刷」；快照内 4 篇（project-owner / contracts README / contracts norm-ownership / lifecycle-object）核实页脚已 = 实质日免改；无快照新增候选；差异记录见复核表 §四

## Workflow follow-up

- 归档随本批走 `aind-feature-qualify` → `aind-feature-admit` 主链；台账 F-205 件1 关闭注记交 admit 复核。
- 下轮 `aind-project-audit` C1 格复跑复核。
- 1.3.0 打 tag 前确认本 change 已合并（页脚时效属打 tag 前合规义务面，`norms/core/AGENTS-docs.md` §1.4）。
