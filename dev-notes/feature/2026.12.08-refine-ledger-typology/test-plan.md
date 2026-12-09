# 迭代测试计划：refine-ledger-typology

- 分支：feature/refine-ledger-typology
- 批次：2026.12.08

## 覆盖取舍

- 本计划覆盖 **R-1..R-6 全部**：unit 行为回归承载 R-1 / R-2 的落地面（ledger.py doc_header 行为守卫 `test_ledger_doc_header`、判据文本由 `check_norms` 0 error 复核）；R-3 / R-5 / R-6 的文本与口径面由 static（shell-syntax 载体执行）与 `check_norms` 承载；R-4 由 `check_norms` 对 glossary 的复核承载。
- 本变更为治理标准文本（ledger-standards §二）+ 引擎册头常量（ledger.py doc_header）+ 装配副本同步，无 deploy 入口触碰：验证重心压在机械守卫面（禁 skill 名守卫 / 四册 checker / precommit 投影对拍 / check_norms）与全量 pytest（含 test_ledger_doc_header、test_ledger_retype、对拍用例 test_repo_backlog_passes 等台账引擎行为回归），实测 rebase 后 889 passed。
- systest / e2e 为部署链路层（build / up / 部署验证），与本变更触碰面（skills 标准 + norms glossary + 引擎常量）无交集；治理标准文本的语义判读由 norms 审计通道（check_norms + 人工复核）承载，不进部署链路——经人确认不当（2026-12-09，成本 > 风险）。
- 收口轮 retype 四笔的验证不在本计划内（属收口动作，验收 = precommit 绿 + check_milestone_ledger rc=0 + dispatch-plan 复跑）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "全量 pytest（skills/_shared/tests，889 条）为唯一行为回归面：覆盖禁名守卫 / retype 引擎回归 / 投影对拍；通过标准见本计划「通过标准」节"
  - layer: systest
    stance: not_needed
    reason: "人判：触碰面（skills/aind-workitem-register 标准 + norms/core/AGENTS-glossary + ledger.py doc_header 常量）无 deploy 入口与被测单位交集（依据本计划「覆盖取舍」节与迭代 design.md D4）；确认人：用户；2026-12-09"
  - layer: e2e
    stance: not_needed
    reason: "人判：同 systest 触碰面口径，无部署链路动作；skip-tests-for-non-program 先例（D-16/D-17/D-18）可循；确认人：用户；2026-12-09"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` rc=0（当前基线 889 passed，含 test_ledger_doc_header 2 passed 与对拍用例 test_repo_backlog_passes）
- static：`python skills/_shared/tests/check_norms.py .` errors = 0（warnings 11 = F-178 既有基线同数）
- 投影：`python skills/_shared/scripts/ledger/ledger.py precommit` ok（投影 ≡ render）
