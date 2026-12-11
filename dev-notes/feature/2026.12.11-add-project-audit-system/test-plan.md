# Test Plan（草案 · 分层表态待人确认）

> 执行入口：aindops 零工作负载（deploy/ 空镜像清单）——systest / e2e 经入口动词在本迭代**不适用**（接口清单核对记「不适用」，见 openspec/config.yaml context 接口清单段）。

- **unit（T1 层）**：skill 单测 `skills/aind-project-audit/tests/`（7 通过）+ 全套守卫 10 checker（contracts / core_snapshot / copy_sync / budget / docs / norms / norm_map / trigger_load / issue_ledger / demand_backlog 全 rc=0，输出见任务 4.1 留痕）
- **systest（T2 层）**：冒烟首跑即集成验证——C1 实跑与 F-205 逐条一致（回归锚）、C6 出 46 候选、语义格 N1 抽样证据指针化；报告 `dev-notes/analysis/2026.12.11-project-audit-smoke/README.md`
- **e2e（T3 层）**：不适用（零工作负载，无应用入口）
- **回归锚**：C1 命中四篇 = `docs/getting-started/quick-start.md` + `docs/technical/{mode-system,assessment,report-renderer}/README.md`（F-205 证据）

## 分层表态（待人确认）

| 层 | 表态 |
|---|---|
| unit | 待确认（建议：必达） |
| systest | 待确认（建议：冒烟报告代证） |
| e2e | 待确认（建议：不适用） |

**最后更新**：2026-12-11
**版本**：1.3.0
