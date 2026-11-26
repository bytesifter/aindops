# Proposal

## Why

2026-11-18 的治理报告（`dev-notes/governance/20261118-093255/report.md`）把部署基准 `/root/.andops/worktrees/andops/master` 列入「已合并载体残留（无主）」，而 `discard-standards.md` §五 明确禁碰部署基准 `master`。候选清单里出现不可删对象，人与 skill 每轮都要二次纠正；误删即破坏部署基准（目标机所有环境都从该工作树部署）。

引擎侧已有判据：`norms/core/classify-contract.md` 判定顺序第 1 条「执行入口（is_master）→ keep」；但**报告侧的择取规则没有写排除**，所以清单仍可能把 master 送进候选。缺的是报告小节的一句判据，不是新机制。

## What Changes

- `norms/flow/governance-standards.md` 的「审计（只读）」条增一句：`is_master=true` 的执行入口对象**不参与任何候选小节**（不是「保留并标注」，而是根本不成行）。
- `skills/_shared/templates/governance-report.md` 的残区表增加一行脚注：「执行入口（部署基准 master）不在本表」——把排除写在读者看得到的地方，避免下一轮又被「清理习惯」带回来。
- 报告产出时若盘点给出 `disposal=keep` 且 `is_master=true`，只在「总览」行或「图例」记名，不进交接面的契约小节。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 只改报告候选取舍与模板脚注，属规范 + 报告结构面，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 规范：`norms/flow/governance-standards.md`（唯一一句判据）。
- 模板：`skills/_shared/templates/governance-report.md`（残区表脚注）。
- 行为：下一轮 `and-env-tidy` 产出的报告不再把 master 工作树列入候选；`and-feature-discard` 的候选来源不受影响。
- 不涉及入口、脚本、集群对象；无数据迁移。

## 触碰路径

```text
norms/flow/governance-standards.md
skills/_shared/templates/governance-report.md
```
