# Proposal：fix-deploy-wait-predicate

## Why

销账一行已登记的 BREAKING 承接债。`add-deploy-wait-semantics` 立法（`norms/AGENTS-deploy.md` §3.3 等待语义早失败义务）生效即产生下游债务，其承接表（`dev-notes/requirements/add-deploy-wait-semantics/README.md` §三）row 1 登记了本仓欠条：`deploy/deploy.sh` 的 `job_run` 等待谓词在 §3.3 生效后成为**活违例**——现行实现只等 `complete` 条件（`kubectl wait --for=condition=complete --timeout=3600s`，deploy.sh:556），而测试 Job 配置为 `backoffLimit: 0`（失败立即成终态、数秒可判）：失败事实早已可判定，动词却以「烧满 3600s 超时」为唯一失败出口，正命中 §3.3 [禁止] 的形态。

代价是真实且持续的：每轮 qualify 只要有一个单元测试失败，最坏空等 2 小时墙钟才报错，验证管线直接受损。这是 2026-11-07 盲区盘点（A1 项）中唯一在产生实际代价的问题，故最先销账。

## What Changes

- `deploy/deploy.sh` `job_run` 等待谓词改为「任一终态即返回」：轮询被等 Job 的**真实终态条件**（判定权威见 §3.3——判定出自被等对象真实终态），`Complete` 与 `Failed` 任一出现即终止等待：成功返回 0；失败提前返回 1 并指明失败对象（Job 名）与首要原因（condition reason，如 `BackoffLimitExceeded` / `DeadlineExceeded`）。失败诊断日志（`kubectl logs --tail=50`）保留。
- 总等待预算维持 3600s（与 Job 自身 `activeDeadlineSeconds: 3600` 对齐）；`backoffLimit: 0` 不变（失败不重试语义不变）；超时兜底仍为最后出口，不再充当失败主出口。
- `deploy/tests/entry-contract.test.sh` 契约断言随实现同步（承接表 row 1 明文义务）：沿用既有假 kubectl 桩模式新增离线场景——失败 Job 数秒可判即返回（不得烧满 timeout）、成功路径仍等待终态、失败输出含对象与原因。
- 无 **BREAKING**：`test` 动词外部契约不变——动词集合、退出码语义、证据形状（`summary.json` / junit）均不变；变化的只是内部等待的终止时机。承接表 row 1 的 BREAKING 标注指上游立法产生的债务等级，随本 change 落地划账。

## Capabilities

### New Capabilities

（无——本仓按宪法 §六.9 不设能力 spec，本 change 声明 `skip_specs: true`。）

### Modified Capabilities

（无——行为对齐已生效规范 §3.3，不产生 spec 层变化。）

## Impact

- 文件清单：`deploy/deploy.sh`（`job_run` 等待段）、`deploy/tests/entry-contract.test.sh`（新增契约场景）；不触及 `norms/` 与 `skills/`（无镜像同步义务），`deploy/` 声明面（`project.yaml` / `envs/`）不动。
- 上游确认（`norms/AGENTS-project.md` §6.3）：上游判据 = 承接表 row 1 + `norms/AGENTS-deploy.md` §3.3；愿景（`docs/roadmap.md`）与架构（`docs/architecture/`）不受本修正影响，无同步义务；技术方案层不存在（常规修正，显式标注该层不存在，不作硬性缺失）。
- 行为影响：unit / systest 失败路径从最坏 2h 空等降为数秒级返回；成功路径等待行为不变。依赖目标机既有 kubectl 与 bash 内建能力，无新增依赖（执行机薄基线约束不受影响）。
- 在途影响：无——等待谓词属入口运行时行为，不改变任何已产出的证据或登记对象。
