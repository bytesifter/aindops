# 迭代测试计划：workitem-ledger-closure

本文件按 `skills/_shared/templates/dev-notes/test-plan.md` 模板结构填写（三段契约；受众：机器读面 = 骨架 fence 含 test-stances 表态段，人读面 = 正文，交接面 = 无）。外层骨架 fence 用 4 反引号，内层 test-stances 为 3 反引号。

````markdown
# 迭代测试计划：workitem-ledger-closure

- 分支：feature/workitem-ledger-closure
- 批次：2026.11.18

## 覆盖取舍

- R-2 / R-3 的机械面全部有可执行断言：unit 层（`test_workitem_ledger.py` 11 例 + 两个 checker 行为）即可闭环，不需要部署目标机即可复算。
- R-1 / R-4 的流程面（SKILL 编排、提交落库）由静态契约守卫（check_skill_contracts 的模式表判据、mode-matrix 一致）+ 准出时人工行为验收（一次 register 后 `git status --porcelain dev-notes` 为空）承接；systest / e2e 面向入口动词与集群行为，本轮无入口改动，不值得为其建套件。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "机械核心与守卫的可复算判据全在 unit 层：test_workitem_ledger.py 11 例 + check_issue_ledger / check_demand_backlog + check_skill_contracts"
  - layer: systest
    stance: not_needed
    reason: "本轮不改 deploy/deploy.sh 与任何入口动词面，systest 28 套件覆盖的入口契约不受影响"
  - layer: e2e
    stance: not_needed
    reason: "全动词演练面向入口部署链，本轮零工作负载入口无行为变化；流程行为由 unit 断言 + 准出行为验收承接"
```

## 通过标准

- unit：`pytest skills/_shared/tests/test_workitem_ledger.py` 全绿（≥11 例）；`check_issue_ledger.py` / `check_demand_backlog.py` 对现台账 rc=0；`check_skill_contracts.py` rc=0（dispatch 流程行终态与门非 `—`）
- 系统内：不适用（见分层表态 systest 理由）；以 static（shell-syntax）与 checker 电池全绿替代
- e2e：不适用（见分层表态理由）；dispatch 六步序列的端到端行为在 R-4 行为验收（一次真实 register 落库）+ R-1 verify 三态中逐项核对
````

## 与 R 项的覆盖映射

- R-1 → 通过标准「unit：check_skill_contracts」+ 端到端行为验收（R-4 行为验收 / R-1 verify）
- R-2 → unit：`test_workitem_ledger.py` 全部 11 例 + `dispatch-plan` 真实台账冒烟
- R-3 → unit：两 checker rc=0（现台账）+ 负样例（缺 `承接:` 构造行 rc=1，留痕验证报告）
- R-4 → 通过标准「行为验收」：register 后工作区干净 + 提交形态 `docs(ledger): …`
