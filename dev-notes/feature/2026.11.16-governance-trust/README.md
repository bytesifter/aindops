# 迭代：2026.11.16-governance-trust

- 需求 / 方案 / 测试计划见同目录三件套（requirements.md / design.md / test-plan.md），随 apply 阶段创建。

## 说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由下方清单声明，分支名只作执行场地。
- 证据寻址默认落本目录 `test-reports/`。
- 本迭代承接环境治理的两条信任链：盘点数据面可信（源不可得 / 归属折叠 / 陈旧投影时 [必须] fail-closed 且结论可复核）与目标机工作树回收闭环（判据例外 + 可执行通道）；归档 change 的未完成门槛项按台账 F-65 在本迭代承接验证。
- 本轮范围只收 P0 五条（F-69 / F-52 / F-28 / F-64 / F-38），不扩到收口链可执行簇（F-59 / F-60 / F-61 / F-63 / F-68）与规范分层（W4 / W5），后者单独排批次。

**分支**：feature/governance-trust
**批次**：2026.11.16
**change 清单**：fix-governance-dataplane-failopen, close-target-worktree-reclaim, add-governance-trust-triad
**内容面**：mixed

**最后更新**：2026-11-16
**版本**：0.1
