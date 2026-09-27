---
name: and-worktree-solidify
version: 0.1.0
description: "worktree 三模式（分析/清理/固化）的固化环节：依赖 and-worktree-analyze 前置盘点，对目标 worktree（默认当前工作目录）执行收尾固化链——提交（确认后 git add -A + commit）→ 落分支（游离态经确认 git switch -c，已有分支跳过）→ 合并 master（预判无冲突默认直接执行，冲突才停下探索）→ 推送远端（确认后），防止 AI 会话工作只存在本地 worktree 而丢失。当用户要求提交当前 worktree 工作、收尾固化、落分支、合并主干并推送时使用。反触发：分析/盘点（走 and-worktree-analyze）、清理/删除（走 and-worktree-cleanup）、worktree 创建（opencode 内置）。"
metadata:
  requires:
    bins: [git, python]
---

# and-worktree-solidify 固化（提交 → 落分支 → 合并 → 推送）

本 skill 是 **worktree 三模式（分析 / 清理 / 固化）的固化环节**：依赖 `and-worktree-analyze` 前置盘点，对**目标 worktree**（默认当前工作目录，可指定 analyze 分类结果中的其他活跃 worktree）执行**收尾固化链**——提交 → 落分支 → 合并 master → 推送，防止 AI 会话工作只存在本地 worktree 而丢失。

**本 skill 目录**：即本 `SKILL.md` 所在目录；共享模块在 `../_shared/`。

**分支名规则权威源**：`references/branch-naming.md`（接口契约；当前由 AI 会话总结生成候选经人确认，未来从规范体系抽取）。
**默认值权威源**：`../_shared/references/`（inventory / classify / gate 契约；不活跃阈值默认 15 天可覆盖）。
**API 契约**：`../_shared/references/inventory-contract.md`（opencode 端点、CLI 回退）。

## 依赖 analyze 前置盘点（硬前置）

- 固化前 SHALL 先加载 `and-worktree-analyze` 完成当前应用全量盘点分类，基于其**对话上下文**中的分类结果确认目标 worktree 归属「活跃可固化」。
- 调用者未先运行 analyze 时，本 skill **先执行盘点步骤**（复用 `../_shared/` 的 inventory → gate → classify 链，口径与 analyze 一致），SHALL NOT 在无盘点结果的情况下直接执行固化。
- analyze 产物不落盘；本 skill 消费同会话内的上下文结果。

## 前置门禁与范围（硬边界）

- **门禁 G1（当前应用）**：只处理当前 projectID 内的 worktree；git 命令天然限定当前仓库。
- **门禁 G2（自保护）**：目标 worktree 不得为其他正在运行的会话的 worktree（自保护由 analyze 门禁排除当前会话保证）。
- **单 worktree 作用域**：只处理调用者指定的目标 worktree（默认当前工作目录），SHALL NOT 触碰其他 worktree。

## 执行步骤（固化链）

### Step 0 前置盘点（依赖 analyze）

调用共享盘点 + 门禁 + 分类链（L1 直接执行命令）：

```bash
python <本skill目录>/../_shared/worktree_inventory.py --project <projectID> --json \
  | python <本skill目录>/../_shared/worktree_gate.py --stdin --session <当前会话ID> \
  | python <本skill目录>/../_shared/worktree_classify.py --stdin [--days <N>]
```

- 从分类结果 `active_solidifiable` 确认目标 worktree（默认当前工作目录）。
- 目标 worktree 为游离态时，后续落分支基于**当前 HEAD** 创建分支。

### Step 1 提交未提交工作（B1，确认后）

1. 检查目标 worktree 工作区：`git status --porcelain`
2. **有未提交改动** → 基于当前会话内容总结生成 commit message（主题化一句话），展示给用户确认，确认后执行：
   ```bash
   git add -A
   git commit -m "<commit message>"
   ```
   报告提交 hash
3. **无未提交改动** → 报告"工作区干净，跳过提交"

### Step 2 落分支（B2，确认后）

- **游离态**：基于当前 HEAD 生成 kebab-case 候选分支名（规则见 `references/branch-naming.md`），展示给用户确认，确认后执行 `git switch -c <候选名>`。
- **已有分支**：跳过创建，直接使用现有分支。

### Step 3 合并主干（B3，默认直接执行）

- **默认直接执行**：先预判 `git merge-tree master HEAD`：
  - **无冲突** → 直接执行 `git merge master` 并报告结果，**无需额外确认**。
  - **有冲突** → 停下，报告冲突文件清单（`git diff --name-only --diff-filter=U`），分析冲突并给出解决建议与具体方案，展示给用户确认，确认后按其方案解决（人工或指定命令），再重新 `git merge master`。
  - **命令报错**（如引用不存在）→ 停下报告"无法合并"及原因，SHALL NOT 直接执行合并。
- **SHALL NOT 自动决定冲突解法**。

### Step 4 推送远端（B4，确认后）

- 当前分支**无远端跟踪** → 经用户确认后 `git push -u origin <当前分支>`（建立跟踪）
- **已有跟踪** → 经用户确认后 `git push`
- 推送后报告远端分支地址

## 反触发

- 分析 / 盘点 / 分类 → `and-worktree-analyze`，不处理
- 清理 / 级联删除 → `and-worktree-cleanup`，不处理
- worktree 创建（`git worktree add`）→ opencode 内置，不处理
- 普通 git 操作（改文件、rebase、cherry-pick 等）不涉及"提交 + 收尾固化"→ 不触发本 skill

## 与 analyze / cleanup 的协作边界

- 本 skill 只做固化（提交/落分支/合并/推送），不做删除（那是 `and-worktree-cleanup`）
- cleanup 发现候选 worktree 脏时会指引调用者先运行本 skill 固化——固化完可再回 cleanup
- 三 skill 共享 `../_shared/` 的盘点 / 分类 / 门禁模块与契约文档

## 交互式确认纪律

- 除「合并默认直接执行」外，每个写操作（提交 / 落分支 / 推送）前**必须停下等待用户确认**，不得连续执行
- 用户可修改候选分支名 / commit message；以用户最终确认内容为准
- 合并冲突解决 SHALL NOT 自行决定，需经用户确认方案后执行
