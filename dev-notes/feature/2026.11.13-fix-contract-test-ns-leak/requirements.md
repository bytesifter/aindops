# 迭代需求：fix-contract-test-ns-leak

- 分支：feature/fix-contract-test-ns-leak
- 批次：2026.11.13

## 需求清单

- R-1 契约测试 (6d-a)/(6d-b) 用例退出前回收其以假分支名（contract-iterd/iterm-<epoch>）物化的 ns，套件在真机执行一轮后共享机 contract ns 计数零新增
- R-2 测试规范（norms/AGENTS-test.md）新增「环境现场恢复」义务条款（§4.5），义务本地完整表述且规范检查器全绿

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 残留每轮净增 2 个且人工回收追不上（三次复发，101 实测 28 个），不修则共享测试机持续劣化 |
| R-2 | P1 | 无成文义务则同类遗漏无规范可违，属防复发立法；验证成本低 |

## 判据摘要

- R-1：101 上执行 `deploy/tests/entry-contract.test.sh` 一轮，rc=0 且 pass>0、fail=0；执行前后 `kubectl get ns | grep -c contract` 计数差 = 0
- R-2：`python skills/_shared/tests/check_norms.py --skip-skill-checks <仓根>` errors=0 warnings=0，条款含 §锚机制指针与「义务本地完整」注记

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
