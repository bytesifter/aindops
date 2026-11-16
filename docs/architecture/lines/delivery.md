# 交付线

## 1. 定位与读者

- **本文**：交付线的**线契约**——对象、状态、owner、门、证据、缝。系统模型见 [`../system-model.md`](../system-model.md)。
- **读者**：交付流程作者、评审者。
- **不覆盖**：具体门禁判据见 `norms/AGENTS-test.md` / `AGENTS-docs.md` / `AGENTS-openspec.md`；skill 行为见 `skills/`。

## 2. 对象与状态

```text
change / 迭代 / 分支 / 证据 / master / release
开发 -> 提交 -> 验证 -> 推送 -> 门禁 -> 合并 -> 归档 -> 集成
```

## 3. Owner 与门

| 阶段 | owner | 门 | 证据 |
|---|---|---|---|
| 准出 | `and-feature-qualify`（流程） | 入口 / 三件套 / 证据 | 迭代 `test-reports/latest/**` |
| 判定 | `and-feature-assess`（能力） | 无 gate；出 findings + 建议 | 评估 findings |
| 准入 | `and-feature-admit`（流程） | merge gate | 集成收口报告 |
| 发布 | `and-version-release`（占位） | 发布审批 | 未来 |

## 4. 交付内部缝（S6）

```text
qualify --(分支 + 证据 + 评估)--> admit
   |                                  |
   +--> and-feature-assess <----------+
          findings + recommended_disposition
```

- 评估器只出建议；qualify / admit 各自计算 `allowed` 并记录。
- 同一评估器、同一 rubric；两次输入不同（worktree / feature ref）。
- [禁止] qualify 或 admit 另造一套语义判定。

## 5. 交付 ↔ 环境缝（S3）

- 部署 / 测试 / 证据 / 计划表态在 `verification-pipeline` + `norms/AGENTS-deploy.md`；交付线只消费，不实现。
- 证据由入口 `test --collect` 派生；交付线只读 `summary.json`。
- **门禁读面**：admit 的门禁以 `--dir <feature worktree>` 读未合并分支的计划与证据；[禁止] 以 `--dir master` 读（master 侧只做合并 / 归档 / 收口）。
- **T2 隔离**：master 集成验证在每轮独立的 `master-t2-<时间戳>` detached worktree（@ `origin/master`）内执行，[禁止] 复用共享 master worktree。
- **豁免分离**：计划表态只豁免**证据义务**（T1 / G3 消费）；T2 是**集成覆盖**，按 profile 走、[禁止] 继承计划 `not_needed`；T2 跳层须独立人工确认并落收口报告。

## 6. 边界

- 交付线不做机器供给 / 环境看管 / 回收（归环境线）。
- **S3 例外（分支生命终点）**：`and-feature-admit` 在合并后回收获分支的生命周期对象（目标机工作树 / `ns` / 镜像 tag / 本地工作树与分支），这是「主线持有生命终点」的既有例外；判据与四态账归 `_shared/references/reclaim-contract.md`，其余环境回收仍归环境线。
- 交付线不做内容面审计（归知识线）；只消费审计报告。
- 交付线不做发布（占位）。

**最后更新**：2026-11-16
**版本**：2.0
**相关文件**：[../system-model.md](../system-model.md)、[../../technical/assessment.md](../../technical/assessment.md)、[../../../skills/and-feature-assess/SKILL.md](../../../skills/and-feature-assess/SKILL.md)
