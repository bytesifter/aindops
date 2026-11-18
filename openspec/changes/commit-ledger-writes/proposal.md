# Proposal

## Why

台账写完不落库：`register` / `grade` / `close` 的义务止于「写台账 + 输出登记结果」，无 commit / push 动作，committer 无归属。连续两轮实证（F-76 复现，2026-11-18）：台账修订 6 行未提交，与上一轮 F-81..F-87 的未提交改动叠加驻留工作区，最后靠人工补提交（`497f250b「新增需求」`）。未提交行可被 `reset` / `checkout` 静默丢失，只能按报告重登记；单写者规则没有指定 committer；与 F-68 的并发写叠加时更难追。`base-definition.md` §二「产物必达：产物 [必须] 进入 git 并到达其归属主干」对台账类记录产物同样成立，但 skill 侧从未承接。

## What Changes

- **`and-workitem-ledger` 全部写 mode（`register` / `grade` / `close`）增提交义务**（`dispatch` 的提交标杆由 `add-workitem-dispatch` 先立，本 change 收拢其余三 mode）：
  - 写完 → `check_issue_ledger.py` / `check_demand_backlog.py`（红则回退本次改动，[禁止] 把红树提交入库）；
  - → `git add dev-notes/issues.md dev-notes/backlog.md`（[禁止] `-A`）；
  - → 独立提交 `docs(ledger): <mode> <编号…>`——[禁止] 并入任何收口提交（admit / tidy / discard 的收口提交只含各自产物）；
  - → 领先 `origin/master` 即 push（产物必达）；无差异不提交（幂等）。
- **committer = skill 本身**（D-12 方向裁决 2026-11-18）：调用方与人不承担提交记忆义务。
- **并发写判据**（F-68）：写前 `git pull --ff-only` 同步；提交前复核台账 mtime / 内容哈希；不一致即停交人，[禁止] 覆盖。
- **文档面同步**：`AGENTS-docs.md` 台账写者句补「并负责提交推送」；`ledger-contract.md` §四交接缝补落库义务指针。

## Capabilities

### New Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- `skills/and-workitem-ledger/SKILL.md`（义务段）、`references/ledger-standards.md`（提交义务正文）、`scripts/ledger.py`（提交前置校验辅助，可选）；
- `skills/_shared/references/ledger-contract.md`（§四交接缝）；
- `norms/AGENTS-docs.md`（写者句补提交推送）；
- `.dsh/skills/` 镜像（`local_copy_sync.py` 生成）；
- 上游台账行（D-12 / F-76 / F-68 状态推进）归 master 侧单写者，不在本 change 任务内；
- 前置：`add-workitem-dispatch`（提交序列先在该 change 落地，本 change 收拢）。
