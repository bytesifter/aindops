# 迭代需求：fix-recycle-snapshot

- 分支：feature/fix-recycle-snapshot
- 批次：2026.11.12

## 需求清单

- R-1 建立跨载体的回收契约：对象归属（主回收 / 兜底）、可删性判据、四态账、单一兜底出口与「本轮 vs 存量」分界，供 admit / tidy / discard 指针消费。
- R-2 入口 `recycle` 判据解耦：候选为空集免采快照；七类采集逐类记因；采集/解析失败只锁镜像 tag，`ns` 回收与域 GC 照常；`rc=2` 收窄为「目标事实不可得」。
- R-3 入口为集群一次性负载建立持有期：`ttlSecondsAfterFinished`（下限 = `activeDeadlineSeconds` + 收证窗口）、`test --collect` 收证即清 Job、对象侧对账。
- R-4 `and-env-tidy` 退回只读盘点：交出代码对象删除执行，仅保留会话回收 / 孤儿空壳 / 制品分析；治理报告增「已合并载体残留（无主）」稳定小节（逐条尖端 SHA）。
- R-5 `and-feature-discard` 承接唯一兜底：甲（未合并，逐对象）/ 乙（已合并载体，批量授权 + SHA）/ 丙（集群残留，经入口）三档；执行入口接受 admit 未收敛项。
- R-6 `and-feature-admit` 生命终点回收扩为 6 件套（补测试过程产物），未收敛项去向改 `discard`；三处载体句改「载体无关」。
- R-7 存量归零 episode：远端 feature 分支、`ns` 池、本地滞留已合并 worktree 全部清零并逐条留证。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-2 | P0 | 五轮回收卡死的直接机制（判据失败阻断 `ns`），是唯一「止血」项 |
| R-3 | P0 | 每轮测试新增 2–4 个无 TTL 的 Job/pod，净增长持续 |
| R-1 | P1 | 归属断链的根因（tidy 看+动、discard 只动未合并）；契约是后续四条的支点 |
| R-5 | P1 | 113 条已合并远端分支与 37 个 `ns` 的唯一合法出口 |
| R-4 | P1 | 设计口径（tidy 只读）回归；报告小节是乙档候选来源 |
| R-6 | P1 | 回收清单补项与去向纠偏，闭合指针环 |
| R-7 | P1 | 债不再累积的前提；一次性 episode，不进每轮 |

## 判据摘要

- R-1：`reclaim-contract.md` 含五节（对象矩阵 / 判据 / 四态账 / 不变量 / 判据树），三份消费方标准各一条指针且 `check_skill_contracts` 0 命中。
- R-2：契约测试 (5-e) 判据不可得 rc=0 且 `ns` 照删、`(5-g)` 空候选免采、`(5-h)` 逐类记因、`(5-i)` 目标事实全停 rc=2；101 实机套件全绿。
- R-3：apply 体含 `ttlSecondsAfterFinished` 且 ≥ 3720（低于即 die）；`collect` 路径日志含「Job 清理」。
- R-4：tidy SKILL 与标准无执行调用；模板含「已合并载体残留（无主）」小节。
- R-5：`discard-standards` 含甲乙丙三档与乙档删除序列；门禁含三源。
- R-6：admit SKILL 与标准均 6 项、去向为 discard 且明写禁止交 tidy。
- R-7：`origin/feature/*` = 0、`andops-*` ns = 0、本地滞留已合并 worktree = 0，逐条 SHA / rc 落治理报告。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
