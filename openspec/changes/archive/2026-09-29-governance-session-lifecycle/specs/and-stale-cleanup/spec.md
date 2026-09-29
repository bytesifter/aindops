# Spec Delta

## REMOVED Requirements

### Requirement: master 工作区执行门禁

**Reason**: 能力废弃——项目治理 skill（and-worktree-governance）继承"master worktree 执行入口"门禁，原 skill 整体能力被取代。
**Migration**: 使用 `and-worktree-governance` 在 master worktree 会话中执行项目级治理。

### Requirement: 当前应用范围限定

**Reason**: 能力废弃——治理的"项目治理锚点"继承并扩展"只处理当前应用"范围。
**Migration**: 治理 skill 锚定当前 projectID，关联 change/worktree/分支/会话。

### Requirement: 自保护

**Reason**: 能力废弃——治理自保护扩展为"不处置 master worktree + 活跃会话沙箱保留 + in-progress change 分支保留"。
**Migration**: 治理 skill 自动排除 master worktree，活跃会话沙箱与 in-progress 分支。

### Requirement: 候选判定——feature 分支且已合并到 master

**Reason**: 能力废弃——候选判定并入治理代码终端态（已合并+干净+非 in-progress 即清理）。
**Migration**: 治理 skill 按代码终端态判定，不再依赖独立候选集。

### Requirement: 候选判定——三种不活跃时间维度同时满足

**Reason**: 能力废弃——三时间维度同时超阈值判定是鸡肋根源；治理改为双信号（git 状态管代码、会话闲置时间管会话），不再用 worktree 年龄阈值。
**Migration**: 处置由代码终端态 + 会话闲置时间驱动。

### Requirement: 分析模式（只读，默认）

**Reason**: 能力废弃——独立只读分析被治理项目总览（看清，第一步）取代。
**Migration**: 治理流程先产出项目总览，无需单独分析。

### Requirement: 清理模式（确认后级联）

**Reason**: 能力废弃——确认后级联清理改为治理无异常连续执行（代码终端态直接清理，会话按闲置回收）。
**Migration**: 治理自动清理代码终端态对象、按闲置回收过期会话，git 拒绝/冲突/失败时停下。
