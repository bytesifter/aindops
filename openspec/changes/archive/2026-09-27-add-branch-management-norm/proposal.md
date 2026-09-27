# Proposal

## Why

分支工作流（worktree 承载 `feature/*` 开发 → 合并 master 集成测试 → 测试通过打 tag 发布）已在 `and-worktree-manage` / `and-stale-cleanup` 两个 skill 契约与仓库实践中隐含存在，但从未成文；`and-worktree-manage` 预留了「从规范体系运行时抽取分支命名规则」的接口（`references/branch-naming.md`），却因规范正文缺失而无法落地。本次将分支管理约定成文，并把接口接上。

## What Changes

- `norms/AGENTS-project.md` §五「通用开发规范」新增 **5.3 分支管理** 小节（约 5-8 行）：声明采用 GitHub Flow（附官方 Guide 出处），约定唯一长期分支 master、唯一开发分支 `feature/<kebab-case>`、tag `v<主>.<次>.<补>` 发布语义、只向前修复、--no-ff 合并
- `skills/and-worktree-manage/references/branch-naming.md` 更新：分支命名规范已就绪，「未来从规范体系抽取（预留）」改为「抽取 `AGENTS-project.md` §5.3」
- **不新建** 独立规范文件（分支管理不配独立规范，并入通用开发规范即可）
- **不改** `AGENTS.md` §二 路由表（无新规范文件）、skill 逻辑（worktree-manage / stale-cleanup 行为不变）

## Capabilities

<!-- skip_specs: true —— 纯规范文档变更（AGENTS-project.md 追加小节 + skill 引用指针更新），不改任何 skill 行为契约；规范内容变更走 skip_specs，符合 AGENTS.md §六.9 -->

### New Capabilities

<!-- 无：不引入新行为能力 -->

### Modified Capabilities

<!-- 无：worktree-manage / stale-cleanup 行为契约不变，仅 references/branch-naming.md 的接口从"预留"变为"已就绪" -->

## Impact

- 修改：`norms/AGENTS-project.md`（新增 5.3 小节，版本 4.1 → 4.2，更新「最后更新」）
- 修改：`skills/and-worktree-manage/references/branch-naming.md`（指针更新）
- 不修改：`AGENTS.md` §二、`and-stale-cleanup`、`and-worktree-manage` skill 逻辑
- 外部影响：分支命名规则权威源由「AI 会话总结 + 人确认」变为「规范抽取 + 人确认」，门禁点不变，仅候选名来源变化
