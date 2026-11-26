# Tasks

## 1. 判据实现

- [ ] 1.1 `deploy/deploy.sh` 的 F-36 守卫改读 `kubectl -n <ns> get pods -o json`，逐 pod 分类：`stale` 当且仅当「ownerReferences 指向 Job」且 `now > startTime + activeDeadlineSeconds + grace`。验收：假 kubectl 桩下，健康 Running 仍拒收（零删除）。
- [ ] 1.2 新增 `recycle --reclaim-stale` 开关；不带开关时即使全 stale 仍拒收（现有行为不变）；带开关且全 stale 时放行，逐 pod 输出 `name / phase / startTime / deadline / overdue-seconds`。验收：桩下两分支输出与判据一致。
- [ ] 1.3 判据失败路径（读 pods 失败、JSON 不可解析）按 `判据不可得` 处理：零删除全停，不静默放行。验收：桩注入连接类失败，入口 hard_stop 且不删任何对象。

## 2. 取值面

- [ ] 2.1 `norms/agents-defaults.yaml` 的 `deploy:` 段增 `reclaim_stale_grace_seconds`（注释写明用途）。验收：YAML 可解析；入口缺键时走内置兜底。

## 3. 契约与测试

- [ ] 3.1 `norms/flow/AGENTS-deploy.md` §3.2 增 stale 判据与授权形态（显式开关 + 逐 pod 依据），判据正文仍在 `norms/core/reclaim-contract.md`。验收：`check_norms.py` 0 error。
- [ ] 3.2 `deploy/tests/entry-contract.test.sh` 增两例：「健康 Running 拒收」「全 stale 且带开关放行（逐 pod 依据出现）」。验收：契约测试全绿。

## 4. 真机验收（101）

- [ ] 4.1 在 101 构造卡死样本：提交一个 `activeDeadlineSeconds` 极小的 sleep Job，等其超 deadline 仍 Running。验收：`kubectl get pods -o json` 显示 Running 且 `startTime + deadline < now`。
- [ ] 4.2 不带开关跑 `recycle` → 仍拒收（回归）；带 `--reclaim-stale` 跑 → ns 回收，镜像 tag 按四态输出。验收：两条命令输出与判据一致，回收后 ns 不存在。
- [ ] 4.3 同时提交一个未超 deadline 的健康 Job，确认带开关仍拒收（判据不被滥用）。验收：拒收且输出该 pod 的 `deadline / 剩余秒数`。

## 5. 集成

- [ ] 5.1 用回收后的域跑一次正常 `test --layer`，确认域重建与回收通道兼容。验收：测试通过、证据落点正确。

## Workflow follow-up

- 真机删除属不可逆动作：4.2 前需把「stale 判定依据」贴给机主确认（逐 pod 依据 + 预期删除对象）。
