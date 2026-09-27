---
name: and-worktree-manage
version: 0.2.0
description: "worktree 收尾管理：双模式——模式 1 分析（默认，只读：状态/差异/冲突预判/推送状态），模式 2 提交代码（交互式：提交未提交工作、落分支、合并主干、推送远端，冲突时给出解决方案待确认），防止 AI 会话工作只存在本地 worktree 而丢失。当用户要求分析当前 worktree 状态、提交当前 worktree 工作并收尾、或会话结束后要保住 worktree 工作时使用。反触发：跨 worktree 批量操作、worktree 创建（走 opencode 内置）、普通 git 操作不涉及收尾闭环时不用。"
metadata:
  requires:
    bins: [git]
---

# and-worktree-manage worktree 收尾管理

本 skill 对**当前 worktree**（调用时所在工作目录）做收尾管理，**双模式**：模式 1 分析（默认，只读）；模式 2 提交代码（交互式，含完整收尾链）。**只处理当前 worktree**，不跨 worktree 读取、修改或推送。

**本 skill 目录**：即本 `SKILL.md` 所在目录；`references/` 在此目录下。

**分支名与提交信息规则权威源**：`references/branch-naming.md`（接口契约；当前由 AI 会话总结生成候选经人确认，未来从规范体系抽取）。

## 单 worktree 作用域（硬边界）

- **只处理当前 worktree**：当前工作目录即目标 worktree；所有 git 命令在 `$PWD` 下执行，不指定其他 worktree 路径
- **禁止**跨 worktree：不读取、不修改、不推送其他 worktree 的工作区与分支；不执行 `git worktree add/remove`（那是 opencode 内置职责）
- 命令失败或路径指向其他 worktree 时，报错停止，不猜测

## 模式选择

- **默认模式 1 分析**：调用者未指定模式时，执行只读分析
- **模式 2 提交代码**：调用者显式要求提交/收尾时执行（如"提交当前 worktree 工作"）

---

## 模式 1：分析（默认，只读）

> 本模式 SHALL NOT 修改工作区、不创建分支、不执行合并、不提交。

### Step 1.1 状态分析（A1）

运行 `git status -sb`（或组合 `git status` + 分支查询）：
- **游离态判定**：`git symbolic-ref -q HEAD` 失败即游离（detached HEAD），**无当前分支可推**
- **工作区状态**：有未提交改动（dirty）或干净（clean）

### Step 1.2 差异清单（A2）

运行 `git diff --stat master...HEAD`（三点对比，取共同祖先后的差异）：
- 输出为当前 HEAD 相对 master 的增量文件清单（文件级）
- 当前与 master 无差异时输出为空 → 结论"与 master 无差异"

### Step 1.3 冲突预判（A3）

运行 `git merge-tree master HEAD`（无副作用的合并预演，不触碰工作区与 index）：
- 输出含冲突信息（`<<<<<<<` / `CONFLICT`）→ 结论"**有冲突**"，附冲突文件清单
- 输出无冲突信息 → 结论"**可安全合并**"
- 命令自身报错（如分支/引用不存在）→ 结论"**无法合并**"，附原因

### Step 1.4 推送状态（A4）

对比当前分支与远端 origin 的关系：
- 当前分支**无远端跟踪** → 报告"**未跟踪**"（提交后需 `git push -u origin <分支>` 建立跟踪）
- **有跟踪**：用 `git status -sb` 的 `[origin/<分支>]` 括号信息或 `git rev-list --left-right --count origin/<分支>...HEAD` 输出领先/落后（如 `ahead 2, behind 1`）

### Step 1.5 输出契约

```
┌─ worktree 状态 ────────────────────────────────────┐
│ 模式: 分析（只读）                                 │
│ 当前分支: <游离态 | 分支名>                         │
│ 工作区: <干净 | 有未提交改动 N 个文件>              │
│ 与 master 差异: <文件清单 | 无差异>                 │
│ 合并结论: <可安全合并 | 有冲突 | 无法合并>          │
│ 冲突文件: <清单 | ->                              │
│ 与 origin: <领先 N 落后 M | 未跟踪 | 无远端>        │
└────────────────────────────────────────────────────┘
```

- 游离态：报告"**无可推分支**"，差异按当前 HEAD 与 master 对比输出，**不臆断分支名**
- 分支态：报告差异清单 + 合并结论 + origin 关系

---

## 模式 2：提交代码（交互式，含完整收尾链）

> 本模式按顺序执行完整收尾链：**B1 提交 → B2 落分支 → B3 合并 → B4 推送**。每个写操作**必须单独经用户确认**，未确认不执行；确认只覆盖当次操作。

### Step 2.0 会话总结（门禁）

1. **读当前会话上下文**：对话主题、目标、正在做的事
2. 为后续步骤准备：
   - **候选分支名**：kebab-case（如 `add-cache`、`fix-login-bug`），仅在游离态落分支时需要
   - **候选 commit message**：主题化一句话（与分支名同源）
3. **展示请求确认**，例如：
   > "提交信息：`<commit message>`，分支名：`<候选名>`（如需要），执行收尾？"

### Step 2.1 提交未提交工作（B1）

1. 检查工作区：`git status --porcelain`
2. **有未提交改动** → 展示改动清单，用会话总结的 commit message 请求确认，确认后执行：
   ```bash
   git add -A
   git commit -m "<commit message>"
   ```
   报告提交 hash
3. **无未提交改动** → 报告"工作区干净，跳过提交"

### Step 2.2 落分支（B2）

- **游离态**：经用户确认后，基于**当前 HEAD** 执行 `git switch -c <候选分支名>`
  - 锚点即当前游离 HEAD，**不是** master（游离点承载当前 worktree 工作）
- **已有分支**：跳过创建，直接使用现有分支

### Step 2.3 合并主干（B3）

- 用户确认后执行：`git merge master`（master → 当前分支）
- **冲突**：
  1. **停下来**，报告冲突文件清单（`git diff --name-only --diff-filter=U`）
  2. **分析冲突**，给出**解决建议与具体方案**（如保留哪侧、如何手工合并、涉及哪些文件）
  3. **展示待用户确认**，确认后按其方案解决（人工或指定命令），再重新 `git merge master`
  4. **SHALL NOT 自行决定冲突解法**
- **无冲突**：报告合并结果（合并提交 hash）

### Step 2.4 推送远端（B4）

- 用户确认后：
  - 当前分支**无远端跟踪** → `git push -u origin <当前分支>`（建立跟踪）
  - **已有跟踪** → `git push`
- 推送后报告远端分支地址

## 反触发

- 跨 worktree 批量操作（多个 worktree 的状态盘点、批量推送）→ 不在本 skill，不处理
- worktree 创建/删除（`git worktree add/remove`）→ opencode 内置，不处理
- 普通 git 操作（改文件、rebase、cherry-pick 等）不涉及"提交 + 收尾闭环"→ 不触发本 skill

## 交互式确认纪律

- 每个写操作前**必须停下等待用户确认**，不得连续执行写操作
- 用户确认覆盖的只是当次写操作；新的写操作仍需单独确认
- 用户可修改候选分支名 / commit message；以用户最终确认内容为准
- 分析模式（模式 1）为只读，无需确认可直接执行
