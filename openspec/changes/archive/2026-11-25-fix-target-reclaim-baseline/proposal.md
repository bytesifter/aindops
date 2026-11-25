# Proposal

## Why

目标机 bare 仓的 `refs/heads/master` 长期停在合并前尖端（2026-11-21 实测 `39ca3af5`、2026-11-22 实测 `8bd1d6f1`，均落后本地与 `origin/master`），而回收链乙档判据依赖目标机侧 `git -C ~/.andops/repos/<project>.git branch -d`——该命令的「已完全合并」检查以 bare 仓 HEAD 为基准，基线陈旧即把**本已并入本地 master** 的孤儿 ref 判成 `not fully merged` 拒绝。后果：乙档「批量清单 + 一次授权」形态在目标机面失效，每轮退化为逐对象人工授权后走 `-D` / `update-ref -d` 旁路（F-141 证据：`dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/drill-reclaim.md:58`、治理报告 `20261122-091905/report.md:25`、`20261123-111740/report.md:44`），把关网被常态化绕过。

本 change 只裁决「判据基准与基线状态」这一主题：把根因修掉（回收前对齐基线），并把「假拒」与「真未合并」分成两种结论，使 `-d` 的把关价值回来。ref 与工作树回收的**授权批次**（同批授权）不在本 change，归 `close-residue-ref-loop`。

判据出处不在安全地板：`skills/_shared/references/reclaim-contract.md` §二 已把分支可删性定义为「`merge-base --is-ancestor <尖端> master` 成立」（**对本地 master**）；`skills/_shared/references/safety-redlines.md` §三 管的是「内容可由 git 还原」，不适用于 ref 合并判定——本 change 只做「让执行面回到既有判据」，不新立判据。

## What Changes

- **主线裁决 = 基线对齐前置**：回收序列在目标机侧动作前插入「基线对齐」步骤——只快进、不改写提交，把 bare `master` 与部署基准工作树 `~/.andops/worktrees/andops/master` 对齐到 `origin/master`；对齐失败（ff 不可达 / 分支被 checkout 拒绝）记因并降级，不阻断其他对象的处置。
- **假拒归因**：目标机 `branch -d` 报 `not fully merged` 时，[必须] 先判「基线落后」还是「真未合并」——判据 = 本地对象库 `merge-base --is-ancestor <tip> origin/master`。前者记 `baseline-stale`、按基线对齐步骤处置后重试；后者维持「保留 + 记因」，[禁止] 就地升级 `-D`。
- **去误因先例的推广，而非新增通道**：`skills/_shared/references/safety-redlines.md` §三 已为「已合并本地分支被 upstream 误拒」定下处置——先摘过期上游（**去误因**）、再由 `branch -d` 把关，且该序列「[禁止] 视为绕过 git 拒绝」。目标机基线陈旧致 `not fully merged` 是同一物种，故处置同为「去误因（基线对齐）→ `-d` 仍把关」。
- **`update-ref -d` 只作去误因失败后的既有 `authorized` 通道复用**：基线确实无法对齐（例如 bare `master` 被基准工作树 checkout 且无快进通道）时，以「本地 ancestor 复核通过 + 尖端 SHA 留痕 + 逐对象授权」为前置执行，报告记 `path=authorized`（既有 `path` 闭集取值，不新增）；[禁止] 把该路径当默认路径、[禁止] 无授权使用。
- 落点：`skills/and-feature-admit/references/integration-standards.md` §四（回收序列）、`skills/and-feature-discard/references/discard-standards.md` §五 / §八（乙档判据与通道表）。
- 不改 `deploy/deploy.sh` 的 `recycle`（ns / 镜像面），不改 `safety-redlines.md` 正文强度（红线不变，只在消费侧细分判据）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/and-feature-admit/references/integration-standards.md` §四（目标机回收序列增基线对齐前置 + 假拒归因）
- `skills/and-feature-discard/references/discard-standards.md` §五 / §八（乙档判据基准、去误因前置与 `authorized` 通道前置证据）
- 台账承接：F-141（判据与基线口径）
- 关联：`close-residue-ref-loop`（同批授权与 ref 更新通道；两 change 同批裁决、判据单一权威在本 change）
- 验证面：目标机 101 实跑一轮基线对齐 + 已合并孤儿 `branch -d` 复核

## 上游引用

- 愿景 / 立项：`docs/charter.md` §七（环境环）
- 架构：`docs/architecture/lines/environment.md`（环境环线与回收语义）、`docs/architecture/system-model.md`
- 契约投影：`docs/reference/contracts/reclaim.md`（回收通道 1 / 2 / 3）
- 规范：`norms/AGENTS-deploy.md`（目标机写操作与入口边界）、根 `AGENTS.md` §六.7（主题单一权威）
