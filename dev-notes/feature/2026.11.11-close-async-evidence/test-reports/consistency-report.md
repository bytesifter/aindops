# change↔代码一致性核对报告

- change：close-async-evidence
- 时间：2026-11-11 23:40:55
- 分支：feature/close-async-evidence
- 档位（profile）：delivery
- 结论：**可复核 CRITICAL 数：0**
- 核对方式：只读；对照 `openspec/changes/close-async-evidence/{proposal,design,tasks}.md` 与实现、契约测试、规范文本。

## 逐需求核对

| 需求 | 实现锚点 | 测试锚点 | 判定 |
|------|----------|----------|------|
| R-1 collect 派生 + 指纹 + 归档 | `deploy/deploy.sh:772`（derive_verdict）、`:911`（fp8 校验） | `deploy/tests/entry-contract.test.sh:635`（11-a）、`:11-e/11-f` | 一致 |
| R-2 wait 暴露 runner 事实 | `deploy/deploy.sh:1068`（runner_rc_of）、`verb_wait` 终态分支 | `entry-contract.test.sh:575`（10-f） | 一致 |
| R-3 e2e env 解析 | `deploy/deploy.sh:834`（resolve_env）、`:1003`（e2e_step 数组传参） | `entry-contract.test.sh`（12-a/12-b/12-c） | 一致 |
| R-4 唯一判定 / 去聚合 | `deploy/deploy.sh:772`（derive_verdict）、同步循环单单位判定 | `entry-contract.test.sh:386`（7-d） | 一致 |

## Findings

- CRITICAL：无。
- WARNING（无位置证据）：6.3 门禁寻址任务未勾（已按人判移交本条准出链）；systest 证据 `fail`（F-19 迁面残留，属既有缺陷，非本 change 实现偏差）；e2e 因失败即停未执行——三条均为**记账事实**，不构成实现与 change 声明的一致性偏差。
- SUGGESTION：`build` / `up` 在零工作负载仓内为秒级动作，本轮按同步执行；入口未提供这两步的异步句柄（既有能力缺口，不在本 change 范围）。

## 可复核锚点索引

- 入口判定：`deploy/deploy.sh` 的 `derive_verdict` / `runner_rc_of` / `resolve_env` / `test --collect` 分支。
- 契约测试：`deploy/tests/entry-contract.test.sh`（7-d / 10-f / 11-a / 11-e / 11-f / 12-a..c）。
- 规范：`norms/AGENTS-deploy.md` §三（wait / collect 语义）；`norms/AGENTS-test.md` §3.2（证据形状）。
