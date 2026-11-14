# 迭代技术方案：define-skill-classification

- 分支：feature/define-skill-classification
- 批次：2026.11.14

## 背景与约束

- `AGENTS-skill.md` 仍是 skill 级「流程类 / 能力类 / 入口层」；`mode-schema.md` 与 2.x 系统模型已是 mode 级类型；两者直接冲突。
- 16 个 `and-*` skill（本 worktree；W6 `and-requirement-harvest` 不在，落地后 17）；`machine-manage` 5 mode（3 flow + 2 capability）。
- 本 change 只改规范 / docs / description / checker；不改运行时行为；不实施 D-06「所有 skill 单 mode 化」。
- `dev-notes/` 台账单写者：本 feature worktree 不写 `issues.md` / `backlog.md`；F-40 只记「已修」证据。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | skill = 载体 / 包；`mode` = 类型单位；`flow` / `capability` 属于 mode | 消除 skill 级与 mode 级两套分类；一个 skill 可包多个 mode | 保留 skill 级三分类（否决：与 2.x 及 machine-manage 直接冲突） |
| D2 | 只保留 flow / capability；不新增 `procedure` | 两类型已覆盖；capability 可带方法；加第三类会把 5 审计 + harvest 重分类 | 加 `procedure`（暂缓：重分类面大，收益不足） |
| D3 | capability 可带内部方法；方法不是流程状态机 | harvest 五轮、审计 Step 0-5 是方法，不是无 gate 的流程 | 把“有步骤”判 flow（否决：会逼所有审计成 flow） |
| D4 | 删除 skill 级类型表；`mode-matrix` 为唯一 skill × mode 清单 | 14 / 16 / 17 计数已撞三次；双份清单必漂移 | 保留清单并继续改计数（否决：重复编辑） |
| D5 | checker 补 `line` / `path` / `contracts` / 禁 skill 级标签 | 2.x 声明了字段，原 checker 只查四分之一 | 只查 type / terminal / gate / path（否决：声明不实） |
| D6 | W3/W4/W6 的计数 / Q2/Q4 / 五轮任务用 update-change 收敛；不在 W7 内改 | W7 是单写者；跨 change 更新在各自 worktree | 在 W7 内直接改三个 change（否决：跨 worktree 越权） |
| D7 | F-40 Q2/Q4/Q5 已修；Q1 归 W4、Q3 归 F-37；D-06 只留边界不实施 | 台账一行一个状态，不能部分关闭；D-06 是架构需求 | 整条关闭 F-40（否决：Q1/Q3 未闭）；实施 D-06（否决：范围爆炸） |

## 关键取舍

- 选“两类型 + capability 方法”，放弃 `procedure` 第三类：少一层分类，代价是“只读多步分析”仍归 capability，需要靠 description / references 说明方法。
- 选“删除 skill 级清单、改指 mode-matrix”，放弃“在 AGENTS-skill 维护计数”：少一处漂移，代价是 W3/W4/W6 的计数任务需 update-change 收敛。
- 选“checker 收紧”，放弃“只查声明四字段”：能拦住非法线 / 路径 / 契约 / 标签，代价是 16 skill 需全量复检（已通过）。
- 选“F-40 只记已修、不整条关闭”，放弃“为关闭而关闭”：台账保持真实，代价是 Q1/Q3 仍开。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
