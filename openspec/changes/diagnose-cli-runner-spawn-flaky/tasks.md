# Tasks

## 1. 判别实验（先于修法，不改代码）

- [x] 1.1 在目标机容器内**显式**以并发 1 复跑 unit/cli（`node --test --test-concurrency=1 … test/*.test.mjs`，不改容器脚本），记录耗时与结果；junit 与 rc 落一次性域后回传。验证：产出「并发=1 是否全绿」的确定事实（判据见 design D1 表第一行）。
- [ ] 1.2 采 Job 侧内存事实：`kubectl describe job/pod` 的 `OOMKilled` / restart 与容器 cgroup `memory.events`（去容器内取）。验证：报告含「是否有 OOMKilled」的确定事实（判据见 design D1 表第二、三行）。

## 2. 并行度接线（先测后实现）

- [x] 2.1 写用例：`deploy/tests/entry-contract.test.sh` 增容器脚本形态守卫——`UNIT_CLI_SCRIPT` 必含 `--test-concurrency` 且取值引用 `ANDOPS_SUITE_WORKERS`（缺省 4）。验证：实现前脚本内无 `--test-concurrency`（用例红）。
- [x] 2.2 实现：`deploy.sh` 的 `UNIT_CLI_SCRIPT` 接线 `--test-concurrency="${ANDOPS_SUITE_WORKERS:-4}"`；同轮把实际 worker 数写入 `summary.parallelism`。验证：2.1 转绿；一次真实 unit/cli run 的 `summary.json` 含 `parallelism.workers`。

## 3. 被杀诊断字段（先测后实现）

- [x] 3.1 写用例：`cli/test/*.test.mjs` 增诊断用例——用一个必被杀的短超时子进程走 `runCli`，断言返回含 `signal` / `killed` / `durationMs`，且失败消息带这三项。验证：实现前 `runCli` 只返回 `code`（用例红）。
- [x] 3.2 实现：`cli/test/helpers.mjs` 的 `runCli` 增三字段与消息前缀，`code` 语义不变（null = 被杀）。验证：3.1 转绿；既有全部 cli 用例不回归。

## 4. 回归

- [x] 4.1 unit/cli 三轮（控制律缺省并发）+ 一轮并发=1 对照，逐轮记 pass/fail 与耗时。验证：按 design D1 判据给出「主因 = 并发过载 / OOM / CLI 真慢」之一的结论并入验证报告。
- [ ] 4.2 本批重跑 unit 层（`andops` + `cli`）并 collect。验证：`latest/unit/{andops,cli}/summary.json` 两份 `status=pass`。

## 5. 迭代回填

- [x] 5.1 更新 `dev-notes/feature/2026.11.27-deploy-entry-family/README.md` 的 `**change 清单**`：增列 `diagnose-cli-runner-spawn-flaky`。验证：`worktree_merge_check.py` 的 `iteration_binding.status=ok`（声明集与携带集一致）。

## 6. Job 资源契约（先测后实现）

- [ ] 6.1 写用例：`deploy/tests/entry-contract.test.sh` 增 Job 模板形态守卫——YAML 含 `requests.cpu` / `requests.memory`，且**不含 `limits`**。验证：实现前模板无 `resources` 段（用例红）。
- [ ] 6.2 实现：Job 模板补 `resources.requests`；`norms/agents-defaults.yaml` 的 `deploy` 段新增 `job_cpu_request` / `job_mem_request`（缺键兜底 500m / 512Mi）。验证：6.1 转绿；`def_deploy_key job_cpu_request` 返回取值。
- [ ] 6.3 规范：`norms/flow/AGENTS-deploy.md` §三 入口契约补条文——测试 Job [必须] 声明 requests、[禁止] 声明 limits，理由引 myagent 实测先例。验证：`check_norms.py .` rc=0 且该段可检出 `requests` 与 `limits` 禁令。

## 7. 层内并发折减与留痕（先测后实现）

- [ ] 7.1 写用例：控制律喂 `units=2` → `unit_share=2`、`workers=2`；`CL_PARALLELISM_JSON` 含 `units/unit_share/workers`。验证：实现前无第三参（用例红）。
- [ ] 7.2 实现：`control_law_workers` 第三参；`CL_PARALLELISM_JSON` / `parallelism.txt` / `summary.parallelism` 三处同字段。验证：7.1 转绿；一次真实 run 的 `summary.parallelism.units>1` 且 `workers<SUITE_WORKERS`。

## 8. 证据与诊断闭合（先测后实现）

- [ ] 8.1 写用例：`collect` 后 `run` 目录缺 `summary.json` 时动词非零退出并报「证据未落盘」。验证：实现前后置断言不存在（用例红）。
- [ ] 8.2 实现：`collect` 落盘后校验 `summary.json` 存在且非空，否则非零退出。
- [ ] 8.3 写用例：`terminal_elapsed` 非空且 ≥ 0（提交与收证同进程可见时）。验证：实现前恒 null（用例红）。
- [ ] 8.4 实现：提交时写 `submit_at` 入一次性域；`collect` 计算 `terminal_elapsed`，不可见时记 null 并注明原因。
- [ ] 8.5 写用例：桩 kubectl 给 `lastState.terminated.reason=OOMKilled` → `summary.runner.last_terminated_reason` 可读。验证：实现前无该字段（用例红）。
- [ ] 8.6 实现：删 Job 前抓 pod 容器终态原因，落 `summary.runner`。
- [ ] 8.7 写用例：`assertCode` 失败消息含 `[runner-diagnostics]`。验证：实现前无 `assertCode`（用例红）。
- [ ] 8.8 实现：`helpers.mjs` 增 `assertCode`；22 处裸 `.code` 断言改用。验证：全量 cli 用例不回归。

## 9. 回归与批次

- [ ] 9.1 unit 层双绿（折减生效）：`andops` 755/755、`cli` 全 pass，`latest/` 两份 `status=pass`。
- [ ] 9.2 对照轮：`workers=1` 与缺省并发各一轮，耗时与 `units/unit_share` 入验证报告。
- [ ] 9.3 本批 4.2 复跑并 collect，两层 `status=pass` 后交回 qualify。

## Workflow follow-up

- F-170 根因更正（原假设「spawn rc=null 与 workers=4 并发」→ 「控制律未接线到 unit/cli + Job 无资源契约 + 被杀信号不可读」）由 master 侧 `and-workitem-grade` / `append` 事件回填，本 change 不直接改台账投影。
- OOM 取证若显示确实 OOMKilled：资源口径（requests 数值）按实测上调并回填 `agents-defaults`，仍 [禁止] 引入 limits。
