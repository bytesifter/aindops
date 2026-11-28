# Proposal

## Why

契约测试每轮用一次性分支派生 ns 并在目标机实建，但 `cleanup()` 只回收两条分支，其余全部滞留：

- `deploy/tests/entry-contract.test.sh:68-70` 的 `cleanup()` 只 recycle `BRANCH` 与 `ITER_BRANCH`；
- `ITER_BRANCH` 迟至用例文件后段（`:1286`）才赋值，脚本在早段异常退出时该值为空 → 回收是空操作；
- 同一轮的 `GUARD_BRANCH`（`:990`）、`D6D_BRANCH`（`:1263`）、`D6M_BRANCH`（`:1273`）各自经 `up` / `test` 派生并创建 ns，**从未进入回收面**。

后果：契约 ns 在目标机单调累积（台账 F-33 实测存量 30 个、最老 3 天），etcd 对象无上限增长；治理轮因入口无对应通道只能记因跳过，只能靠人工一次性清。

## What Changes

- **测试侧自清（防新增泄漏）**：`cleanup()` 改为逐 ns 显式回收本轮**全部**派生 ns（`recycle --ns <ns>` 显式指认形态，判据已存在），不再只认一条 `ITER_BRANCH`，并对空值跳过而不是发空命令。
- **存量收敛（经入口）**：`prune` 增档 `--scope ns`——候选 = `ns_derive("contract-<ts>")` 形态的 ns、年龄门筛选，**活跃性守卫**：ns 内含 `Running` / `Pending` pod 或未终态 Job 一律不删；`--dry-run` 逐条输出，`--yes` 才删；非目标机（无 kubectl）记 `not_applicable`。
- **规范只增面**：`norms/flow/AGENTS-deploy.md` §3.2 增 `prune --scope ns` 判据段（与 `--scope tmp` 同款形态），显式写明 [禁止] 触碰运行中 ns、[禁止] 与镜像候选混判。
- **取值面**：新增 `deploy.contract_ns_reclaim_age_days`（默认 7）到 `norms/agents-defaults.yaml`，读取方式与既有 `tmp_reclaim_age_days` 同源。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——本 change 只补入口机制与测试自清，不改变既有回收判据）

## Impact

- `deploy/tests/entry-contract.test.sh`（`cleanup()` 覆盖面）
- `deploy/deploy.sh`（`verb_prune` 新增 `--scope ns` + `_prune_ns` 实现）
- `norms/flow/AGENTS-deploy.md`（§3.2 增 `prune --scope ns` 判据段）
- `norms/agents-defaults.yaml`（`deploy.contract_ns_reclaim_age_days`）
- 台账承接：F-33（`prune-contract-ns`）

## 上游引用

- 回收 / 清理判据与四态：`norms/flow/AGENTS-deploy.md` §3.2
- 显式指认回收形态（`recycle --ns`）：同文件 §一 动词面
- 默认值分离（可迭代默认值不写死在规范）：根 `AGENTS.md` §六.5
- 一次性域与 ns 派生：同文件 §四 / §五
- 先例：`closeout-reclaim-channel`（`prune` 动词落地）、`scope-iteration-gates`（门禁面收窄同类，域不同）

## 触碰路径

```text
deploy/deploy.sh
deploy/tests/entry-contract.test.sh
norms/flow/AGENTS-deploy.md
norms/agents-defaults.yaml
```
