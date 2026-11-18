# 迭代技术方案：2026.11.18-recycle-chain-convergence

- 批次：2026.11.18

## 背景与约束

- 本迭代由 openspec 探索会话驱动（2026-11-18：宿主会话 / 双仓 worktree / 101 ns 只读盘点 + 台账总分排批）；立项时 101 实测 andops 侧 ns 零残留、缺陷在判据侧别与对象清理面。
- 零工作负载项目：`deploy/` 空镜像清单，测试经 ns 内 Job + 共享 runner 执行。
- 改动面集中在 `deploy/deploy.sh`（`verb_recycle` 判据侧 + `verb_test` 同步臂）、`deploy/tests/entry-contract.test.sh`、`deploy/README.md`；skills/ 与 norms/ 零改动（本轮不触发本地镜像同步义务）。
- F-82 / F-83 同为 2026-11-17/18 治理轮登记，域同（回收 / 清理链）、测试面同（entry-contract），合并为一个迭代两条 change（先例：2026.11.16 迭代双 change）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | `ns_state` 三态分类器唯一实现（kubectl 二进制缺失与 stderr 非 NotFound → unreachable；NotFound → absent） | 三触达点口径必须单点收敛——F-82 根因即三处各自内联判断的口径漂移；NotFound 分类先例 = `job_poll`（§3.3 分型） | 三触达点各自内联判断（漂移复现） |
| D2 | unreachable → `retained` 附因 + rc=2 全停（复用 hard_stop 输出面） | 对齐 `AGENTS-deploy` §3.2 段一既有立法；四态闭集是 README / 治理报告 / tidy / discard 共同消费契约 | 新增第五态（下游牵连）；记 absent（缺陷本体）；记 failed（未发起删除，语义不符） |
| D3 | 同步收证后删 Job 与 collect 同款（失败只记账、TTL 兜底不变） | collect 既有语义对齐，改动最小；F-83 即「只靠 TTL」的现状 | 提前到收证前删（破坏「证据先于销毁」）；只靠 TTL（现状即缺陷） |
| D4 | 同步 Job 名提升局部变量 + `sync_job_submitted` 标志（逐单位复位） | submit 与 delete 必须同名（否则删不到）；混合 carrier 时 local 不得复用上一单位的删除状态 | 行内名跨段复用（不可引用） |
| D5 | 桩档位命令域前缀赋值（不 export） | export 泄漏实测污染 (9-c)：LIB `job_submit` 预置无认领行域 → sweep_orphans 轮询留痕；(7-d) 先例同款 | export + 手工 unset（易漏） |

## 关键取舍

- **判据不可得方向一律保守**：宁可「该删不删」（可重入恢复），不可误删（F-36 历史事故即误删共享 runner 集群件）。
- **F-87 / F-61 不入本轮**：ref 闭环涉目标机 bare 仓 master 快进机制（复杂度高），僵尸 pod 判据依赖健康度感知（设计未定）；均已在台账独立行，另排批次。
- **二进制缺失分支不单独造测试环境**：与 unreachable 共用分类器与短路路径（探针 `command -v` 一行承载，无独立行为面）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无（本仓） | 无 | 否 | 无 |
