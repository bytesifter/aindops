# Spec Delta

## REMOVED Requirements

### Requirement: 单 worktree 作用域限定

**Reason**: 能力废弃——项目治理 skill（and-worktree-governance）以项目为锚点全量盘点关联处置，取代原"单 worktree 作用域"交互式收尾。
**Migration**: 使用 `and-worktree-governance` 在 master worktree 会话中执行项目级治理。

### Requirement: 差异分析与冲突预判（只读）

**Reason**: 能力废弃——独立只读分析被治理的项目总览（看清，第一步）取代。
**Migration**: 治理流程先产出项目总览，无需单独分析。

### Requirement: 交互式分支名确认

**Reason**: 能力废弃——治理固化对游离态自动落分支（游离态=feature 前置状态），分支名自动生成后展示（可 `git branch -m` 修改）。
**Migration**: 治理固化链自动生成 feature 候选分支名并执行。

### Requirement: 合并主干到当前分支

**Reason**: 能力废弃——合并 master→feature（同步主干）并入治理固化链（无条件执行、冲突停下），不再作为独立确认制动作。
**Migration**: 治理固化逻辑自动执行合并 master→feature 同步。

### Requirement: 推送远端

**Reason**: 能力废弃——推送并入治理固化链（默认执行），不再作为独立确认制动作。
**Migration**: 治理固化逻辑自动推送，失败时停下报告。

### Requirement: 分支命名规范预留规范驱动接口

**Reason**: 能力废弃——分支命名规则并入治理 skill 规范驱动机制（运行时抽取）。
**Migration**: 分支候选名由治理 skill 按抽取规范生成。

### Requirement: 推送状态分析

**Reason**: 能力废弃——推送状态并入治理报告动作结果。
**Migration**: 治理报告包含各对象推送结果。

### Requirement: 提交未提交工作

**Reason**: 能力废弃——提交并入治理固化逻辑（无条件固化），不再作为独立确认制动作。
**Migration**: 治理固化逻辑自动提交并报告提交 hash。

### Requirement: 提交模式收尾链

**Reason**: 能力废弃——收尾链并入治理固化逻辑，从"逐布确认"改为"无异常连续执行 + 无条件固化"。
**Migration**: 治理固化逻辑按 提交 → 落分支 → 合并 master 同步 → 推送 连续执行。
