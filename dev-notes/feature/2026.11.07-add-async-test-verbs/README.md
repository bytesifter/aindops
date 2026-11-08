# 迭代：add-async-test-verbs（测试动词异步化）

本迭代把 `test` 的提交 / 等待 / 收证三段解耦为异步动词族（`test --async` / `wait` / `test --collect` + recycle 一次性域 GC），解除 agent 驱动链路的同步长连接阻塞；配套立法 `norms/AGENTS-deploy.md` §三 动词表与 §3.1 test 豁免面退役。

本 worktree（分支 `feature/add-async-test-verbs`）同分支承载两个 change（admit 时一并归档）：

| change | 状态 | 说明 |
|--------|------|------|
| `add-async-test-verbs` | 在途（本迭代主题） | 异步动词族实现（openspec change `add-async-test-verbs`） |
| `adjust-iteration-batch-granularity` | 已完成 8/8 | 批次粒度细化到受理日（YYYY.MM.DD），与本迭代同分支顺带承载 |

## 产物索引

- 三件套：`requirements.md`（R-1~R-7）/ `design.md`（D1-D9 决策摘要）/ `test-plan.md`（层表态 + 场景矩阵）
- 测试证据：`test-reports/`（qualify 时落 latest/ + runs/）
- 分析报告：`../analysis/add-async-test-verbs/pulse-selector-spike.md`（组 0 spike，D5 双腿形态钉死）
- 落地契约：`../../openspec/changes/add-async-test-verbs/`（proposal / design / tasks）

**分支**：feature/add-async-test-verbs
**批次**：2026.11.07

**最后更新**：2026-11-08
