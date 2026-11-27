# Design

## Context

- `UNIT_CLI_SCRIPT`（`deploy.sh:809-822`）：`npm ci` → `npm run build` → `node --test --test-reporter=junit … test/*.test.mjs`，无并发参数；node 的 `--test` 默认并发 = `os.cpus().length`（8 核机即 8 个测试文件并行）。
- `SUITE_WORKERS`（`:897`）来自 `ANDOPS_SUITE_WORKERS`（测试缝）或 `deploy.suite_workers`；`:1139` 把它注入 Job 的环境变量；但 `UNIT_CLI_SCRIPT` 里**没有任何地方读它**——控制律对 unit/cli 是空转。
- `cli/test/cli.test.mjs` 的每个用例经 `runCli`（`helpers.mjs:60-82`）`execFile(node, [BIN,…], {timeout:30000})` 起子进程；`BIN` = `cli/bin/and.js`（加载已构建的 `dist/index.js`）。
- `execFile` 在超时或进程被杀时给出 `error.code = null`；`helpers.mjs:71` 只把「字符串码」reject，其余 resolve 成 `{code:null}`，于是测试的 `assert.equal(code,0)` 报 `null !== 0`——**信号、耗时、killed 信息全部丢失**。
- `gitDirty`（`cli/src/git.ts:16-32`）把 git 异常吞成 `unavailable:true` + warning；`makeFakeRepo` 有意不建 `.git`，所以每条 update 用例的 stderr 都带一条 git 告警——它**不是病因**。
- 本轮实测：四轮 unit/cli 分别 4 / 2 / 2（`workers=1`）fail，失败用例名三轮互不相同；`unit/andops` 同指纹 755/755 全绿。

## Goals / Non-Goals

**Goals**：把「unit/cli 红」定性到可判的单一主因；让并行度控制律真正作用于 unit/cli；让下一次同类失败能自证（信号 / 耗时 / 并发度）。

**Non-Goals**：不改任何测试判据或证据口径；不改 `and` CLI 的行为；不把 timeout 调大当默认修法；不修 `gitDirty` 的告警（噪声但合法）。

## Decisions

### D1 判别实验先于任何修法

在目标机做两件事并留痕：① 在容器内以**显式** `node --test --test-concurrency=1 …` 复跑同一批用例（不改容器脚本，手动执行即可），记耗时与结果；② 采 Job 侧 `OOMKilled` 与内存用量（`kubectl describe job/pod` + cgroup `memory.events`）。

判据（写死，不靠猜）：

| 观测 | 结论 | 修法 |
|---|---|---|
| 并发=1 全绿 | 并发过载（CPU/内存争用）为主因 | D2 接线并发度即闭环 |
| 并发=1 仍红且有 OOMKilled | 内存为主因 | D2 接线 + 同时按 Job 内存上限另议（本 change 只记缺口，不擅改资源） |
| 并发=1 仍红且无 OOM、单条耗时 >30s | CLI 真慢 | 先定位慢点（本 change 只出诊断结论，不臆改 timeout） |

- 备选：直接调大 `runCli` 的 30s → 否决：会掩盖「真慢」，且不解决并发争用。

### D2 把 `SUITE_WORKERS` 接进 `UNIT_CLI_SCRIPT`

容器脚本改为 `node --test --test-concurrency="${ANDOPS_SUITE_WORKERS:-4}" …`；缺省取 `deploy.suite_workers`（与 systest 同源），并把实际 worker 数与耗时写入 `summary.parallelism`。

- 理由：并行度控制律已经在入口算好、也注入了 Job 环境，唯独 unit/cli 未消费——这是接线缺口，不是设计分歧。
- 备选：在入口侧降低控制律输出 → 否决：治不了「控制律根本没生效」这一层。

### D3 诊断字段进 `runCli`，不改断言语义

`runCli` 在被杀时返回 `{ code, signal, killed, durationMs }` 并把 `signal/killed/durationMs` 前缀到失败消息；`code` 语义保持（null = 被杀）。

- 理由：下次同类红能一眼分清「超时 / OOM / CLI 错」，不再被 stderr 里的 git 告警带偏。
- 备选：只在测试里加 `console.log` → 否决：不进 junit 报文，跨机复算时仍不可见。

### D4 收敛后由本批回归验证

修完在本批树重跑 unit 层（含一轮并发=1 对照），再把本批 qualify 继续。

## Risks / Trade-offs

- [Risk] 并发降到 1 会让 unit/cli 变慢 → 缓解：并发度由控制律给（缺省 4），仅诊断轮用 1；`summary.parallelism` 留痕便于比较。
- [Risk] `--test-concurrency` 在低版本 Node 上的可用性 → 缓解：目标机 Node 版本由 runner 镜像固定（`npm ci` 已锁 devDeps）；任务里先验一次 `node --test --help` 可检出该参数。
- [Trade-off] 本次不擅改 Job 内存上限 → 接受：若判别指向 OOM，本 change 只产出「资源缺口」结论，另立项，不混改载体。

## Migration Plan

1. 判别实验（不改代码）；
2. 用例先行：容器脚本形态守卫（含 `--test-concurrency` 与取值来源）+ `runCli` 诊断字段用例；
3. 实现：接线 + 诊断字段 + `summary.parallelism`；
4. 回归：unit/cli 三轮（并发缺省）+ 一轮并发=1；
5. 回填：本批迭代 change 清单、F-170 根因更正（master 侧）。
