# change↔代码一致性核对报告：add-test-parallelism-and-stage-metering

- 时间：2026-11-13
- 分支：feature/add-test-parallelism-and-stage-metering（HEAD e9ef6c12，已合 master）
- profile：delivery
- 退出判定：**可复核 CRITICAL 数：0**

## 核对方式与能力面说明

- openspec CLI 无 `verify` 子命令（`openspec --help` 实测）；核对按 verify-standards §三 以同族只读能力履行：change 工件（proposal / design D1-D9 / tasks 26 项）↔ 实现逐条映射，证据 = 离线契约测试（`deploy/tests/entry-contract.test.sh` (13) 组 24 场景）与本地沙箱实测（worker 池 / summary 计量字段），全套 **168 pass / 0 fail / 7 skip**。
- 本会话即实现会话：映射基于逐任务验证留痕（tasks.md 3.1-3.7 / 4.1-4.2 / 5.1-5.3 / 6.1-6.2 勾选时各附验证方式与实测结论），[禁止] 手写 summary 类证据——分层测试证据仍由本轮目标机实跑产出（本报告只做 change↔代码映射核对）。

## 需求 → 实现 → 证据映射

| 需求/决策 | 实现落点 | 证据（可复核位置） |
|-----------|---------|-------------------|
| R-1 层内并行化 | deploy.sh SYSTEST_SCRIPT worker 池（轮转分片 + timeout）；AGENTS-deploy.md §三「层内并行执行语义」 | entry-contract (13-a2)(13-e)；沙箱实测（并发/超时/隔离/确定性组装）；norms/AGENTS-deploy.md:96-102 |
| R-2 合规收口 | static --async 全链路；job_poll 三分类 + wait NotFound 分型 | entry-contract (13-a)(13-b)(13-c)(13-d)；norms/AGENTS-deploy.md:87-89 |
| R-3 替身边界修正 | SYSTEST_SCRIPT 去 pytest；derive_verdict 层感知 | entry-contract (13-e)(13-f)；norms/AGENTS-test.md §1.2 指针 |
| R-4 计量与自适应 | evidence_emit timing/parallelism 字段；suites.rc elapsed 列；control_law_workers；defaults 五键 | entry-contract (13-f)(13-g)(13-h)；沙箱实测 summary.json 字段；norms/agents-defaults.yaml deploy 段 |

## Findings

### CRITICAL

（无——可复核 CRITICAL 数：0）

### WARNING

| finding | 判定依据 |
|---------|---------|
| 控制律 v1 的 pending 异常剔除以「离群样本剔除」实现（>=5 样本时末位 >2.5× 其余中位数），非 Job pending 时长直接计量——summary 未记录 pending 段 | 无位置证据（语义近似实现；v1 取舍，design D7 已声明从简，两轮数据后评估） |
| (11-d) 清扫断言语义随并行度留痕收敛为「不留无认领域」——同 fp 重提交会重建同名域（带认领行） | deploy/tests/entry-contract.test.sh (11-d) 断言注释；行为符合 D6 认领保护语义，记录以防误读 |

### SUGGESTION

| finding | 判定依据 |
|---------|---------|
| e2e 演练的 entry-contract 步时长为阶段墙钟大头（治理报告实测 20-30 分钟/轮高负载），本轮未处理（proposal 非目标已声明） | 无位置证据（另案候选，去向：暂缓(systest 并行化两轮数据后复议阶段目标)） |

## 结论

change 声明与代码一致，全部需求项均有可复核实现证据；2 条 WARNING 记账继续（无位置证据 / 语义近似已留痕），不触发停止条件。

**最后更新**：2026-11-13
