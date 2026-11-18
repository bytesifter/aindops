# 迭代需求：2026.11.18-recycle-chain-convergence

- 批次：2026.11.18

## 需求清单

- R-1 recycle 执行侧判据不可得 fail-closed：ns 三态分类器（present / absent / unreachable）单一实现；`verb_recycle` 开头探针短路——unreachable → `retained` 附因（指名执行侧）+ rc=2 全停（零删除、不清一次性域），[禁止] 记 absent；NotFound → absent 幂等语义保持 rc=0（回归锁）。
- R-2 recycle 三触达点分类化：F-36 运行中 pod 防护（连接类失败不再静默放行、NotFound 跳过防护走幂等）、运行态目标读取（present 才读 pods）、ns 删除复核（复核不可得 → `failed` rc=1，[禁止] 以「请求已发出」冒充回收完成）。
- R-3 同步测试收证即删 Job：unit / systest / static 同步路径收证后与 collect 同款删 Job（连带其 pod）；删除请求失败只记账、不改判定与退出码；TTL 兜底不变；local 载体跳过；提交与删除同名（Job 名提升局部变量 + 逐单位复位）。
- R-4 契约测试覆盖：(5-k) 判据不可得全停矩阵（文本 + `--json`）、(5-l) NotFound 幂等回归锁、(7-e) 同步 unit 删 Job 计数（防御 + 收证 = 2 笔）、(13-i) 同步 static 删 Job + 删除失败记账；桩档位命令域前缀赋值不泄漏。
- R-5 入口契约句同步：`deploy/README.md` recycle 段一 / 复核段与 `test --layer` 动词句补齐本轮语义（判据不可得 → retained+rc=2 不记 absent；复核不可得 → failed rc=1；同步收证即删）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 / R-2 | P1 | 台账 F-82（67）：回收终态不可复核（假 absent），2026-11-17 实测 ns 存活 48m 漏回收 |
| R-3 | P1 | 台账 F-83（66）：Complete Job 常驻 ns 至 TTL（7200s）；101 实测 myagent 侧同型 Complete Job 常驻 4h+ |
| R-4 | P1 | 两修复的机械回归锁：无契约断言则回归不可防 |
| R-5 | P2 | 契约句与实现同步：防「实现已修、读面仍旧」的口径漂移 |

## 判据摘要

- R-1：`ns_state` 唯一实现三态；探针 unreachable → rc=2 且 items 含 `retained|ns|判据不可得（执行侧…）`；`--json` summary `retained=1` / `absent=0` 且 reason 含执行侧。
- R-2：防护 `get pods` 连接类失败 → hard_stop rc=2；NotFound → 幂等路径；删除复核 unreachable → `failed|删除后复核不可得` 且 rc=1。
- R-3：(7-e)/(13-i) 断言 `delete job` 恰 2 笔（提交前同名防御 + 收证后即清）；`RC_DEL_JOB_FAIL=1` 时动词 rc 不变且 stderr 含「删除请求失败（记账」。
- R-4：entry-contract 离线段全绿（pass≥198），新场景 11 断言齐。
- R-5：README 三处契约句与实现断言逐句比对一致（核对记录入验证报告）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 目标项目（myagent 等参照实现） | deploy.sh 为各项目自带实现；recycle 侧别 fail-closed 与同步收证即删两条语义建议下游按本迭代对齐 | 否（四态词汇未扩、`--json` 结构未变） | 无（myagent 治理线自排） |
