# Proposal

## Why

现行规范对 openspec 命令的 worktree 约束只有静态门禁（AGENTS-openspec.md §六：[禁止] 在 master 执行 new change / propose / apply-change），依赖执行者自觉，没有可执行的迁移动作。本轮实测暴露：`worktree_create` 产生 detached HEAD、worktree 之间不共享未提交文件，静态门禁无法防御由此产生的产物落错位置与提交悬空；同时环境治理报告显示孤儿 worktree 已是现实问题（单次治理回收 13 个游离会话、清理 5 个孤儿空壳），无幂等键的「每次新建」会放大该问题。

## What Changes

- **§三钩子表新增迁移检查行**：openspec-propose 阶段与 openspec-apply-change 阶段各增加「开始前 worktree 迁移检查」钩子行，依据指向 §六
- **§三新增 openspec-update-change 阶段钩子节**：该阶段现无钩子节，补齐并含同一迁移检查
- **§六「生成与实施」扩写为三段式迁移动作**（统一表述，已裁决）：
  1. 会话已在 change 专属 worktree → 原地继续
  2. 专属 worktree 存在但会话不在 → 迁入（[禁止]新建）
  3. 专属 worktree 不存在 → propose 允许新建 + 迁入 + 建 `feature/<change>` 分支；apply/update [禁止]新建，拒绝并提示
- **幂等键约定**：change 名 ↔ worktree 名 ↔ `feature/<change>` 分支名，worktree 由 change 名派生、可复用，防孤儿增殖
- **两个实测坑写进规则**：迁入后 [必须] 确认脱离 detached HEAD；propose 产物 [推荐] 落地即提交
- 既有归档钩子（归档前 [必须] 在 master）保持不动，与新钩子形成生命周期对称

## Capabilities

### New Capabilities

（无——本项目 `openspec/` 不设 specs，规范内容变更 [必须] 走 skip_specs，见 AGENTS-openspec.md §一与 `../AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无——同上，规范正文是成果物而非 spec 能力面）

## Impact

- **修订文件（唯一）**：`norms/AGENTS-openspec.md`——§三钩子表（propose/apply 增行、新增 update 钩子节）、§六 worktree 分治（静态门禁扩写为三段式动作）、文末元数据（最后更新 / 版本号递增）
- **行为影响面**：openspec-propose、openspec-apply-change、openspec-update-change 三个 skill 的执行前置检查（它们消费 §三钩子表）；迁移动作依赖 OpenCode V2 worktree 工具（`worktree_create` / `session_move`）与 git
- **不改动**：项目代码、OpenCode 工具本身、worktree 生命周期出口（合并后回收归 and-feature-admit、废弃回收归 and-feature-discard、看管归 and-env-tidy，均不新设）
