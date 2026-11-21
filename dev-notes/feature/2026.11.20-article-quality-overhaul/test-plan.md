# 迭代测试计划：article-quality-overhaul

- 分支：feature/article-quality-overhaul
- 批次：2026.11.20

## 覆盖取舍

本轮 diff 面 = `norms/AGENTS-article.md`（条款）+ `skills/and-article-validate`（引擎 python + SKILL.md）+ `dev-notes/analysis`（基线报告）+ 三个 change 工件。被测对象集中在 skill 引擎 python：unit 层经入口 shared-runner 载体跑 `andops` / `cli` 两单位（python 单测在 Job 内执行）。systest 的被测对象（deploy 入口契约、CLI 契约）本轮零改动；e2e 依赖运行时应用链，而本仓 deploy 域为**零工作负载**（空镜像清单），且本轮无环境面改动——两层显式豁免。本地已预跑的引擎单测（21 + 10 全绿）只作开发期验证，不替代 unit 层证据（执行位置 ≠ 层语义）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "skills/and-article-validate 引擎改动（decode_text + 锚定校验）有 python 单测，经入口 shared-runner 载体跑 andops / cli 两单位取指纹证据"
  - layer: systest
    stance: not_needed
    reason: "systest 被测对象为 deploy 入口契约与 CLI 契约，本轮 diff 零触及两者行为面"
  - layer: e2e
    stance: not_needed
    reason: "本仓 deploy 域零工作负载（空镜像清单），本轮无环境面改动，e2e 无运行时对象"
```

## 通过标准

- R-1 / R-2：unit(andops) `test --layer unit --app andops` Job rc=0（内含 `test_engine.py` 锚定 gap 与 BOM 命中回归），junit 0 失败 0 错误，证据绑定本轮代码指纹
- R-5（单元面）：unit(cli) `test --layer unit --app cli` Job rc=0，junit 0 失败 0 错误
- checks（shell-syntax）：`bash -n` 全脚本 rc=0，证据落 `latest/checks/shell-syntax.json`
- R-3 / R-4（静态守卫）：`check_norms.py .` rc=0（两条款章号 / 锚 / 元数据 / 复述全过）
- 迭代面静态守卫：`check_issue_ledger.py` / `check_demand_backlog.py` rc=0（本轮未改台账，跑通即可）
