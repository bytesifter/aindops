# Proposal

## Why

本轮准出在 `unit/cli` 卡死，四轮证据（含 `workers=1` 诊断轮）全部红；进一步追代码发现**台账 F-170 的登记假设（「spawn rc=null 与 workers=4 并发的交互」）方向是对的，但漏掉了真正的接线缺口**：

1. **并发控制在 unit/cli 根本没接线**：`deploy/deploy.sh:809-822` 的 `UNIT_CLI_SCRIPT` 直接跑 `node --test … test/*.test.mjs`，**没有 `--test-concurrency`**——node 默认按 CPU 数并发。而 `SUITE_WORKERS` 在 `:897` 算出来、在 `:1139` 注入成 Job 环境变量，但容器脚本**从未消费它**（`ANDOPS_SUITE_WORKERS=1` 也只改了环境里的一个数字）。
2. **失败被误读成 git 问题**：`cli/test/helpers.mjs:66-81` 把被杀的子进程（`error.code` 非字符串）映成 `code:null`，测试断言 `assert.equal(code,0)` 于是报 `null !== 0`，而同一条 stderr 里恰好有 `! 无法检测 git 脏状态 … not a git repository`——那只是 `makeFakeRepo`（`helpers.mjs:24`）故意不 `git init` 造成的**告警噪声**（`cli/src/git.ts:16-32` 把它吞成 `unavailable:true`），三年来的排查方向被带偏。
3. **判别缺证据**：本轮只知「红」，不知道是 30s 超时还是 OOM 杀；`null` 两种都长得一样。
4. **层内多 Job 并发没有任何资源契约**：Job 模板里 `resources` 段计数 = 0（BestEffort），`--async` 把整层单位背靠背提交（`deploy.sh:1472`）。两个 unit Job 齐上时，cli 侧 17 条断言全部 `null !== N`（子进程被杀），而 `workers=1` 与 `=4` 计数完全一致——瓶颈不在单 Job 内。先例：`myagent` 的入口已有 `requests(cpu 500m / memory 512Mi)` 且注明「**禁 limits**」的实测理由（`D:\code\myagent\deploy\deploy.sh:2685-2692`）——andops 是落后的一方。
5. **诊断字段进不了报告**：`signal/killed/durationMs` 写进了 stderr，但 76 处 `.code` 断言里有 22 处不带 stderr 消息（如 `cli.test.mjs:137`），红的报文里看不到信号，诊断等于白加。

## What Changes

- **判别先于修**：在目标机以受控并发（显式 `--test-concurrency=1`）复跑 unit/cli，并在 Job 侧采 OOMKilled / 内存用量；判定主因 = 并发过载（超时）还是 OOM。二选一的判据写进 design，不靠猜。
- **接线并行度**：`UNIT_CLI_SCRIPT` 增 `--test-concurrency="${SUITE_WORKERS}"`，让既有的并行度控制律真正作用于 unit/cli；`summary.parallelism` 留痕本轮 worker 数。
- **诊断可读**：`runCli` 在被杀时保留 `signal` / `killed` / `duration` 并写进失败消息，让「超时 ≠ OOM ≠ CLI 真有错」一眼可分；断言语义不变。
- **Job 资源契约**：测试 Job 声明 `requests.cpu` / `requests.memory`，**[禁止] 声明 limits**（cgroup 节流与容器内 OOM-kill 会造成「junit 残缺 + 连锁红」，先例见 myagent）；取值进 `agents-defaults` 的 `deploy` 段（`job_cpu_request` / `job_mem_request`），项目可覆盖。
- **层内并发折减**：控制律侧接收「同层单位数」，输出 `unit_share`；evidence 记 `units` / `unit_share` / `workers`（可复算「为什么这轮是 2 而不是 4」）。
- **证据闭合**：`collect` 后置空证据断言；`terminal_elapsed` 由提交时刻计算；收证前抓 pod `lastState.terminated.reason` 落 `summary.runner`（OOM 可采）。
- **断言带诊断**：抽 `assertCode` 包装，失败消息默认带 `stderr`；22 处裸 `.code` 断言改用。
- **台账与迭代**：F-170 的根因更正（master 侧登记）；本批迭代 `**change 清单**` 增列本 change（本.change 是让本批判出闭环的前置修复）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——修的是执行载体与测试夹具的诊断面，不改任何判据）

## Impact

- `deploy/deploy.sh`（`UNIT_CLI_SCRIPT` 并发接线 + 并行度留痕）
- `deploy/tests/entry-contract.test.sh`（容器脚本形态守卫）
- `cli/test/helpers.mjs`（`runCli` 被杀诊断字段）
- `norms/flow/AGENTS-deploy.md`（§三 入口契约：Job 资源声明条文与 myagent 先例）
- `norms/agents-defaults.yaml`（`deploy.job_cpu_request` / `deploy.job_mem_request`）
- `cli/test/cli.test.mjs`（22 处 `.code` 断言补诊断消息）
- `dev-notes/feature/2026.11.27-deploy-entry-family/README.md`（change 清单增列）
- 台账承接：F-170（`diagnose-cli-runner-spawn-flaky`）；同时解锁本批 `unit/cli` 门禁

## 上游引用

- 分层证据与判定：`norms/flow/AGENTS-test-flow.md` §1.2
- 并行执行语义与缺省：`norms/flow/AGENTS-deploy.md` §三（层内并行执行语义）
- 取值面：`norms/agents-defaults.yaml` 的 `deploy.suite_workers` / `workers_max`
- 测试栈约定：`norms/team/AGENTS-test-conventions.md`
- 先例：F-170（本轮登记行）、`close-async-evidence`（证据判定口径）

## 触碰路径

```text
deploy/deploy.sh
deploy/tests/entry-contract.test.sh
cli/test/helpers.mjs
cli/test/cli.test.mjs
norms/flow/AGENTS-deploy.md
norms/agents-defaults.yaml
dev-notes/feature/2026.11.27-deploy-entry-family/README.md
```
