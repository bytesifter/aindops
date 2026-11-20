# 迭代测试计划：batch-dispatch-and-ledger-close

- 分支：feature/batch-dispatch-and-ledger-close
- 批次：2026.11.20

## 覆盖取舍

- 改动全部落在共享引擎（纯函数 + CLI）、台账 checker、skill 标准文本与规范正文，验证以 unit 层为主：引擎与守卫的行为可用临时仓库 / 夹具直接断言，成本低、风险面覆盖完整。
- 无服务、无部署面行为变化，systest / e2e 不激活；真实批次派发演练作为 unit 之外的端到端冒烟由本迭代在 master 侧手工执行并留痕（tasks 7.3）。
- 覆盖映射：R-1 / R-2 → 批次取数与批次校验用例；R-3 → 在途派生四态；R-4 → 承接三段断言；R-5 / R-6 → 台账参与与关闭归口（skill 标准面）；R-7 → 派发校验按全 ref 匹配；R-8 → 判据与默认值口径。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎（plan_dispatch / parse_carrier / derive_in_flight / verify_dispatch_targets）与两本台账 checker 均有可断言判据"
  - layer: systest
    stance: not_needed
    reason: "无系统内服务行为变化：改动为脚本纯函数、文本标准与规范正文，无交互面"
  - layer: e2e
    stance: not_needed
    reason: "无部署面行为变化（零工作负载，deploy/ 空镜像清单）；批次派发的端到端冒烟由 tasks 7.3 手工演练并留痕"
```

## 通过标准

- unit：`pytest skills/_shared/tests/test_workitem_ledger.py skills/_shared/tests/test_check_issue_ledger.py skills/_shared/tests/test_check_demand_backlog.py -q` 全绿；全量 `pytest skills/_shared/tests -q` 全绿。
- 守卫：`check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全 rc=0。
- 真台账：`check_issue_ledger.py` / `check_demand_backlog.py` 对 `dev-notes/` 两本 rc=0；`dispatch-plan` 双跑 `anomalies` 为空、`in_flight_source=ledger`。
- 演练：master 侧 N≥2 批次派发后 `dispatch-verify --feat-dir … --item … --require-worktree` rc=0。

**最后更新**：2026-11-20
**版本**：0.1
