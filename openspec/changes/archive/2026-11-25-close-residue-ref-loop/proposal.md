# Proposal

## Why

回收链的对象边界与授权边界不一致：`~/.andops/worktrees/<project>/<branch>` 被回收（`git worktree remove`）后，其 checkout 的分支 ref 立即变成**无承载孤儿**，但该 ref 不在当轮候选清单里（候选按「工作树」立目），于是每轮都要在**下一轮**追加一次授权再删——F-87 实测：19 棵树删除后 bare 仓仍余 20 条分支，追加授权后才删至 1。同一现象在本地侧同样成立（分支只在工作树移除后才可删）。授权被拆成两次、候选面与实际对象集不闭合，是「回收之后必有残留」的结构性成因。

本 change 只裁决「授权单元与候选面」这一主题；目标机基线落后导致的 `-d` 假拒归 `fix-target-reclaim-baseline`（判据单一权威在彼处），本 change 只引用、不复述。

## What Changes

- **授权单元**（authorization unit）定义：一个回收对象 = 「工作树（如有）+ 其 checkout 的分支 ref（本地 / 目标机 bare 侧）」；同批一次授权覆盖两者，ref [禁止] 另起一轮授权。
- **候选面闭合**：治理报告候选节 [必须] 在同一对象下同时列出「将随工作树删除而失去承载的 ref」（本地与目标机 bare 侧），使「删完树 → 下轮才发现 ref」的缺口在候选阶段就闭合。
- **协作范围**：bare `master` 的 ref 更新 / 基线对齐不在本 change（归 `fix-target-reclaim-baseline`）；本 change 只保证「树 + 其 ref」同批授权与同批执行、失败时各自记四态。
- 落点：`skills/and-feature-discard/references/discard-standards.md` §五（乙档对象与授权单元）、`skills/and-feature-admit/references/integration-standards.md` §四（生命终点回收对象集）、`skills/_shared/templates/governance-report.md`（候选节与 C 表投影）。
- 不动安全地板正文：已合并对象仍 [禁止] `-D` / `--force`，未合并对象仍走甲档逐对象授权。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/and-feature-discard/references/discard-standards.md` §五 / §八（对象与授权单元、执行顺序）
- `skills/and-feature-admit/references/integration-standards.md` §四（回收对象集：树 + 其 ref 同批）
- `skills/_shared/templates/governance-report.md`（候选节与 C 表：ref 作为同对象派生行）
- 台账承接：F-87
- 关联：`fix-target-reclaim-baseline`（基线 / 假拒判据，同批裁决）；`enumerate-target-detached-worktrees`（候选面枚举覆盖面）

## 上游引用

- 愿景：`docs/charter.md` §七（环境环）
- 架构：`docs/architecture/lines/environment.md`
- 契约：`docs/reference/contracts/reclaim.md`（回收通道划分）
- 对象模型：`skills/_shared/references/lifecycle-object-contract.md`（A 表 `target-worktree` / `feature-branch` / `remote-ref`）
- 红线：`skills/_shared/references/safety-redlines.md` §三 / §四
