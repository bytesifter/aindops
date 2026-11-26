# Design

## Context

- 守卫现状（`deploy/deploy.sh:1825`）：`kubectl -n <ns> get pods --no-headers` 后 `grep -q " Running"`，命中即拒收整个 ns（零删除）。
- F-36 实测理由（代码注释）：回收含 Running pod 的 ns 时，候选镜像的引用快照会排除目标 ns 自撑，使「仅被该 ns 的 Job 模板引用」的共享 runner 镜像被判无引用而删除——直接放宽守卫会误删共享镜像。
- 卡死 Job pod 仍是 `phase=Running`；`activeDeadlineSeconds`（3600s）到期后由 apiserver 自清，在此之前回收不可用。
- 目标机 `101` 可达（`machines/active=101`），可真机构造卡死样本。

## Goals / Non-Goals

**Goals:**

- 在「全部 Running pod 都是超 deadline 的 Job pod」时，经人显式指认可回收该 ns，且逐 pod 依据可复核。
- 其余情形（含任一健康 Running、无 deadline 的长期跑 pod）行为与今天**完全一致**。

**Non-Goals:**

- 不做自动健康判定（不自动放行、不自动诊断为 stale）。
- 不跳过引用快照与 digest 判据（守卫只决定「能不能开始回收」，不放宽后续判据）。
- 不引入 `--force`；越权形态是**显式开关 + 判据**，不是无判据强删。

## Decisions

### D1 判据用 Job `activeDeadlineSeconds`，不用 Ready 条件

deadline 是声明式事实：pod 属于 Job、`startTime + activeDeadlineSeconds` 已过、仍在 Running，就是「kubelet 没来得及执行 deadline 的卡死实例」。Ready 条件对一次性 Job 语义不稳（Job pod 常被设计为不 Ready 的批处理），重启次数只反映容器层、不反映 Job 层。

### D2 显式开关 `--reclaim-stale`，缺省行为不变

删除不可逆；越权必须由人指认。不带开关时即便全 stale 仍按今日语义拒收——保证既有调用方与脚本零回归。

### D3 grace 进取值面

`norms/agents-defaults.yaml` 的 `deploy:` 段增 `reclaim_stale_grace_seconds`（缺键入口兜底），容忍 kubelet / apiserver 的 deadline 执行延迟。判据 = `now > startTime + activeDeadlineSeconds + grace`。

### D4 依据逐条落输出

放行时输出每 pod 一行：`name / phase / startTime / deadline / overdue-seconds`，供回收输出与报告引用；「为什么可删」在证据里可复核，而不是只留一句「已放行」。

## Risks / Trade-offs

- [Risk] 有 Running pod 但无 `activeDeadlineSeconds`（长期跑服务）→ 不判 stale，仍拒收（保守，正确）。
- [Risk] pod 刚被 deadline 标记、kubelet 尚未终止 → grace 兜住；grace 内仍按拒收处理。
- [Risk] 真机验收需构造卡死 Job（可用 sleep + 极小 deadline 的 Job 复现）→ Mitigation：契约测试用假 kubectl 桩覆盖判定分支；101 上跑一次真样本作为 T2 证据。
- [Trade-off] 在 `deploy.sh` 内多一段 JSON 分类逻辑 → 用现成 `kubectl get pods -o json`（一次调用），不额外依赖 `jq`（入口既有 JSON 解析路径）。
