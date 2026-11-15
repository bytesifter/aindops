# 迭代技术方案：add-requirement-harvest

- 分支：feature/add-requirement-harvest
- 批次：2026.11.15

## 背景与约束

- W7 已合并：`skill = 包`、`mode = 类型单位`；`AGENTS-skill` 不再维护 skill 级计数 / 归类清单；`check_skill_contracts` 已收紧。
- W6 是 capability（`harvest`）/ 单 mode；不改变对象状态，无终态 / 无门。
- 五轮是推荐方法，不是 flow 状态机；义务是 D/F 候选 + 覆盖矩阵 + 证据。
- 只读：不改 docs / skills / `issues.md` / `backlog.md`；报告落 `dev-notes/analysis/`。
- D-06 只记录、不实施；台账交 master 侧。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | skill = 包；mode = 类型单位；`harvest` 是 capability | 与 W7 分类一致；不改变对象状态 | 写成 flow（否决：无终态 / 门） |
| D2 | 五轮是推荐方法，不是硬流程 | capability 可带方法；AI 可合并 / 调整轮次 | 五轮 = 义务（否决：读成无 gate 的 flow） |
| D3 | 报告落 `dev-notes/analysis/`，结构由 reference 定义 | analysis 是动作类，不新增第 9 类报告 | 新增 `_shared/templates/reports/` 类型（否决：范围蔓延） |
| D4 | 只读；D/F 交 `and-workitem-ledger` | 台账单写者；报告是证据，台账是决策 | 边采边写台账（否决：违反单写者） |
| D5 | 运行 W7 已有 checker，不编辑 | W7 已校验 `line` / `path` / `contracts` / 标签 | W6 再改 checker（否决：与 W7 冲突） |
| D6 | D-06 只记录、不实施 | 架构需求，与 2.x D3 冲突；登记在 master 侧 | 在 W6 拆 skill（否决：范围爆炸） |

## 关键取舍

- 选“capability + 推荐方法”，放弃“五轮硬流程”：少一个无 gate 的 flow，代价是 AI 需要按输出义务自组织轮次。
- 选“运行 W7 checker、不改 checker”，放弃“W6 自己覆盖新 skill 的检查”：少一次重复编辑，代价是 W6 必须让 mode 表满足 W7 的 `line` / `path` / `contracts`。
- 选“报告落 analysis、不新增报告类型”，放弃“把 harvest 做成第 9 类流程报告”：少一层模板，代价是报告结构由 skill reference 维护。
- 选“D-06 只记录”，放弃“在 W6 实施单 mode 化”：保持 W6 窄，代价是 D-06 仍为待立项需求。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

**最后更新**：2026-11-15
**版本**：1.0
