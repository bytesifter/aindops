# 迭代技术方案：unify-lifecycle-object-list

```markdown
# 迭代技术方案：unify-lifecycle-object-list

- 分支：feature/unify-lifecycle-object-list
- 批次：2026.11.15

## 背景与约束

- 对象 / 动作 / owner 语义散在 reclaim-contract、inventory-contract、四个 closeout skill 与两张报告模板；同对象多说法已漂移。
- 既有收口动作只覆盖 merge / archive / reclaim / handoff；构建、编译、测试、部署、推送、发布未进任何清单。
- DSH 会话无 agent 删除通道；W1（bb680ccb，独立 worktree）已实现三 owner 交接但与本迭代模型冲突。
- `release` 为 admit 后旁路（and-version-release 占位）；master 已合并 ≠ 发布。
- 本仓 openspec 不设 specs（根 AGENTS.md §六.9）；契约随 skill 分发，文档只投影。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 两轴：lifetime（ephemeral/durable/released）× owner（repo/host/machine） | 「external / permanent」混轴无法回答 ns 是临时还是外部 | 三类互斥（否决：混寿命与归属） |
| D2 | A 对象表 + B 动作表 + C 运行实例表 | 对象与动作分离，报告只渲染 C | 两张宽表（否决：静态声明与运行态混杂） |
| D3 | 阶段 owner：qualify 创建、admit 端到端收口、tidy 只审计、discard 只删孤儿 | admit 对当轮负责；tidy/discard 不抢 owner | W1 三 owner（否决：无人负责当轮） |
| D4 | C 落 `dev-notes/feature/<迭代>/lifecycle.json` | 跨 skill 续接需要 durable 记录 | 只在报告里维护（否决：admit 读不到 qualify） |
| D5 | 命名两轴派生：branch 允许两种、ns/worktree/image/feat_dir 从 branch-normalized 派生 | 与 deploy.sh 现状一致，`validate-identity` 前置阻断歧义 | 单一强制格式（否决：与在途分支冲突大） |
| D6 | W1 标 superseded，机制移植 | 架构正确性优先；先合 W1 再改是双倍返工 | 先合 W1 再 update（否决：引入错误 ownership） |

## 关键取舍

- B 表选择「静态闭集 + checker 容忍括号注解 / 多值 cell」而非强解析 Markdown 表：契约可读性优先，机械校验以闭集值为准。
- `archive-session` 的 executor 是 host UI（人执行、admit 复核）：不做 DSH 自动归档 adapter（宿主无 agent 通道），失败态显式 `blocked-host`。
- 本 change 不清理陈旧 merged worktree（冻结勿用）：处置属治理轮，避免与只读审计混淆。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| W3 refactor-closeout-standards | 只引用 A/B/C | 否 | refactor-closeout-standards |
| W2 add-duplicate-implementation-audit | duplicate / content_face 接入 A/B | 否 | add-duplicate-implementation-audit |
| DSH 归档 adapter | 未来另立 change | 否 | 无（未立项） |
```

**最后更新**：2026-11-15
**版本**：0.1
