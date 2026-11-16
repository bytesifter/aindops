# change↔代码一致性核对报告 2026.11.16-governance-trust

- 时间：2026-11-16 23:18:00
- 分支：feature/governance-trust
- 档位（profile）：delivery
- 被测代码指纹：037d5b02ddd0007b0e6db777d4c32e51995a3feb9a90072b100685835afed9ca
- 核对对象（本步重取）：fix-governance-dataplane-failopen、close-target-worktree-reclaim、add-governance-trust-triad

## 结论

**可复核 CRITICAL 数：0**

- CRITICAL：0（无带 `<file>:<lines>` 证据的收支矛盾，无「声明已删但行为仍在」）
- WARNING：0
- SUGGESTION：0

## 覆盖面与局限

- 三个 change 的 `.openspec.yaml` 均声明 `skip_specs: true`（本仓 `openspec/` 不设 specs）：Spec Coverage / Requirement Implementation Mapping / Scenario Coverage 三项判 **不适用**。
- Design Adherence：逐条核对 design 决策 ↔ 实现载体（下表），未发现矛盾。
- Code Pattern Consistency：新增模块（`data_plane.py`）与既有引擎同构（纯标准库、函数 + docstring、无副作用、随 `skills/_shared/tests` 补测试），命令式脚本无框架引入。

## 逐 change 核对

### fix-governance-dataplane-failopen

| 设计决策 | 实现证据 | 结论 |
|---|---|---|
| D1 外部命令解析（which / PATHEXT） | `skills/_shared/worktree_inventory.py:74-118`（`resolve_executable` + `run`） | 一致 |
| D2 会话归属取宿主目录（正向 mangled） | `skills/_shared/dsh_source.py:171-199`（`project_session_dirs`）、`dsh_sessions.py:56-70,82-131` | 一致 |
| D3 数据面三态 / partial 视同降级 | `skills/_shared/data_plane.py`、`worktree_inventory.py:1256-1268`、`dsh_sessions.py:117-133` | 一致 |
| D4 拒判只落清理方向（solidify 不动） | `skills/_shared/worktree_classify.py:117-135,231-282` | 一致 |
| D5 单一原因码（gate / branch-changes 共用） | `skills/_shared/worktree_gate.py:29-36`、`worktree_branch_changes.py:325-345` | 一致 |
| 计划外扩充 | 无（`disposal` 闭集未扩，仅增 `undecidable` 标记） | 无 |

### close-target-worktree-reclaim

| 设计决策 | 实现证据 | 结论 |
|---|---|---|
| D1 判据① 生成物例外（白名单 + 三前提） | `skills/_shared/references/safety-redlines.md` §三「判据① 例外」 | 一致 |
| D2 乙档「可还原」前置 + 逐对象授权 | `skills/_shared/references/reclaim-contract.md` §一 乙档、§五 判据树 | 一致 |
| D3 判据树③ 授权出口 | 同上判据树第③支 | 一致 |
| D4 演练判据归本迭代、真实删除归准入后 discard | `skills/and-feature-discard/references/discard-standards.md` §九 | 一致 |
| D5 admit 交接 `blocked-human` | `skills/and-feature-admit/references/integration-standards.md` 回收义务段 | 一致 |

### add-governance-trust-triad

| 声明 | 实现证据 | 结论 |
|---|---|---|
| 三件套落盘 | `dev-notes/feature/2026.11.16-governance-trust/{requirements,design,test-plan}.md` | 一致 |
| `docs_triad` 全 ok | 引擎自检：requirements/design/test-plan/cross_refs = ok | 一致 |
| README 声明三项 | `README.md` 页脚 change 清单 = 三条 | 一致 |
| 「延伸想法」不入 R 集合 | 仅在 change proposal / design 记录；requirements 无该节 | 一致 |

## 判定说明

- 本轮无「已声明删除的需求」类收支矛盾，故无 CRITICAL。
- 两处**实现侧发现**（入口页脚解析、分支命名幽灵条目）属既有缺口，不属 change↔代码收支矛盾，记入验证报告「实施发现 + 去向」，不重复计入本报告。
