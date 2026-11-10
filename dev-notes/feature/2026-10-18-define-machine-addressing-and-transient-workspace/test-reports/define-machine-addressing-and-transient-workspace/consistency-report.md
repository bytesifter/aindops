# change↔代码一致性核对报告 define-machine-addressing-and-transient-workspace

- 时间：2026-10-18
- 应用：andops
- 分支：`feature/define-machine-addressing-and-transient-workspace`
- 档位（profile）：**delivery**
- 核对能力：openspec 自带 change 一致性核对（`openspec-verify-change`，只读）

## 结论

**可复核 CRITICAL 数：0**（无带 `<file>:<lines>` 证据的 CRITICAL → 不判目标塌，继续准出闭环）

| 维度 | 状态 |
|------|------|
| Completeness | 20/20 任务完成；1 条 ADDED 需求已实现 |
| Correctness | 1/1 需求映射到实现；4 个场景中 3 个有直接测试、1 个为结构性约束（见 SUGGESTION-1） |
| Coherence | 设计 D1–D8 一致；无偏离 |

## 核对入参（本步重取）

`worktree_branch_changes.py --dir .` → `complete`；change 列表 = `define-machine-addressing-and-transient-workspace`（20/20）。逐个喂入核对，未在核对内部交互式选择。

## CRITICAL

（无）

## WARNING

（无）

## SUGGESTION

### SUGGESTION-1：场景「供给只写机器域」无自动化断言

- **判定依据**（有位置证据）：写入面全部经落点常量收口——`skills/and-machine-manage/scripts/lib/addressing.lib.sh:13-16`（`ADDR_CONF_FILE` / `ADDR_DNSMASQ_CONF` / `ADDR_RESOLVED_FILE`），写入点 `skills/and-machine-manage/scripts/provision/configure-addressing.sh:30-56`；无任何写项目 `deploy/envs/` 的代码路径。当前只有人工核对，无断言“写入集合 = 上述三项”。
- **建议**：在 `tests/addressing.test.sh` 增一例，断言写入落点常量集合恰为三项且不含 `deploy/envs`（可用常量枚举断言，无需真机）。

### SUGGESTION-2：机器面键的登记方式待并入键表机制

- **判定依据**（有位置证据）：`BASE_DOMAIN` 由手工加入 `scripts/lib/common.sh:72,75` 与 `scripts/provision/provision.sh:104`；in-progress 的 `align-machine-domain-value-flow` 正把机器域键集收敛为单点键表（其 change 提案 A3「覆盖必达守卫」）。
- **建议**：待该 change 合并后，把 `BASE_DOMAIN` 改由其键表单点登记（避免两处清单并行维护），本 change 不改（避免与其并行改动打架）。

## 说明：REMOVED / RENAMED

本 change 的 delta 只含 `## ADDED Requirements` 1 条（`外部入口基域名的泛解析供给`），无 REMOVED / RENAMED，故相关核对不适用。

## 与门禁的关系

本报告**不作为** `and-feature-admit` 合并门禁（G3 测试完整性）的输入；G3 只消费 `unit-report.md` / `integration-report.md` / `e2e-report.md` 三份分层报告。
