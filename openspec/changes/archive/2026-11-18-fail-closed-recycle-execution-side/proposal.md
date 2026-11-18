# Proposal

## Why

入口 `recycle` 的 ns 判据在无 kubectl 上下文侧（本机 Windows / 集群不可达）fail-open：`deploy/deploy.sh:1685-1695` 对 `kubectl get ns` 的失败不作分类，一律落入「幂等重入命中」记 `absent`、rc=0——实测本机执行记 `absent=1`，目标机同一命令 `reclaimed=1`，ns 实际存活 48 分钟（问题台账 F-82，P1·67）。回收终态与报告结论不可复核，直接违反 `norms/AGENTS-deploy.md` §3.2「结论必须出自事后可观测的事实」与段一「目标事实不可得 → rc=2 全停」的既有立法。

## What Changes

- `verb_recycle` 增执行侧判据探针与 ns 三态分类（present / absent / unreachable）：kubectl 二进制缺失或集群不可达 → `retained|ns <ns>|判据不可得（执行侧无 kubectl / 集群不可达）` + rc=2 全停——零删除、不清一次性域、[禁止] 记 absent；
- 三处裸 `kubectl get ns` 触达点改走同一分类器：F-36 运行中 pod 防护（`deploy/deploy.sh:1567`，连接类失败不再被当作「无 Running」静默放行）、运行态目标读取（`:1579`）、ns 删除复核（`:1685`）；
- `deploy/README.md` recycle 动词契约句补「判据不可得 → retained + rc=2，不记 absent」语义。

不改 norms 正文：§3.2 段一已立法「读不到即全停（rc=2，零删除、ns 不删）」，本 change 是实现对齐，不是规范缺口。

## Capabilities

### New Capabilities

（无——本仓不承载 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 已置 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- `deploy/deploy.sh`：`verb_recycle`（`:1551-1733`）+ 新增 ns 状态分类底座函数；
- `deploy/tests/entry-contract.test.sh`：(5) recycle 场景矩阵新增 unreachable / ns-notfound 桩模式与用例；
- `deploy/README.md`：recycle 动词契约句补一句；
- 上游：`dev-notes/issues.md` F-82 行（状态推进「已派发」归 master 侧台账单写者，不在本 change 任务内）；
- 设计依据：本轮迭代探索（会话 / worktree / 101 ns 只读盘点，2026-11-18）确认 andops 侧 ns 已零残留、缺陷在判据侧别，与 F-82 证据链吻合。
