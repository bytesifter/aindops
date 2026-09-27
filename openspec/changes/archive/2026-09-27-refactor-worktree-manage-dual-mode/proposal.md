# Proposal

## Why

and-worktree-manage skill 现行结构（能力 1 分析 + 能力 2 收尾）有实质缺陷：能力 2 从"落分支"开始，**没有 commit 步骤**——会话未提交的工作（如 cli/ 实现、change 产物）无法进入 push，违背"防止工作只存在本地 worktree 而丢失"的核心动机（当前 worktree 实测 54 个未提交改动，推送后即丢失）。需要重组为**双模式**：分析（默认，只读）+ 提交代码（含完整收尾），补齐 commit、推送状态分析、冲突解决建议。

## What Changes

- **重组为双模式**（默认分析）：
  - **模式 1｜分析**（只读）：A1 状态 / A2 差异 / A3 冲突预判 / **A4 推送状态（新增）**——当前分支 vs origin 的领先/落后/未跟踪
  - **模式 2｜提交代码**（交互式，含完整收尾）：B1 提交 → B2 落分支 → B3 合并 → B4 推送
- **B1 提交（新增）**：检查未提交改动 → 会话总结生成 commit message → 经确认 → `git add + git commit`
- **冲突处理（改进）**：B3 合并冲突时**停下来**，分析冲突文件、**给出解决建议与具体方案**，展示给用户确认后解决并重试（原为只报告"停止"）
- **B4 推送（并入模式 2）**：push -u origin 建立跟踪 / 已有跟踪则 push
- 模式 3（收尾）**并入模式 2**：不再有独立收尾模式，B1-B4 为完整收尾链

## Capabilities

### New Capabilities

<!-- 无：修改既有 and-worktree-manage 行为契约 -->

### Modified Capabilities

- `and-worktree-manage`: 能力结构从"分析+收尾"重组为"分析（含推送状态）+ 提交代码（含完整收尾链）"；新增 B1 提交未提交工作、A4 推送状态分析；冲突处理从"报告停止"改为"给解决建议待确认"；模式 3 并入模式 2

## Impact

- 修改：`skills/and-worktree-manage/SKILL.md`（重组双模式 + 新增步骤）
- 修改：主 spec `openspec/specs/and-worktree-manage/spec.md`（行为契约更新）
- 不修改：其他 skill、CLI 注册清单（command 仍指向该 skill，行为由 skill 定义）
- 运行时：skill 行为变化，command 触发链路不变
