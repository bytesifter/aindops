---
name: worktree-manage
version: 0.1.0
slash: true
description: "worktree 收尾管理：分析当前 worktree 与 master 差异并预判合并冲突（只读），以及经人确认后合并主干、落分支、推送远端，防止 AI 会话工作只存在本地 worktree 而丢失。当用户要求对当前 worktree 做收尾（分析差异、合并主干、推送分支）、或会话结束后要保住 worktree 工作、或询问当前分支与 master 是否冲突时使用。反触发：跨 worktree 批量操作、worktree 创建（走 opencode 内置）、普通 git 操作不涉及收尾闭环时不用。"
metadata:
  requires:
    bins: [git]
---

# worktree-manage worktree 收尾管理

本 skill 对**当前 worktree**（调用时所在工作目录）做收尾管理，两个能力：能力 1 只读差异分析与冲突预判；能力 2 经人确认后合并主干、落分支、推送远端。**只处理当前 worktree**，不跨 worktree 读取、修改或推送。

**本 skill 目录**：即本 `SKILL.md` 所在目录；`references/` 在此目录下。

**分支名规则权威源**：`references/branch-naming.md`（接口契约；当前由 AI 会话总结生成候选经人确认，未来从规范体系抽取）。

## 单 worktree 作用域（硬边界）

- **只处理当前 worktree**：当前工作目录即目标 worktree；所有 git 命令在 `$PWD` 下执行，不指定其他 worktree 路径
- **禁止**跨 worktree：不读取、不修改、不推送其他 worktree 的工作区与分支；不执行 `git worktree add/remove`（那是 opencode 内置职责）
- 命令失败或路径指向其他 worktree 时，报错停止，不猜测

## 能力 1：差异分析与冲突预判（只读）

### Step 1.1 游离态判定

运行 `git symbolic-ref -q HEAD`：
- **失败（exit 非 0）**：当前 worktree 为游离态（detached HEAD），**无当前分支可推**
- **成功**：输出即为当前分支名（如 `refs/heads/validate-article-source-registry`）

### Step 1.2 差异清单

运行 `git diff --stat master...HEAD`（三点对比，取共同祖先后的差异）：
- 输出为当前 HEAD 相对 master 的增量文件清单（文件级）
- 当前与 master 无差异时输出为空 → 结论"与 master 无差异"

### Step 1.3 冲突预判

运行 `git merge-tree master HEAD`（无副作用的合并预演，不触碰工作区与 index）：
- 输出含冲突信息（`<<<<<<<` / `CONFLICT`）→ 结论"**有冲突**"，附冲突文件清单
- 输出无冲突信息 → 结论"**可安全合并**"
- 命令自身报错（如分支/引用不存在）→ 结论"**无法合并**"，附原因

### Step 1.4 输出契约

```
┌─ worktree 状态 ─────────────────────────────┐
│ 当前分支: <游离态 | 分支名>                  │
│ 与 master 差异: <文件清单 | 无差异>           │
│ 合并结论: <可安全合并 | 有冲突 | 无法合并>    │
│ 冲突文件: <清单 | ->                        │
└─────────────────────────────────────────────┘
```

- 游离态：报告"**无可推分支**"，差异按当前 HEAD 与 master 对比输出，**不臆断分支名**
- 分支态：报告差异清单 + 合并结论

## 能力 2：交互式合并主干 + 落分支 + 推送（经人确认）

> 本能力所有**写操作**（switch/merge/push）都必须先经用户确认，未确认不执行。

### Step 2.0 会话总结生成候选名（门禁）

1. **读当前会话上下文**：对话主题、目标、正在做的事
2. **总结生成 kebab-case 候选分支名**（如 `add-cache`、`fix-login-bug`）；命名规则见 `references/branch-naming.md`
3. **展示请求确认**，例如：
   > "建议分支名：`<候选名>`，从当前 HEAD 创建并执行收尾，确认？"
4. **未确认不执行任何写操作**；游离态且未确认时禁止 `git switch -c`

### Step 2.1 游离态落分支

- 用户确认后，基于**当前 HEAD** 执行：`git switch -c <候选名>`
  - 锚点即当前游离 HEAD，**不是** master（游离点承载当前 worktree 工作，含未提交改动）
- **已有分支**：跳过创建，直接使用现有分支

### Step 2.2 合并主干

- 用户确认后执行：`git merge master`（master → 当前分支）
- **冲突**：报告冲突文件清单并停止，**不自动解决**；用户解决后重新执行
- **无冲突**：报告合并结果（合并提交 hash）

### Step 2.3 推送远端

- 用户确认后：
  - 当前分支**无远端跟踪** → `git push -u origin <当前分支>`（建立跟踪）
  - **已有跟踪** → `git push`
- 推送后报告远端分支地址

## 反触发

- 跨 worktree 批量操作（多个 worktree 的状态盘点、批量推送）→ 不在本 skill，不处理
- worktree 创建/删除（`git worktree add/remove`）→ opencode 内置，不处理
- 普通 git 操作（改文件、commit、rebase）不涉及"收尾闭环"→ 不触发本 skill

## 交互式确认纪律

- 每个写操作前**必须停下等待用户确认**，不得连续执行写操作
- 用户确认覆盖的只是当次写操作；新的写操作仍需单独确认
- 用户可修改候选分支名；以用户最终确认名为准
