# Proposal

## Why

两个 feature 分支已完成开发并通过 qualify 实跑验证，却被 admit G3 门禁（计划读面）拦下，无法进入准入收口：

- `feature/wire-test-plan-gate`：缺测试计划。其四份证据（指纹 `16e4d30`，新算法）有效，补写计划即可过闸，零重跑。
- `feature/add-host-liveness-probe`：缺测试计划，且其四份证据（指纹 `4cfdc8e`）产出早于指纹算法迁移（wire-test-plan-gate design 决策 5），在新算法下对账必 stale——补计划与重取证缺一不可。

这正是 wire-test-plan-gate 预告的一次性迁移成本的兑现：只有这一个分支需要重取证。同时 `add-host-liveness-probe` 分支基在旧 master，需顺带 merge master 解一次已知机械冲突（测试清单 docstring，两侧条目并存），使分支回到健康态。

## What Changes

- 新增 `dev-notes/test-plans/wire-test-plan-gate/README.md`：五段结构（元信息头 / 决策摘要 / `test-stances` 表态段 / 分层映射与通过标准 / 覆盖取舍），通过标准从已产证据（`dev-notes/test-reports/wire-test-plan-gate/latest/`）反推；commit + push 后指纹不变、证据不动。
- 在目标机 worktree（`~/.andops/worktrees/andops/feature/add-host-liveness-probe`）：merge `feature/wire-test-plan-gate`（祖先链 fast-forward，获得指纹修复管道）→ 新增同构测试计划 → 经入口重跑四层取证 → commit + push（docs + 证据）。
- **指纹口径分裂修复（wire-test-plan-gate change 实现补漏，执行期实证发现）**：`deploy/deploy.sh` 的 `fingerprint()` 收集方管道仍为单剔除，与门禁 `code_fingerprint`（三剔除）口径分裂——既有证据 `16e4d30` 与 G3 判定值 `0f40e9e` 天生不等，补计划无法过闸。修复 = 管道同步三剔除 + `consistency-report.md` 勘误（「新算法于收集方生效」系误报）+ wire 分支重取证，使收集方与判定方同口径。
- 两分支测试计划表态均为三层 `needed`（unit / systest / e2e；static 归声明面 `static_checks`，不进表态段）——实跑什么表态什么，不写事后豁免。
- 后续 admit 一轮收两分支（各过 G3 → 合并 → 两 change 归档 → 一次 master 集成验证）——该收口动作不在本 change 跟踪范围，归 admit 流程。

范围说明：除 `deploy/deploy.sh` 指纹管道同步外，本 change 不改其他代码；该修复无 spec 级语义变化（指纹排除语义已由 wire-test-plan-gate change 的 spec delta 声明，本修复是其收集方落地），故维持 `skip_specs: true`。

## Capabilities

### New Capabilities

（无——本 change 为纯文档与证据产物，已声明 `skip_specs: true`，有归档先例。）

### Modified Capabilities

（无。）

## Impact

- `dev-notes/test-plans/wire-test-plan-gate/README.md`（已新增，`3c27330` 入库）
- `dev-notes/test-plans/add-host-liveness-probe/README.md`（新增，目标机 worktree commit）
- `deploy/deploy.sh`：`fingerprint()` 管道单剔除 → 三剔除（wire change 实现补漏，收集方与判定方口径对齐）
- `dev-notes/test-reports/wire-test-plan-gate/consistency-report.md`：追加勘误记账
- 目标机 `dev-notes/test-reports/`（两分支重取证产出，指纹为修复后口径、与门禁判定同源同值）
- 分支拓扑影响：两分支各多 commit（docs / docs+证据），add-host 分支 fast-forward 至 wire HEAD（含其全部内容）
- 不影响：API、依赖、规范文本、skill 行为、门禁判定语义
