# 迭代测试计划：converge-article-docs

- 分支：feature/converge-article-docs
- 批次：2026.11.29

## 覆盖取舍

- 本迭代为文档 / 规范型：无新增代码 / 单测用例；按人裁三层全 needed，unit 层执行现有 `python -m pytest skills/_shared/tests` 全量回归，确认既有 checker 断言未被规范改动破坏。
- 规范正文的正确性由 checker 套件承载（`check_norms` / `check_docs` / `check_contracts` / `check_skill_contracts`）——本轮机械判据面，作 systest。
- 三套规则集样本（产物形态 / 系列引用 / 代码引用）证明规范可被 `and-article-validate` 抽取并给出预期结果；属 systest 证据。
- 五项目复校与设计审计复跑是只读分析，不作为 e2e 证据。
- e2e 按人裁全层执行：零工作负载、部署域全动词演练成本低，用于证明规范 / 文档改动未扰动主干；不做性能 / 压测（无运行时行为变更）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "人裁三层全 needed（2026-11-29 22:15）：本迭代无新增单测；unit 层跑全量 pytest，确认既有 checker 断言未被规范改动破坏"
  - layer: systest
    stance: needed
    reason: "checker 四件套 + 三套规则集样本是本轮唯一机械判据面，全绿为准出前置"
  - layer: e2e
    stance: needed
    reason: "人裁三层全 needed：零工作负载部署域全动词演练成本低，证明规范 / 文档改动未扰动主干 build→up→check→smoke→recycle→entry-contract"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests` 全绿（既有 checker 断言回归；本轮无新增用例）。
- systest：`python skills/_shared/tests/check_norms.py .` errors=0；`check_docs.py .` OK；`check_contracts.py .` OK；`check_skill_contracts.py` 0 处命中；三套规则集样本结果符合 R-5 / R-7（合法形态 0 findings、裸 `§` 1、裸代码引用 1、本仓 8 篇 0）。
- e2e：`deploy` 全动词演练（build → up → check → smoke → recycle → entry-contract）全绿，且 `entry-contract` 契约套件通过。
