# Tasks

> 逐篇统一判据（design.md D2/D3）：页脚「最后更新」= 该文件最后实质内容修订日——`git log --follow --format='%cs %h %s' -- <file>` 自新向旧核对，跳过纯格式 / 锚点 / 元数据类提交（页脚自身改动 / 锚修正 / frontmatter 与元数据 / 纯排版），取首个实质修订提交日期；「版本」行按 design D3 映射（提交日期对照 `docs/architecture/compatibility.md` §7 版本线）。逐篇验证 = 复核表行落档（文件 / 原页脚 / 实质修订提交 SHA+日期 / 新页脚 / 版本行取值 / 排除提交注记 / 判定）+ diff 仅页脚两行；复核表落本轮迭代 test-reports。

## 1. 前置与执行清单基准

- [ ] 1.1 确认件2 `pin-doc-footer-semantics` 已合并、其页脚日期语义条款可用作判据（**实施顺序依赖：件2 先合并**）；验证：件2 归档记录或完成标注在场，语义条款引用登记入复核表表头
- [ ] 1.2 首跑机械快照：`python skills/aind-project-audit/scripts/footer_freshness.py --root . --format json`，输出落本轮迭代 test-reports 作候选基线（起草基线 29 条 / 扫描 34 篇）；验证：快照 JSON 在场且候选数已记录
- [ ] 1.3 如实记录（mixed 批）：本批次为 mixed 批（含 D-52 cli 代码改动），迭代级纯文档豁免不适用，T2 由迭代统一跑，本 change 不声明豁免；验证：本行声明即记录，T2 执行由迭代统一举证

## 2. technical/（5 篇；F-2「三篇 technical README 各 17d」，mode-system 已核实命中，其余命中篇目以 1.2 快照为准）

- [ ] 2.1 `docs/technical/assessment/README.md` 逐篇刷新（判据见篇首统一判据）；验证：复核表行落档 + diff 仅页脚两行
- [ ] 2.2 `docs/technical/mode-system/README.md` 逐篇刷新（F-2: 17d，fbcbeb73 命中——页脚 2026-11-22 / 实证提交 2026-12-09）；验证：复核表行落档 + diff 仅页脚两行
- [ ] 2.3 `docs/technical/norm-ownership/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 2.4 `docs/technical/report-renderer/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 2.5 `docs/technical/shared-engine/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行

## 3. getting-started/（2 篇）

- [ ] 3.1 `docs/getting-started/installation.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 3.2 `docs/getting-started/quick-start.md` 逐篇刷新（F-2: 20d，eb5dec1f 命中——页脚 2026-11-20 / 实证提交 2026-12-10）；验证：复核表行落档 + diff 仅页脚两行

## 4. architecture/（6 篇）

- [ ] 4.1 `docs/architecture/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 4.2 `docs/architecture/system-model.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 4.3 `docs/architecture/technology.md` 逐篇刷新（F-2: 21d）；验证：复核表行落档 + diff 仅页脚两行
- [ ] 4.4 `docs/architecture/compatibility.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 4.5 `docs/architecture/data-model.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 4.6 `docs/architecture/deployment.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行

## 5. user-guide/（3 篇）

- [ ] 5.1 `docs/user-guide/maintainer.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 5.2 `docs/user-guide/operator.md` 逐篇刷新（F-2: 21d）；验证：复核表行落档 + diff 仅页脚两行
- [ ] 5.3 `docs/user-guide/project-owner.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行

## 6. reference/ 根（6 篇；norm-map.md 页脚 2026-12-11 近期已刷，预期快照免刷，仍逐篇核实质修订日确认）

- [ ] 6.1 `docs/reference/loops.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 6.2 `docs/reference/mode-matrix.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 6.3 `docs/reference/norm-map.md` 逐篇核对；验证：复核表行落档（刷新或「已合规，免刷」）
- [ ] 6.4 `docs/reference/objects.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 6.5 `docs/reference/report-schemas.md` 逐篇刷新（F-2: 19d）；验证：复核表行落档 + diff 仅页脚两行
- [ ] 6.6 `docs/reference/skill-map.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行

## 7. reference/contracts/（9 篇）

- [ ] 7.1 `docs/reference/contracts/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.2 `docs/reference/contracts/declaration.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.3 `docs/reference/contracts/evidence.md` 逐篇刷新（F-2: 19d）；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.4 `docs/reference/contracts/ledger.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.5 `docs/reference/contracts/lifecycle-object.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.6 `docs/reference/contracts/loop.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.7 `docs/reference/contracts/norm-ownership.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.8 `docs/reference/contracts/reclaim.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 7.9 `docs/reference/contracts/report.md` 逐篇刷新（F-2: 19d）；验证：复核表行落档 + diff 仅页脚两行

## 8. concepts/（1 篇）

- [ ] 8.1 `docs/concepts/product-philosophy/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行

## 9. docs/ 根（2 篇）

- [ ] 9.1 `docs/README.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行
- [ ] 9.2 `docs/charter.md` 逐篇刷新；验证：复核表行落档 + diff 仅页脚两行

## 10. 验收与证据（29 篇差值归零）

- [ ] 10.1 逐篇复核表成册落档（29 行齐备），逐行满足「新页脚 = 最后实质修订日」、差值（页脚 vs 实质修订日）归零；验证：复核表在迭代 test-reports 落档且逐行齐备
- [ ] 10.2 机械面对拍：补刷后复跑 `python skills/aind-project-audit/scripts/footer_freshness.py --root .`，残差逐条归因且仅允许 design D4 两类形态（补刷提交自身造成的 delta / 实质修订之后的后置格式·锚点·元数据提交）；验证：复跑输出落档 + 残差归因逐条对照，无两类之外的未解释残差
- [ ] 10.3 格式面回归：`python skills/_shared/tests/check_docs.py .` rc=0；验证：贴输出
- [ ] 10.4 预排与快照差异修正：与 1.2 基线对拍，快照外篇目（已合规）在复核表记「已合规，免刷」，快照新增候选按统一判据补执行；验证：差异记录落档

## Workflow follow-up

- 归档随本批走 `aind-feature-qualify` → `aind-feature-admit` 主链；台账 F-205 件1 关闭注记交 admit 复核。
- 下轮 `aind-project-audit` C1 格复跑复核。
- 1.3.0 打 tag 前确认本 change 已合并（页脚时效属打 tag 前合规义务面，`norms/core/AGENTS-docs.md` §1.4）。
