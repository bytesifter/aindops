# 迭代测试计划：add-project-audit-system

- 分支：feature/add-project-audit-system
- 批次：2026.12.11
- 上游需求：[requirements.md](requirements.md)「判据摘要」；技术决策：[design.md](design.md)「决策摘要」

## 覆盖取舍

- 改动面 = `skills/aind-project-audit/`（新增：SKILL.md + references 五文件 + scripts 三件 + tests 两件）、`norms/core/AGENTS-audit.md`（新增规范）+ `norms/`、`docs/`、根 `AGENTS.md` 的合并措辞改写 + 四家审计 skill 退役。**unit 层以 andops 单位全量承载**：新增单测 7 项（C1/C6 fixture 仓）随 `pytest skills/aind-project-audit/tests` 执行，守卫面随 `skills/_shared/tests` 十 checker 全绿留痕（任务 4.1）。
- **systest 显式豁免（not_needed）**：systest 载体面 = pytest `skills/_shared/tests` 与 `skills/*/tests/*.test.sh`（bash 套件面）——本分支 bash 套件零触及；`skills/_shared/tests` 本身的测试变化（新增 skill tests）已随 unit 层 andops 单位全量执行（先例 2026.11.07-add-async-test-verbs 同口径）；零工作负载无构建产物。
- **e2e 显式豁免（not_needed）**：本分支未触及 `deploy/` 域与入口运行时动词（纯规范 / docs / skill 面，零工作负载），e2e 全动词真机路径无新义务——master 侧 T2 集成验证照旧全跑（不继承计划豁免）。
- 义务对账基准 = `deploy/project.yaml` `test_units`（andops：unit+systest / cli：unit / e2e 恒项目一份）；本轮激活 unit（andops + cli）；systest / e2e 豁免理由即表态段 reason。
- **内容面**：norm（本迭代触及 `norms/core/AGENTS-audit.md` 新增 + 三份 core 契约措辞改写）→ 准出内容面审计走 `aind-project-audit` 规范面组（机械 `check_norms` + 语义抽查，结论入验证报告）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 改动面 = skills/aind-project-audit 新增（SKILL.md + references 五文件 + scripts 三件 + tests 两件）+ 四家审计 skill 退役 + norms/AGENTS-audit.md 新增 + catalog 措辞改写；andops unit 单位（pytest skills/_shared/tests 与 skills/aind-project-audit/tests）直接覆盖新增单测 7 项与守卫面；per_check 七项静态检查（shell-syntax / check-norms / check-norm-map / check-core-snapshot / check-skill-contracts / check-docs / check-skill-copy-sync）随证据管线执行
  - layer: systest
    stance: not_needed
    reason: systest 载体面 = pytest skills/_shared/tests 与 skills/*/tests/*.test.sh（bash 套件面），本分支 bash 套件零触及；skills/_shared/tests 本身的测试变化已随 unit 层 andops 单位全量执行（先例 2026.11.07-add-async-test-verbs 同口径）；零工作负载无构建产物——无剩余 systest 义务
  - layer: e2e
    stance: not_needed
    reason: 本分支未触及 deploy/ 域与入口运行时动词（纯规范 / docs / skill 面，零工作负载），e2e 全动词演练真机路径无新义务；master 侧 T2 集成验证按 profile 照旧全跑，不继承本计划豁免
```

## 通过标准

- **unit（可判定标准，先于复核锁定）**：`pytest skills/aind-project-audit/tests` pass=7 fail=0；全套守卫 `check_skill_contracts` / `check_core_snapshot` / `check_skill_copy_sync` / `check_skill_budget` / `check_docs` / `check_norms` / `check_norm_map` / `check_trigger_load` / `check_issue_ledger` / `check_demand_backlog` 全 rc=0（任务 4.1 留痕）
- **C1 回归锚**：`footer_freshness.py --root .` 候选含 F-205 四篇（quick-start 20d + 三篇 17d）
- **systest / e2e**：表态段显式豁免（`not_needed` + 理由），无证据义务；master T2 照旧全跑
- **审计冒烟**：循环对账表五态齐全（`dev-notes/analysis/2026.12.11-project-audit-smoke/README.md`）

## 计划 → 需求映射（R-<n> 引用）

| 计划项 | 覆盖需求 | 判据出处 |
|---|---|---|
| unit andops 单位（新增单测 7 + 守卫面） | R-1 / R-2 / R-3 / R-5 | requirements「判据摘要」R-1 / R-2 / R-3 / R-5 |
| C1 回归锚（footer_freshness.py） | R-4 | requirements「判据摘要」R-4 |
| unit cli 单位 | R-2（退役不触 cli 面，回归不红） | requirements「判据摘要」R-2 |
| 审计冒烟（五态对账） | R-3 | requirements「判据摘要」R-3 |
| 台账联动核对（F-205 / F-206 待修保持） | R-5 | requirements「判据摘要」R-5 |

**最后更新**：2026-12-11
**版本**：1.3.0
