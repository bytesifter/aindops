# Tasks

## 1. 判别实验（先于修法，不改代码）

- [ ] 1.1 在目标机容器内**显式**以并发 1 复跑 unit/cli（`node --test --test-concurrency=1 … test/*.test.mjs`，不改容器脚本），记录耗时与结果；junit 与 rc 落一次性域后回传。验证：产出「并发=1 是否全绿」的确定事实（判据见 design D1 表第一行）。
- [ ] 1.2 采 Job 侧内存事实：`kubectl describe job/pod` 的 `OOMKilled` / restart 与容器 cgroup `memory.events`（去容器内取）。验证：报告含「是否有 OOMKilled」的确定事实（判据见 design D1 表第二、三行）。

## 2. 并行度接线（先测后实现）

- [ ] 2.1 写用例：`deploy/tests/entry-contract.test.sh` 增容器脚本形态守卫——`UNIT_CLI_SCRIPT` 必含 `--test-concurrency` 且取值引用 `ANDOPS_SUITE_WORKERS`（缺省 4）。验证：实现前脚本内无 `--test-concurrency`（用例红）。
- [ ] 2.2 实现：`deploy.sh` 的 `UNIT_CLI_SCRIPT` 接线 `--test-concurrency="${ANDOPS_SUITE_WORKERS:-4}"`；同轮把实际 worker 数写入 `summary.parallelism`。验证：2.1 转绿；一次真实 unit/cli run 的 `summary.json` 含 `parallelism.workers`。

## 3. 被杀诊断字段（先测后实现）

- [ ] 3.1 写用例：`cli/test/*.test.mjs` 增诊断用例——用一个必被杀的短超时子进程走 `runCli`，断言返回含 `signal` / `killed` / `durationMs`，且失败消息带这三项。验证：实现前 `runCli` 只返回 `code`（用例红）。
- [ ] 3.2 实现：`cli/test/helpers.mjs` 的 `runCli` 增三字段与消息前缀，`code` 语义不变（null = 被杀）。验证：3.1 转绿；既有全部 cli 用例不回归。

## 4. 回归

- [ ] 4.1 unit/cli 三轮（控制律缺省并发）+ 一轮并发=1 对照，逐轮记 pass/fail 与耗时。验证：按 design D1 判据给出「主因 = 并发过载 / OOM / CLI 真慢」之一的结论并入验证报告。
- [ ] 4.2 本批重跑 unit 层（`andops` + `cli`）并 collect。验证：`latest/unit/{andops,cli}/summary.json` 两份 `status=pass`。

## 5. 迭代回填

- [ ] 5.1 更新 `dev-notes/feature/2026.11.27-deploy-entry-family/README.md` 的 `**change 清单**`：增列 `diagnose-cli-runner-spawn-flaky`。验证：`worktree_merge_check.py` 的 `iteration_binding.status=ok`（声明集与携带集一致）。

## Workflow follow-up

- F-170 根因更正（原假设「spawn rc=null 与 workers=4 并发」→ 「控制律未接线到 unit/cli + 被杀信号不可读」）由 master 侧 `and-workitem-grade` / `append` 事件回填，本 change 不直接改台账投影。
- 若判别指向 OOM：本 change 只产出「Job 内存缺口」结论，资源调整另立项，[禁止] 在本 change 内擅改 Job 资源声明。
