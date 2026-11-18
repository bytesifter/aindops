# Design

## Context

同步测试形态的对象生命周期现状：

- `job_run`（`deploy/deploy.sh:836-861`）= 同名 delete 防御（`:842`）→ `job_submit` → 轮询至终态 → 返回，**不含终态后删除**；
- 同步 unit / systest 段（`:1258-1276`）与 static 段（`:1374-1384`）收证（`evidence_emit` / `evidence_emit_check`）后仅 `rm -rf "${JOB_OUT}"` 清一次性域；
- 「收证即清对象」（`kubectl delete job --ignore-not-found`，失败 log 记账、TTL 兜底）目前只存在于异步 collect 路径（`:1177-1183`）；
- Job 模板自带 `ttlSecondsAfterFinished: ${JOB_TTL}`（`:753`，默认 7200s）作兜底——但兜底窗口内 Complete Job / pod 常驻 ns（F-83 实测残留 `andops-static-shell-syntax-<epoch>`）。

两处同步路径的 Job 名均为内联拼接（`:1259`、`:1375`），删除需要跨段引用，须提升为局部变量。

## Goals / Non-Goals

**Goals:**

- 同步 shared-runner 路径在收证后与 collect 同款删除 Job（连带 pod），Complete 对象不再常驻至 TTL；
- 失败路径（`job_run` rc=1，Failed / 超时）同样删除——collect 对 Failed 也收证也删（`:1128`），语义对齐；
- 删除失败只记账，不影响动词退出码与证据判定。

**Non-Goals:**

- 不改 norms 正文（`AGENTS-test.md` §3.2 已声明 TTL 收管机制 + collect「收证即清对象」语义，本 change 为实现对齐）；
- 不改 TTL 取值与 `job_submit` / `job_run` / collect 既有行为；
- 不加 `_sweep_jobs_account` 对账面（collect 专属记账，同步路径最小改动）；
- 不处理 F-82（recycle 侧别判据，独立 change `fail-closed-recycle-execution-side`）。

## Decisions

**D1 删除点 = 收证之后、清域同位段。**
`evidence_emit` / `evidence_emit_check` 成功路径之后补 `kubectl delete job "${job}" -n "${ns}" --ignore-not-found`，与 collect（`:1179-1183`）同款：失败仅 log 记账（`Job 清理：<job> 删除请求失败（记账；TTL=${JOB_TTL}s 兜底）`），不改动词 rc。
备选否决：只靠 TTL（即 F-83 现状）；提前到收证前删（收证还要读域内文件，顺序无收益且破坏「证据先于销毁」）。

**D2 Job 名提升局部变量。**
`:1259` 与 `:1375` 的内联名提为 `sync_job` 变量，`job_run` 与收证后删除引用同一值（submit 与 delete 必须同名，否则删不到）；时间戳形态 `$(date +%s)` 不变。

**D3 仅 shared-runner 路径删除。**
local 载体不产生集群对象；以 `sync_job_submitted` 标志（shared-runner 分支置位）控制删除调用，local 分支不产生多余 kubectl 调用面。

**D4 ns 来源 = `ns_derive "${BRANCH}"`。**
与 `job_run` 内部派生同源；`BRANCH` 为动词级常量，不存在轮内漂移。

**D5 测试策略（桩面断言，离线确定性）：**
- (7) 组同步 unit 链：断言 kubectl 调用留痕（`RC_KUB_LOG`）含 `delete job andops-unit-cli-`（F-83 回归锁：同步收证即删）；
- static 同步场景：同款断言含 `delete job andops-static-`；
- 删除失败记账：桩增 delete-fail 模式，断言动词 rc 不变（证据判定不受删除失败影响）且 log 含「记账」；
- collect 既有行为回归：既有 (11) 组断言不动（collect 删除语义已在测）。

## Risks / Trade-offs

- [delete 与 TTL 双通道并发] → `--ignore-not-found` 幂等，先到先删，无竞态危害。
- [job 名变量提升触碰行内拼接] → 纯局部重构，(7) 组既有全链断言兜底行为等价。
- [删除失败静默化（只记账）] → 与 collect 同口径（`:1182` 先例）；TTL 兜底仍在，对账面（`_sweep_jobs_account`）在 collect 侧保留。

## Migration Plan

无迁移；升级部署后新入口对新轮次生效，存量 Complete 残留随各自 TTL（≤7200s）或 ns 回收自然消失（无派生规则变更，不触发 `AGENTS-deploy.md` §四 存量迁移条款）；回滚 = revert 单提交。

## Open Questions

（无。）
