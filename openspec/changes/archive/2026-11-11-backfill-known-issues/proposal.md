# Proposal：backfill-known-issues

## Why

新规则「发现即登记」（`docs/roadmap.md` §7.1 + 两个收口 skill 标准）刚落地，第一次应用就漏了历史账：前天（2026-11-10）列出的 7 条问题全部记在 `closeout-chain-gaps` 里，但回填进问题表的只有 3 个残项（`F-01` 异步收证、`F-07` 模板缺节、`F-08` 5.2 未闭环）。核对后有三条**实际存在但表中无行**：

1. **「不够智能」只交付一半**：内容面路由只接入了 `article` / `norm` / `design` 三个审计（两处 [SKILL.md:61](<skills/and-feature-qualify/SKILL.md#L61>) / [:56](<skills/and-feature-admit/SKILL.md#L56>)），`and-implementation-audit` 与 `and-upstream-audit` 未接入，且没有任何记录说明是「有意排除」还是「漏接」；`**内容面**` 取值闭集（`code|article|norm|design|mixed`）里也没有对应的面。
2. **分支膨胀只建了能力、没人回收存量**：远端 `feature/*` 已 **115 条**（比前天又 +2）；`and-feature-admit` 只删「本次合并」的远端分支、`and-feature-discard` 只管未合并的 C 类、`and-env-tidy` 管本地分支与目标机残留 —— 已合并的存量远端分支没有任何 owner，且无任务、无表行。
3. **「本地跑测试是否合规」的论证没留痕**：前天第 4 条质疑「本地只有 agent 运行时」这一论据，处置是给 `carrier` 增加 `local` 合法取值（结论 = 本地可跑但须声明载体），但原论据已从 `norms/` 消失、替代论证没有留下任何一段。

本 change 只做**记录回填**：把这三条登进问题表，让「表 = 问题全集」这层成立。三条各自的修复仍归各自的去向 change（表内已给去向），不在本 change 范围内。

## What Changes

- **`docs/roadmap.md` §7.1 增三行**：`F-14`（内容面路由缺 impl/upstream 审计，状态 `待修`，去向 `complete-content-face-routing`）、`F-15`（已合并存量远端分支无承接，状态 `待修`，去向 `reclaim-merged-branches`）、`F-16`（本地测试论证未留痕，状态 `暂缓`，复议触发点 = 下次改动 `carrier` 语义时）；表 13 → **16 行**。
- **表头快照日期刷新**，并在表前声明中明确「本表覆盖『发现即登记』落地之前的存量回填，编号连续不复用」。
- **同步设计记录**：`openspec/changes/record-known-issues/design.md` 的 D2 表同步至 16 行（该处是问题表首版设计记录，与 `docs/roadmap.md` 逐行一致才不至于漂移）。
- **版本**：`docs/roadmap.md` 1.1 → 1.2、`最后更新` 刷新。
- **非目标**：不修 `F-14` / `F-15` / `F-16` 任何一条；不改 `norms/` 与 skill 标准正文；不新增记录目录或账本。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`——只回填文档记录，无 spec 级行为变化。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 规划文档 | `docs/roadmap.md`（§7.1 增 3 行 + 表头日期 + 版本 1.2） | 1 文件 |
| 变更工件 | `openspec/changes/record-known-issues/design.md`（D2 13 → 16 行） | 1 文件 |
| 迭代 | `dev-notes/feature/2026.11.11-record-known-issues/README.md` 的 `change 清单` 追加本 change | 1 行 |

无代码、无部署、无 schema 变化；对下游无 BREAKING。

**风险**：改动另一 change 的 `design.md`（`record-known-issues`）会使其工件内容在 apply 后被修改 —— 该 change 尚未归档，属正常 amend；若其先行归档，则本 change 的 D2 同步须改为「只更新 `docs/roadmap.md` 并在表内注记历史设计记录已冻结」（tasks 2.1 含该分支判断）。

**上游确认**：记录落点与判据由 `record-known-issues`（已实现、未归档）确立；本 change 是它的**第一次回填应用**，不新立机制。
