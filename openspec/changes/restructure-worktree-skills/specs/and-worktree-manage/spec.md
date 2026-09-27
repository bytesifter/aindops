# Spec Delta

## REMOVED Requirements

### Requirement: 单 worktree 作用域限定

**Reason**: 能力随 skill 重构退役，由 `and-worktree-solidify` 的「单 worktree 作用域限定」继承并扩展（支持 analyze 分类结果指定目标）。
**Migration**: 行为契约迁移至 `and-worktree-solidify`（同一 change 新增能力）。

### Requirement: 差异分析与冲突预判（只读）

**Reason**: 能力随 skill 重构退役；差异分析与冲突预判职责并入 `and-worktree-analyze`（分类展示）与 `and-worktree-solidify`（合并前预判）。
**Migration**: 盘点分类见 `and-worktree-analyze`；合并预判见 `and-worktree-solidify` 的「合并主干默认直接执行」。

### Requirement: 交互式分支名确认

**Reason**: 能力随 skill 重构退役，由 `and-worktree-solidify` 的「落分支经用户确认」继承，行为不变。
**Migration**: 行为契约迁移至 `and-worktree-solidify`。

### Requirement: 合并主干到当前分支

**Reason**: 能力随 skill 重构退役；合并方向不变，但确认语义由「合并仅在用户确认后执行」改为「预判无冲突默认直接执行、冲突才停下探索」。
**Migration**: 新行为契约见 `and-worktree-solidify` 的「合并主干默认直接执行」。

### Requirement: 推送远端

**Reason**: 能力随 skill 重构退役，由 `and-worktree-solidify` 的「推送远端」继承，行为不变。
**Migration**: 行为契约迁移至 `and-worktree-solidify`。

### Requirement: 分支命名规范预留规范驱动接口

**Reason**: 能力随 skill 重构退役；该预留接口约束（不内置固定命名规则、预留运行时抽取接口）迁移至 `and-worktree-solidify` 的「落分支经用户确认」。
**Migration**: 行为契约迁移至 `and-worktree-solidify`。

### Requirement: 推送状态分析

**Reason**: 能力随 skill 重构退役；推送状态（领先/落后/未跟踪）分析并入 `and-worktree-analyze` 的分类展示维度。
**Migration**: 行为契约见 `and-worktree-analyze` 的「分类展示」。

### Requirement: 提交未提交工作

**Reason**: 能力随 skill 重构退役，由 `and-worktree-solidify` 的「提交未提交工作」继承，行为不变。
**Migration**: 行为契约迁移至 `and-worktree-solidify`。

### Requirement: 提交模式收尾链

**Reason**: 能力随 skill 重构退役；收尾链（提交 → 落分支 → 合并 → 推送）迁移至 `and-worktree-solidify` 的「固化收尾链」，其中合并改为默认直接执行。
**Migration**: 新行为契约见 `and-worktree-solidify` 的「固化收尾链」。
