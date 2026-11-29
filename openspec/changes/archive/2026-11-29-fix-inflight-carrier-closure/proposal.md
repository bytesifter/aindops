# Proposal

## Why

派发取数的「在途」判定只看台账状态、不看承接载体是否还在，导致**死链永久占住取数名额**：

- 在途派生拿到 `承接:` 三段后只做 `is_dir()` 探测，不在即记 anomaly，**状态与候选口径都不受影响**：`skills/_shared/scripts/ledger/ledger.py:405-408`（事件源入口）/ `:333-336`（md 兜底入口）；`plan_dispatch` 仍按 `已派发` / `已立项` 把该行排除出候选（`:437-438`，理由「在途（已被迭代承接，台账待更新）」）。
- 关闭通道只由 `and-feature-admit` 在归档承载迭代时按承接反查触发；载体已被回收、change 从未归档时**没有任何动作会触发关闭**，且这类行也没有 `暂缓` 的复议触发点。
- 2026-11-29 实测 `dispatch-plan`：`in_flight` 11 条中 7 条无载体——F-95 63 / D-19 60 / F-151 58 / F-45 40 / F-06 28（承接树与分支均不在，对应 change 未在 `openspec/changes/archive/`）；F-08 / F-09 为 `承接: 历史…` legacy 豁免，**连 anomaly 都不报**（`:289-291`）。三条 P1（F-95 / D-19 / F-151）因此进不了候选、也等不到关闭。
- 连带效应：`parallel_snapshot` 跳过「树不存在」与 legacy 批次（`:550-556`）→ 在途侧路径集为空 → 该批判 `undeclared`，冲突提示失去机械依据。

**Why now**：本批（`2026.11.29-inflight-ledger-closeout`）就是清算入口；再不动，每批派发都带 7 条死占用、并行提示持续失真。

## What Changes

- **承接载体四分态**：`live`（树在）/ `dangling`（树不在但分支在）/ `stale`（树与分支均不在）/ `legacy`（`承接: 历史…`）。收敛为单一实现 `_classify_carrier`，两个在途派生入口共用，避免同一判据两处各写一遍。
- **候选口径改写**：候选 = 可派发状态（`待修` / `待立项`）∪ `stale` 在途行；`stale` 行带 `carrier_state: stale` 与理由「承接失效（载体已回收）→ 可重派」，不再被永久排除；`dangling` 仍计在途（工作未丢，[禁止] 双派）并记 anomaly。
- **出口分流（人在门）**：`stale` 行按证据分两支——承接 change 已归档 → **关闭**（依据 = 归档 + merge）；未归档 → **重派**（`dispatch` 事件本身覆盖状态与去向，不引入中间「重置」态）。引擎只出 `recommendation`，[禁止] 自动改台账（单写者 + 人门）。
- **legacy 一次性收尾**：[禁止] 新增 legacy 承接（写入口拒收 `承接: 历史…`）；存量 legacy 行走 `dispatch-plan` 的 `legacy_in_flight` 清单一次性处置（原去向点名的 change 已归档 → 关闭）。
- **parallel 在途侧口径**：活批次只由 `live` / `dangling` 构成；`stale` / `legacy` 不计入 `in_flight`；`dangling` 批次带 `tree_missing` 标记，`source` 可解释。
- **标准面同步**：`ledger-standards.md` §八（取数判据）与 §十（写入口闭集）承载新口径；`and-workitem-dispatch` SKILL.md 取数义务补「先看 `carrier_state` 再挑」。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——本 change 改的是台账引擎取数口径与操作标准，本仓无 spec 级行为声明可改）

## Impact

- `skills/_shared/scripts/ledger/ledger.py`（`parse_carrier` / `derive_in_flight` / `derive_in_flight_from_events` / `plan_dispatch` / `parallel_snapshot` / `validate_event`）
- `skills/and-workitem-register/references/ledger-standards.md`（§八 取数 / §十 写入口）
- `skills/and-workitem-dispatch/SKILL.md`（取数义务与候选呈现）
- 台账承接：F-184（本 change）
- 存量处置（master 侧治理写动作，不在本 change 内自动执行）：5 条 `stale` 回池重派 + 2 条 `legacy` 关闭（F-08 / F-09 原去向点名的 `closeout-chain-gaps` 已于 `openspec/changes/archive/2026-11-13-closeout-chain-gaps` 归档）

## 上游引用

- 取数排序 / 弃选理由 / 在途派生：`./skills/and-workitem-register/references/ledger-standards.md` §八.1（引用基准 = 仓库根，下列同）
- 承接三段格式与命名确定性：同文件 §八.3
- 事件面 type / stage / payload 闭集：同文件 §十
- 排序与分带数值：`./norms/flow/AGENTS-priority.md` §五-§六；数值取 `./norms/agents-defaults.yaml` `priority` 段
- 单写者与台账落点：`./skills/_shared/references/safety-redlines.md` §一 / §五
- 先例：change `ledger-query-dispatch`（事件源在途派生）、`add-dispatch-parallel-criteria`（`parallel` 段与触碰路径集）

## 触碰路径

```text
skills/_shared/scripts/ledger/ledger.py
skills/and-workitem-register/references/ledger-standards.md
skills/and-workitem-dispatch/SKILL.md
```
