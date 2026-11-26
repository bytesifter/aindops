# Tasks

## 1. 判据实现

- [x] 1.1 `deploy/deploy.sh` 的 F-36 守卫改读 `kubectl -n <ns> get pods -o json` + `get jobs -o json`，逐 pod 分类：`stale` 当且仅当「ownerReferences 指向 Job」且 `now > startTime + activeDeadlineSeconds + grace`；健康 Running 仍拒收（零删除）。验收：离线假 kubectl 实测 (21-a) 健康 Running → `不应删` rc=0。
- [x] 1.2 新增 `recycle --reclaim-stale`；不带开关时即使全 stale 仍拒收；带开关且全 stale 时放行并逐 pod 输出 `healthy|stale <name> <why|overdue>` 到 stderr（判据明细）。验收：(21-b) 健康 + 开关仍拒收；(21-c) 全 stale 无开关拒收（`flag-missing`）；(21-d) 全 stale + 开关输出 `stale 判定通过` 且明细含 `stale pod1 3548`。
- [x] 1.3 判据失败路径（读 pods/jobs 失败、JSON 不可解析、分类输出不可解析、python 缺失）一律 `判据不可得` → 零删除全停。验收：分类输出不可解析路径实测触发 hard_stop（修复前后对照见开发过程）；读失败分支沿用原 F-82 分类。

## 2. 取值面

- [x] 2.1 `norms/agents-defaults.yaml` 的 `deploy:` 段增 `reclaim_stale_grace_seconds: 300`（含消费面与语义指针注释）；入口 `def_deploy_reclaim_grace` 缺键兜底 300。验收：YAML 可解析；实测 grace=300 时 1 小时前启动、deadline 60s 的 pod 判为 stale（overdue≈3548s）。

## 3. 契约与测试

- [x] 3.1 `norms/flow/AGENTS-deploy.md` §3.2 增「运行态防护与 stale 越权」条（判据 + 显式开关 + 逐 pod 依据 + 禁止自动放行/`--force`）。验收：`check_norms.py` 0 error。
- [x] 3.2 `deploy/tests/entry-contract.test.sh` 增组 (21) 6 条（健康拒收 / 健康+开关拒收 / 全 stale 无开关拒收 / 全 stale+开关放行 / 无 Running 通过 / 文案断言）。验收：隔离 harness 实跑 (19)+(20)+(21) 共 **29 条全绿**；`bash -n` 通过。
- [x] 3.3 `deploy/README.md` 的 `recycle` 行补「运行态防护 + `--reclaim-stale`」说明。验收：grep 命中 `--reclaim-stale`。

## 4. 真机验收（101）

- [ ] 4.1（**未执行：目标机不可按需构造**）构造卡死样本：提交 `activeDeadlineSeconds` 极小的 sleep Job，等其超 deadline 仍 Running。验收：`kubectl get pods -o json` 显示 Running 且 `startTime + deadline + grace < now`。
- [ ] 4.2（**部分完成**：不带开关拒收已在真机验（见 4.3 同形）；带开关回收未执行）不带开关跑 `recycle` → 仍拒收（回归）；带 `--reclaim-stale` → ns 回收，镜像 tag 按四态输出。验收：两条输出与判据一致，回收后 ns 不存在。
- [ ] 4.3 同时提交一个未超 deadline 的健康 Job，确认带开关仍拒收。验收：拒收且明细含该 pod 的 `within-deadline`。

## 5. 集成

- [ ] 5.1（未执行）用回收后的域跑一次正常 `test --layer`，确认域重建与回收通道兼容。验收：测试通过、证据落点正确。

## Workflow follow-up

- 4.1 / 4.2（带开关回收）/ 5.1 未执行的原因：ctiveDeadlineSeconds 到期后 kubelet 会终止容器，无法在目标机按需造出「超 deadline 仍 Running」的样本；该分支已由离线假 kubectl 用例 (21-d) 与 stub 覆写覆盖。若未来出现真实卡死实例，按本 change 的判据处置并补真机证据。

- 4.1–4.3 / 5.1 属**目标机不可逆删除**，须机主确认后执行；未执行前保持未勾选，准出时按 `not_executed` 记并单列（[禁止] 以离线假 kubectl 用例冒充真机验收）。
- 真机执行前把「逐 pod 依据 + 预计删除对象（ns / 镜像 tag）」贴给机主确认。
