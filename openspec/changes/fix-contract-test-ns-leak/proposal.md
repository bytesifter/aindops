# Proposal: fix-contract-test-ns-leak

## Why

部署入口契约测试（`deploy/tests/entry-contract.test.sh`）的 (6d-a)/(6d-b) 用例以一次性假分支（`contract-iterd/iterm-<epoch>`）在共享真机上物化 ns，但用例不回收；规范把 ns 回收绑在「分支并入主干」的生命周期终点（`norms/AGENTS-deploy.md` §四/§八），假分支永不触发该事件，于是每跑一次测试套件净增 2 个永久残留 ns（Job 两小时自清，ns 不会）。已三次复发（积压 61 → 人工回收 30 → 再生 28+），活跃开发期生成速率约 2 个/10 分钟，人工回收追不上生成。根因有两半：实现缺回收动作，规范缺「测试现场恢复」义务条款。

## What Changes

- `norms/AGENTS-test.md`：测试过程章节新增「现场恢复」义务——测试用例在共享环境物化的派生对象（ns 等），用例退出前 [必须] 经入口回收，或声明由既有机制收管（如 Job `ttlSecondsAfterFinished`）。
- `deploy/tests/entry-contract.test.sh`：(6d-a)/(6d-b) 用例各补一行 `recycle --env test --branch <分支>`（对齐同文件 (6i) L897 既有先例，幂等语义保证重入无害）；实测核查 (6) e2e 用例（`contract-<epoch>` 假分支）是否存在同款漏出，有则同款处理。
- 一次性历史修复：本修复合入 master 后，对 101 经入口 `recycle --env test --ns <ns> --branch <分支>` 显式指认形态（`norms/AGENTS-deploy.md` §三）清扫存量 `contract-*` ns，四态报告留痕。执行时实测清单（2026-11-13 实测 28 个且仍在增长），115 已实测为 0 无需处理。

## Capabilities

### New Capabilities

（无——本仓工作台不设 specs，见 AGENTS.md §六.9；本 change 的行为权威落在 `norms/AGENTS-test.md` 测试过程条款与 `deploy/tests/` 实现本体，已设 `skip_specs: true`。）

### Modified Capabilities

（无）

## Impact

- `norms/AGENTS-test.md`：+1 条款（测试过程节）。
- `deploy/tests/entry-contract.test.sh`：2 处 +1 行（可能 +1 处待核查）。
- 机器域：101 存量 ns 清扫，经入口 recycle（只读判据 + 四态报告，`norms/AGENTS-deploy.md` §3.2），非 and-machine-manage 职责（入口动词，应用 runtime 域）。
- 不改动：`deploy/deploy.sh` 入口动词语义、ns 派生规则（§四）、and-machine-manage 能力面。
- 关联但不在本 change：115 开机慢（`systemd-networkd-wait-online` drop-in 赌错网卡）属独立机器域 service 修复，走 and-machine-manage，不混入。
