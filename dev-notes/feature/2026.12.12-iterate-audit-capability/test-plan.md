# 迭代测试计划：iterate-audit-capability（审计能力二轮演进）

- 分支：feature/iterate-audit-capability
- 批次：2026.12.12

## 覆盖取舍

- 本轮改动面 = norms/core/AGENTS-audit.md + AGENTS-docs.md 一行 + retired-names.yaml + agents-defaults.yaml 取值段 + skills/aind-project-audit（scripts/references/tests）+ skills/_shared/tests（check_norms 锚归属 + test_footer_freshness 时间炸弹）+ run-standards/SKILL.md 编排
- unit 层以 andops 单位（pytest skills/aind-project-audit/tests、skills/_shared/tests 相关用例）直接覆盖全部引擎与 checker 修复点；per_check 守卫（check-norms / check-norm-map / check-bom-free / check-skill-contracts / check-skill-copy-sync / check-docs / check-trigger-load）随证据管线执行并落 latest/checks
- systest 载体面（bash 套件）零触及；e2e 真机路径因 deploy/ 域零触及而无新义务；master 侧 T2 集成验证按 profile 照旧，不继承本计划豁免

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 改动面 = tree_view 引擎二轮（白名单/C5 降噪/五源/占位细化/checker_map/偏离对拍）+ check_norms 锚归属 + footer_freshness 时间炸弹修复 + 规范词族入文；andops unit 单位直接覆盖 25 项单测（tree_view 18 + anchor 4 + footer 3）
  - layer: systest
    stance: not_needed
    reason: systest 载体面 = bash 套件，本分支零触及；skills/_shared/tests 的 Python 用例变化已随 unit 层 andops 单位执行（先例 2026.12.11-add-project-audit-system 同口径）；零工作负载无构建产物
  - layer: e2e
    stance: not_needed
    reason: 本分支未触及 deploy/ 域与入口运行时动词（norms / skills / docs-reference / 取值面，零工作负载），e2e 真机路径无新义务；master 侧 T2 集成验证按 profile 照旧，不继承本计划豁免（会话用户确认：2026-12-12）
```

## 通过标准

- 需求覆盖（逐项引用）：R-1 / R-2 / R-3 / R-4 / R-5 / R-6 / R-7 / R-8 / R-9——unit 层证据逐项兑现：R-1 / R-2 / R-3 由 `check_norms.py .` errors=0 承载（词族与坐标在场、五格状态改写、沉淀标记）；R-4 / R-5 / R-6 / R-7 / R-9 由 `pytest skills/aind-project-audit/tests skills/_shared/tests/test_check_norms_anchor.py` 29 用例承载（引擎判定 / 锚归属 / 主题解析 / 偏离对拍 / 时间炸弹）；R-8 由 `check_docs.py` rc=0 承载（编排条目在场）
- unit：`python -m pytest skills/aind-project-audit/tests skills/_shared/tests/test_check_norms_anchor.py -q` 全绿（29 passed 基线）；`check_norms.py .` errors=0
- systest：七守卫（check-norms / check-norm-map / check-bom-free / check-skill-contracts / check-skill-copy-sync / check-docs / check-trigger-load --paths+--report）各自 rc=0（先例口径，随 checks 证据落盘）
- e2e：不适用（not_needed 显式豁免）；master 侧 T2 按 profile 承载
