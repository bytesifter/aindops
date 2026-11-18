# Tasks

## 1. 判据不可得 fail-closed（探针 + 分类器 + 三触达点）

- [x] 1.1 编写测试：`deploy/tests/entry-contract.test.sh` 假 kubectl 桩增 `unreachable` / `ns-notfound` 两模式（环境变量驱动），新增 (5-k) 场景——断言 rc=2、kubectl 留痕无 `delete ns`、curl 留痕无 DELETE、文本含「判据不可得」、`--json` summary `retained=1` 且 reason 含执行侧指名；验证：跑该场景先红（现实现记 absent、rc=0）（标签注：(5-j) 已被 sweep 对账场景占用，自 (5-k) 起编）
- [x] 1.2 实现代码：`deploy/deploy.sh` 新增底座函数 `ns_state`（present / absent / unreachable：`command -v` 缺失与 stderr 非 NotFound 归 unreachable，stderr 命中 `not found` 归 absent，与 `job_poll:793` 同款先例），`verb_recycle` 开头探针短路——unreachable → `retained|ns|判据不可得（执行侧）` + hard_stop 面复用 + rc=2 返回；验证：(5-k) 转绿、既有 (5) 矩阵全部 rc 不变（实测 pass=191 / fail=0、`bash -n` rc=0）
- [x] 1.3 编写测试：(5-l) 场景——`ns-notfound` 模式 → rc=0、`absent` 幂等命中（真幂等重入回归保护；该用例对现实现即绿，作为修复不得破坏的回归锁入链）；验证：场景绿且随 (5) 矩阵常跑
- [x] 1.4 实现代码：三触达点改走 `ns_state` 分类器——F-36 防护（`:1567` 连接类失败不再静默放行、NotFound 跳过防护走幂等）、运行态目标读取（`:1579` present 才读 pods）、ns 删除复核（`:1685` 复核 unreachable → `failed|删除后复核不可得` rc=1）；验证：(5) 全矩阵 + (5-f) `--json` 面全绿，`bash -n deploy/deploy.sh` 通过（实测 pass=191 / fail=0、syntax rc=0）

## 2. 契约句文档

- [x] 2.1 文档：更新 `deploy/README.md` recycle 动词契约句——段一补「kubectl 不可用 / 集群不可达 = 判据不可得 → retained + rc=2，不记 absent」，复核段补「删除后复核不可得 → failed（rc=1）」；验证：README 契约句与 (5-k) / (5-l) 断言口径逐句比对一致（判据不可得→不应删附因+rc=2、NotFound→已不存在幂等、复核不可得→删除失败，三句均与实现/断言对齐）

## 3. 集成验证

- [x] 3.1 编写测试并全量验证：跑 `bash deploy/tests/entry-contract.test.sh` 离线段（含新场景计数；宿主无 kubectl 时目标机链段按既有 SKIP 口径）——验证：全绿零 fail、rc=0（实测 pass=191 / fail=0 / skip=7，含 (5-k) 7 断言 + (5-l) 3 断言；本机 bash = Git Bash 5.3，PATH 上的 WSL bash 不可用）

## Workflow follow-up

- 台账 F-82 状态推进「已派发(fail-closed-recycle-execution-side)」由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/issues.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
