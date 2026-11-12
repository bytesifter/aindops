# 迭代测试计划：2026.11.12-wire-priority-contract-consumers

- 分支：feature/wire-priority-contract-consumers
- 批次：2026.11.12

## 覆盖取舍

- 本迭代产物全部为规范文本 / 台账数据 / 守卫脚本——验证重心在**单元层**（checker 单测含坏样例逐条命中）与**静态守卫**（`check_norms` / `check_issue_ledger` 对真实产物）；不涉及部署面与集群，真实环境无增量判定价值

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

- unit：`pytest skills/_shared/tests/test_check_issue_ledger.py` 10/10 退出 0
- 静态守卫：`check_norms.py .` 退出 0（errors 0）；`check_issue_ledger.py` 对真实台账 rc=0 且输出 `[issue-ledger] OK`
- 一致性：八文件（四源 + 四副本）`git diff --no-index` 全 0；判据旧措辞 grep 0 命中
- 断言真实命中：评分格式与 `P0 + 暂缓` 坏样例各一次 rc=1（单测内证）
