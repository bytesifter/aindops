# Proposal

## Why

opencode 为每个会话创建 git worktree，但 worktree 默认是游离态（detached HEAD），会话结束后的工作只存在于本地 worktree、且往往没有分支、没有推送——机器丢失或 `--prune` 清理 worktree 后工作即蒸发（仓库现状 4 个 worktree 中 3 个游离态、neon-moon 的 `validate-article-source-registry` 分支有提交但从未推送即为实例）。团队缺少一个可复用的 worktree 收尾能力：把当前 worktree 的工作安全落分支、合并主干、推送远端。

## What Changes

- 新增 `skills/worktree-manage/SKILL.md`：worktree 管理 skill，只处理**当前 worktree**（不跨 worktree 读取/修改/推送），两个能力：
  - **能力 1 差异分析与冲突预判**（只读）：对比当前分支与 master，输出差异清单与合并结论（可安全合并 / 有冲突 / 无法合并）
  - **能力 2 合并主干 + 落分支 + 推送远端**（交互式）：基于当前会话总结生成候选分支名并**展示给人确认**；游离态时基于当前 HEAD 用 `git switch -c` 落分支；已分支则跳过创建；合并 master（方向 master→当前分支）；推送远端建立跟踪
- 新增 `skills/worktree-manage/` 配套文件（如 `references/`），支撑两个能力的执行细节
- 能力 2 的分支名步骤为**交互式门禁**：AI 总结会话 → 生成 kebab-case 候选名 → 展示给人确认 → 确认后才执行 `git switch -c`
- skill 不内嵌分支命名规则常量：当前由 AI 基于会话总结生成候选名；**预留**未来从规范体系（`AGENTS-*.md`）运行时抽取分支命名规范的能力（规范驱动，同 validate-article 模式）

## Capabilities

### New Capabilities

- `worktree-manage`: worktree 收尾管理 skill 的行为契约——单 worktree 作用域限定、差异分析与冲突预判（只读）、合并主干 + 落分支 + 推送远端（交互式，分支名经人确认）、分支名规则预留规范驱动接口

### Modified Capabilities

<!-- 无：现有 5 个 skill 契约 spec（validate-article / norm-audit / design-system-audit / implementation-audit / openspec-upstream-audit）均无 REQUIREMENTS 变化 -->

## Impact

- 新增文件：`skills/worktree-manage/`（SKILL.md + references/）
- 新增契约：`openspec/specs/worktree-manage/spec.md`（skill 行为契约，符合 AGENTS.md §六.9）
- 不修改任何现有规范文件（`AGENTS-*.md`）与现有 skill；分支命名规范正文**不**在本 change 落地，仅预留运行时抽取接口
- 依赖：本机 git（worktree 操作）、无新增外部依赖
