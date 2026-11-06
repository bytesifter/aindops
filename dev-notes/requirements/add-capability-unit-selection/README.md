# 迭代需求：add-capability-unit-selection

> 上游：`../../openspec/changes/archive/2026-11-06-add-capability-unit-selection/proposal.md`（Why / What Changes 全文；change 已于 master 收口归档）
> 技术方案：`../proposals/add-capability-unit-selection/README.md`；测试计划：`../test-plans/add-capability-unit-selection/README.md`
> 最后更新：2026-11-06

## 需求清单

| 序号 | 需求 | 优先级 | 判据摘要 |
|------|------|--------|----------|
| R-1 | 选择型供给：`--only <单元>[,…]` 取指定单元 + `pre` 传递闭包，拓扑序为全集序过滤 | P0 | 选择集含闭包全部单元、不含无关单元；未建单元名 / 空值非零退出（fail-closed，不静默回落整集） |
| R-2 | 闸门输入收窄到选择集：闭包含 `risk=env` 单元时照旧出确认单并 HOLD（rc=3、零写流量）；闭包不含则直接按幂等收敛执行 | P0 | 窄路径可行且不可绕闸（选择只能缩小计划，[禁止] 放大或绕过闸门） |
| R-3 | 缺省行为零变更：不带 `--only` 即整集供给，现行语义逐字一致 | P0 | `owner-gate.test.sh` 整集五态用例保持全绿 |
| R-4 | 唯一入口转发：`machine.sh` 转发 `--plan` 与 `--only`（修复「未知参数」派发缺口） | P1 | `machine.sh repair --plan` 退出 0 并打印拓扑序；`--only` 同传且选择集生效 |
| R-5 | 就绪判定口径不随选择收窄：末段 `check` 仍判整机就绪，报告标注本次执行范围 | P1 | 报告同时呈现「本次动的」与「整机现状」，不产出按范围裁剪的假绿 |

## 下游承接项

无（`metadata.distribute: false`，无下游项目契约影响；`norms/AGENTS-docs.md` §三「契约影响下游项目」行不适用）。
