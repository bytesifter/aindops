# 迭代测试计划：2026.11.12-wire-priority-contract-consumers

- 分支：feature/wire-priority-contract-consumers
- 批次：2026.11.12

## 覆盖取舍

- R-1（判据记法定版）：由静态守卫覆盖——判据旧措辞 grep、`check_norms.py .` 全项；无运行时行为可测
- R-2 / R-3（台账迁移与守卫同步，同轮耦合）：由 unit 层覆盖——`test_check_issue_ledger.py` 坏样例逐条命中（评分格式 / `P0 + 暂缓`）+ `test_repo_ledger_passes` 真实台账系统态输入
- R-4（四收口标准指针）：静态一致性覆盖——四标准 grep 指针 + 八文件 diff
- 本迭代产物全为规范 / 数据 / 守卫脚本，无部署面与集群依赖，systest / e2e 无增量判定价值；unit 层按声明面 `test_units`（andops / cli）经入口在目标机执行

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "checker 断言集（评分格式 / P0 状态 / 9 列）唯一机械验证面，坏样例必须逐条真实命中"
  - layer: systest
    stance: not_needed
    reason: "守卫脚本纯本地标准库执行，无部署面与集群依赖；真实台账即系统态输入，已由 check_issue_ledger rc=0 与 test_repo_ledger_passes 覆盖"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载仓（deploy/ 空镜像清单），无端到端业务链路可验"
```

## 通过标准

- R-1：判据文件旧措辞 0 命中；`check_norms.py .` 退出 0（errors 0）；版本字段 0.2
- R-2：`check_issue_ledger.py` 对真实台账 rc=0（开放表 9 列 22 行评分列原子记法、证据列无残留）
- R-3：`pytest skills/_shared/tests/test_check_issue_ledger.py` 10/10（评分格式坏样例、`P0 + 暂缓` 坏样例、`P0 + 已派发` 合法正例各一次真实命中）；源面与副本 `git diff --no-index` 全 0
- R-4：四标准 grep 指针各命中 1 处且不含判据维度 / 权重 / 标签表内容；八文件 diff 全 0
- unit 层（andops / cli）：经入口 `test --layer unit` 在目标机执行，junit 全绿且 `summary.json` 判 pass；失败即停
- 断言真实命中：评分格式与 `P0 + 暂缓` 坏样例各一次 rc=1（单测内证）
