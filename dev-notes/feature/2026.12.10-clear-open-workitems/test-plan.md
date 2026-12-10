# 迭代测试计划：2026.12.10-clear-open-workitems

- 分支：feature/clear-open-workitems
- 批次：2026.12.10

## 覆盖取舍

- 逐项覆盖：R-1（checker 单测）、R-2（CLI 基线测试）、R-3（docs 守卫）、R-4（契约守卫）、R-5（台账测试）、R-6（norm 守卫）、R-7（docs 守卫）、R-8（norm 守卫）、R-9（norm 守卫）、R-10（norm 守卫）、R-11（norm 守卫）、R-12（docs 守卫）、R-13（defaults YAML 解析）、R-14（skill budget 测试）、R-15（docs / norm 守卫）、R-16（cache / engine 测试）、R-17（仓根引用复核 + norm 守卫）、R-18（volume 报告）、R-19（docs 守卫）、R-20（norm 守卫）。
- 本迭代以规范 / 文档 / 台账 / checker 为主，unit 覆盖确定性脚本与 checker（台账、缓存、预算、检查器），成本低、回归面大，取 `needed`。
- systest 在真实 norms 根上跑全套守卫（`check_norms` / `check_docs` / `check_skill_contracts` / 快照 / 副本 / BOM / `precommit`），验证「规范 ↔ 守卫」契约成立，取 `needed`。
- e2e 不取：diff 面不含 `deploy/` 与应用镜像清单，零工作负载项目；部署域回归由 master 集成验证承载。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "台账 / 缓存 / 预算 / checker 均为确定性脚本，unit 可在秒级覆盖边界；本批新增测试 3 组（entry freshness、skill budget、cache 版本化）"
  - layer: systest
    stance: needed
    reason: "规范与守卫本身改动，只有在真实 norms 根跑六守卫 + 快照 + 副本 + BOM 才能证明「规范 ↔ 守卫」契约成立"
  - layer: e2e
    stance: not_needed
    reason: "人判：diff 面不含 deploy/ 与应用镜像清单（零工作负载），不触及集群部署与端到端场景；部署域回归由准入侧 master 集成验证承载。确认人：会话用户；时间：2026-12-10"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 退出码 0（基线 956 passed + 本批新增用例）；`cd cli && npm test` 128 passed。
- systest：`check_norms.py .` errors=0（advisory 12 条不新增）；`check_docs.py .` OK；`check_skill_contracts.py` 0 命中；`check_bom_free.py .` 0 处；`sync_core_snapshot.py --check` 与 `check_skill_copy_sync.py` 0 不一致；`ledger.py precommit` 0。
- e2e：不适用（见分层表态），准入侧 T2 按 `integration-standards.md` 记 `not_executed` 并由 master 集成验证承载。
