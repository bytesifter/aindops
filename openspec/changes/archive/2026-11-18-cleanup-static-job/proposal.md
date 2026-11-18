# Proposal

## Why

同步测试形态收证后只清一次性域、不删 Job / pod：`test --layer unit|systest`（`deploy/deploy.sh:1276`）与 `test --layer static`（`:1384`）的同步路径在 `evidence_emit` / `evidence_emit_check` 之后只有 `rm -rf "${JOB_OUT}"`，没有删 Job——`job_run`（`:836-861`）等完终态即返回、不含删除段，「收证即清对象」目前只存在于异步 collect 路径（`:1177-1183`）。实测 `andops-master` ns 残留 `andops-static-shell-syntax-<epoch>`（Complete 1/1）常驻至 TTL（7200s）或 ns 回收；101 目标机 2026-11-18 实测另一项目侧同型 Complete Job 常驻 4h+（问题台账 F-83，P1·66）。每轮 T2 多一个常驻对象，零工作负载轮次易被误判「已收敛」。

## What Changes

- 同步路径共享载体（shared-runner）收证后与 collect 同款删除 Job：`kubectl delete job <job> -n <ns> --ignore-not-found`，删除请求失败只记账（log），不改动词退出码；TTL 兜底不变；
- 同步 unit / systest（`deploy/deploy.sh:1259`）与 static（`:1375`）两处的内联 Job 名提升为变量，供收证后删除引用；
- local 载体路径不涉及（无集群对象，跳过删除）；
- `deploy/README.md` `test` 动词契约句补「同步形态收证后即删 Job（TTL 兜底）」持有期说明。

不改 norms：`norms/AGENTS-test.md` §3.2 已声明测试 Job 由 `ttlSecondsAfterFinished` 既有机制收管、collect 路径已有「收证即清对象（§八 集群一次性负载）」语义；本 change 是同步路径对齐既有实现，不是规范缺口。

## Capabilities

### New Capabilities

（无——本仓不承载 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 已置 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- `deploy/deploy.sh`：`verb_test` 同步 unit / systest 段（`:1240-1281`）与 static 段（`:1356-1386`）；
- `deploy/tests/entry-contract.test.sh`：(7) job_run 链与 static 同步场景新增「delete job 调用留痕」断言 + 删除失败记账场景；
- `deploy/README.md`：`test` 动词契约句补一句；
- 上游：`dev-notes/issues.md` F-83 行（状态推进「已派发」归 master 侧台账单写者，不在本 change 任务内）；
- 设计依据：本轮迭代探索（2026-11-18）101 只读实测——myagent 侧 Complete Job（mem0-seed）常驻 4h+，与 F-83 机制同型，佐证修复普适性。
