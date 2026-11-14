# 迭代需求：define-skill-classification

- 分支：feature/define-skill-classification
- 批次：2026.11.14

## 需求清单

- R-1 分类模型收口：skill = 载体 / 包，`mode` = 类型单位；`flow` = 状态 + 终态 + 门，`capability` = 输出/判定 + 无门/终态 + 可带方法
- R-2 capability 可带内部方法；方法不是流程状态机，不因“有步骤”改判 flow
- R-3 description / checker 强制分类规则：类型只进 mode 表；checker 校验 `line` / `path` / `contracts` 并禁 skill 级标签
- R-4 修复 F-40 Q2/Q4/Q5：死引用、章号、14/16/17 计数；F-40 保持「待修」，Q1 归 W4、Q3 归 F-37

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 分类模型是后续 skill / mode / docs / checker 的共同坐标；不先定则 W6、W3、W4 的计数与类型继续漂移 |
| R-2 | P0 | 决定 W6 harvest 是 capability 而非 flow；影响所有“只读多步分析”的归类 |
| R-3 | P1 | 分类规则的执行面；缺 checker 则规范仍可被绕过 |
| R-4 | P1 | F-40 子项修复；Q1/Q3 仍开，不整条关闭 |

## 判据摘要

- R-1：`norms/AGENTS-skill.md` 无 skill 级「流程类 / 能力类 / 入口层」表；`skills/_shared/references/mode-schema.md` 含载体 / mode / flow / capability 判据；`check_norms.py` errors 0。
- R-2：`mode-schema.md` 与 `docs/technical/mode-system.md` 含「capability 可带内部方法；步骤不等于 flow」；`and-machine-manage` 5 mode（3 flow + 2 capability）通过 `check_skill_contracts.py`。
- R-3：本 worktree 16 个 `SKILL.md` 的 description 无类型标签；`check_skill_contracts.py` 模式 0 命中；`test_check_skill_contracts.py` 正 / 负样例覆盖 line / path / contracts / 标签。
- R-4：`AGENTS-skill.md` 无 `ops-skills-manual` / 14 个归类清单；章号连续；`check_norms.py` 0 错误；F-40 Q2/Q4/Q5「已修」证据留痕，F-40 仍「待修」。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
