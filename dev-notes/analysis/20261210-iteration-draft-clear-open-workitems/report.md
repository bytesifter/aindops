# 迭代三件套起草报告：clear-open-workitems

- 迭代标识：`feat_dir = clear-open-workitems`；目录 `dev-notes/feature/2026.12.10-clear-open-workitems/`（页脚 `**批次**：2026.12.10`、`**change 清单**` 20 项、`**内容面**：mixed`）
- 入口指纹：`branch=master` / `worktree=D:/code/andops` / `host=LAPTOP-54A5IK37` / `session=N/A（宿主不支持会话映射）`
- 结论：**三件套已存在，不覆盖**；本报告只列建议增补与未覆盖项。

## 一、输入解析

| 输入 | 结果 |
|---|---|
| 迭代页脚 | 已读：批次 2026.12.10；change 清单 20 项；内容面 mixed；无 `**分支**` 行（声明制，已按新格式） |
| change 工件 | 20 项均已归档到 `openspec/changes/archive/2026-12-10-<change>/`（proposal / design / tasks 可读） |
| diff | `git diff master...HEAD` 为空（本迭代已并入 master，当前在 master；无法从 diff 派生本轮改动面） |
| 既有三件套 | `requirements.md` / `design.md` / `test-plan.md` 均存在且已通过 `docs_triad`（requirements ok / design ok / test-plan ok / cross_refs ok） |

## 二、既有三件套覆盖核对

| 目标 | 现状 | 核对结论 |
|---|---|---|
| requirements 需求清单 | R-1..R-20，逐条对应 20 个 change | 覆盖完整；每条有判据摘要 |
| requirements 优先级 | P0：R-5；P1：R-1 / R-17 / R-16 / R-14；其余 P2 | 有依据，无空等级 |
| design 决策摘要 | D1..D10（按主题分组 20 个 change） | 覆盖完整；未逐 change 标注所属 D |
| test-plan 覆盖取舍 | 一行逐项列出 R-1..R-20 的验证面 + 三层取舍 | 覆盖完整；未逐 R 标证据路径 |
| test-plan 分层表态 | unit needed / systest needed / e2e not_needed（确认人：会话用户；时间：2026-12-10） | 已有人确认，**无需再确认**；本 skill 不改写 |

## 三、建议增补（非冲突，不覆盖）

1. **requirements：加 `R ↔ change` 映射表**。当前 20 条 R 的文本已隐含 change 名，但没有一列可机械对拍；加一列 `承载 change` 可让准入 / 审计按 R 反查。
2. **design：D1..D10 后补「覆盖 change」列**。10 个决策组承载 20 个 change，当前需读者自行推断分组；补一列即可闭合。
3. **test-plan：加 `R → 证据` 矩阵**。通过标准已写命令与计数，但未把每条 R 指到 `latest/<层>/<单位>/summary.json` 或 `latest/checks/<name>.json`；补矩阵可让 G3 逐项对账。
4. **test-plan 与 requirements 的 R 引用是「一行区间式」列举**（R-1…R-20 同一行），`cross_refs` 已判通过；若后续审计要求逐行，可按 §三-1 的矩阵自然拆行。

## 四、待确认的三行（仅槽位）

| 层 | 建议 stance | 建议理由 | 状态 |
|---|---|---|---|
| unit | needed | 台账 / 缓存 / 预算 / checker 均为确定性脚本，秒级覆盖边界 | 已在既有 test-plan 确认（会话用户 2026-12-10） |
| systest | needed | 规范与守卫本身改动，需真实 norms 根跑六守卫 + 快照 + 副本 | 同上 |
| e2e | not_needed | diff 面不含 `deploy/` 与应用镜像清单；部署域回归由 admit T2 承载 | 同上 |

> 本报告不代人选表态；以上三行已在既有 `test-plan.md` 由人确认，故本 skill 不再写入。

## 五、未覆盖项与原因

- **diff 面**：本迭代已并入 master，`master...HEAD` 为空；无法用 diff 校验「三件套 ↔ 实际改动」的逐文件对应，只能以归档 change 工件 + 已入库证据为准。
- **5 个存量 complete change**（F-201：add-benchmark-minimal-rerun / add-injection-policy-benchmark / rebuild-article-latest-data / reframe-article-misuse / rewrite-article-readability）不在本迭代 `**change 清单**` 内，未纳入三件套；它们由 admit 另行归档。
- **M / T 册 9 条**不在本迭代范围（用户口径：只做需求与问题）。
- **未生成证据**：按 skill 边界，本报告不跑测试、不写 `test-reports/`；证据已由 qualify / admit 产出。

**最后更新**：2026-12-10
**版本**：0.1
