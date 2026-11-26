# Proposal

## Why

回收守卫只按 phase 判「有无 Running」：`deploy/deploy.sh:1825` 对 `kubectl get pods --no-headers` 做 `grep -q " Running"`，命中即拒收整个 ns。卡死的 Job pod **也是 Running**，于是回收在任何「有卡死实例」的域上完全不可用，只能等 `activeDeadlineSeconds`（3600s）自清；期间 ns、镜像 tag 与域 GC 都做不了。

这道守卫不是保守：F-36 实测过——删 ns 时若跳过守卫，候选镜像的引用快照会排除目标 ns 自撑，**只被该 ns 的 Job 模板引用的共享 runner 镜像**会被判「无引用」而误删。所以本 change 的实质是**换判据**（Running → 健康 Running），不是放宽或跳过。

## What Changes

- `deploy/deploy.sh` 守卫改读取 `kubectl get pods -o json` 并做**分类**：一个 Running pod 算 `stale` 当且仅当 ① 它属于 Job（`ownerReferences` 指向 Job），且 ② `startTime + activeDeadlineSeconds + grace < now`（grace 取声明值）；全部 Running pod 均为 `stale` 时判「可放行」，任一个不满足即按今天的语义拒收（零删除）。
- 放行**必须显式指认**：新增 `recycle --reclaim-stale`，不带该开关时即便全 stale 仍拒收。带开关时逐 pod 输出依据（name / phase / startTime / deadline / 超时秒数），并落回收输出供报告引用。
- `norms/flow/AGENTS-deploy.md` §3.2 增 stale 判据与授权形态（显式开关 + 逐 pod 依据），可删性判据仍指向 `norms/core/reclaim-contract.md`。
- `norms/agents-defaults.yaml` `deploy:` 段增 `reclaim_stale_grace_seconds`（缺键入口内置兜底）。
- `deploy/tests/entry-contract.test.sh` 增两例：「健康 Running 仍拒收」与「全部 stale 且带开关才放行」。
- machines/active 声明的目标机真机验证：构造超 deadline 的卡死 Job，`--reclaim-stale` 放行、不超 deadline 的 Job 仍拒收。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 改入口回收判据、授权形态与契约测试，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 入口：`deploy/deploy.sh`（守卫分类 + `--reclaim-stale`）。
- 规范：`norms/flow/AGENTS-deploy.md` §3.2（判据与授权形态）。
- 默认值：`norms/agents-defaults.yaml`（`deploy.reclaim_stale_grace_seconds`）。
- 测试：`deploy/tests/entry-contract.test.sh`（两例）。
- 目标机：`101`（真机构造卡死样本）。
- 风险面：删除路径被扩展，故授权必须显式 + 依据逐条落盘；不带开关的现有行为不变。

## 触碰路径

```text
deploy/deploy.sh
norms/flow/AGENTS-deploy.md
norms/agents-defaults.yaml
deploy/tests/entry-contract.test.sh
```
