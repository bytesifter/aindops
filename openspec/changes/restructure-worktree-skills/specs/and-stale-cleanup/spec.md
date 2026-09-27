# Spec Delta

## REMOVED Requirements

### Requirement: master 工作区执行门禁

**Reason**: 能力随 skill 重构退役；master 门禁的清理侧语义由「只能在 master worktree 会话执行清理」重构为「依赖 analyze 全量盘点 + 分类选择目标」，清理不再强制 master 工作区门禁。
**Migration**: 新行为契约见 `and-worktree-cleanup` 的「依赖 analyze 前置盘点」与「当前应用范围限定与自保护」。

### Requirement: 当前应用范围限定

**Reason**: 能力随 skill 重构退役，由 `and-worktree-cleanup` 的「当前应用范围限定与自保护」继承，行为不变。
**Migration**: 行为契约迁移至 `and-worktree-cleanup`。

### Requirement: 自保护

**Reason**: 能力随 skill 重构退役，由 `and-worktree-cleanup` 的「当前应用范围限定与自保护」继承，行为不变。
**Migration**: 行为契约迁移至 `and-worktree-cleanup`。

### Requirement: 候选判定——feature 分支且已合并到 master

**Reason**: 能力随 skill 重构退役，由 `and-worktree-cleanup` 的「候选判定——feature 分支已合并 master」继承，行为不变。
**Migration**: 行为契约迁移至 `and-worktree-cleanup`。

### Requirement: 候选判定——三种不活跃时间维度同时满足

**Reason**: 能力随 skill 重构退役并**放宽判定**：原「三种时间维度同时超阈值才纳入候选」重构为「各时间维度独立判定、各自超龄即提示」，解决实测中几乎无候选的鸡肋问题。
**Migration**: 新行为契约见 `and-worktree-cleanup` 的「候选判定——各时间维度独立超龄」。

### Requirement: 分析模式（只读，默认）

**Reason**: 能力随 skill 重构退役；分析职责拆出为独立 skill `and-worktree-analyze`，作为清理与固化的统一前置盘点入口，并按分类口径展示。
**Migration**: 行为契约迁移至 `and-worktree-analyze`（盘点、分类展示、产物不落盘）。

### Requirement: 清理模式（确认后级联）

**Reason**: 能力随 skill 重构退役，由 `and-worktree-cleanup` 的「清理模式（确认后级联）」继承；新增「脏 worktree 先固化后清理」指引（衔接 `and-worktree-solidify`）。
**Migration**: 行为契约迁移至 `and-worktree-cleanup`。
