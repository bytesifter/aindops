---
name: and-worktree-solidify
version: 0.1.0
description: "worktree 三模式（分析/清理/固化）的固化环节：依赖 and-worktree-analyze 前置盘点，对目标 worktree（默认当前工作目录）执行收尾固化链——提交（有改动自动提交）→ 落分支（游离态自动落分支，已有分支跳过）→ 合并 master（预判无冲突默认直接执行）→ 推送远端（默认执行）——全程无异常不停止、连续执行，仅冲突/报错/失败才停下，防止 AI 会话工作只存在本地 worktree 而丢失。当用户要求提交当前 worktree 工作、收尾固化、落分支、合并主干并推送时使用。反触发：分析/盘点（走 and-worktree-analyze）、清理/删除（走 and-worktree-cleanup）、worktree 创建（opencode 内置）。"
metadata:
  requires:
    bins: [git, python]
---

# and-worktree-solidify 固化（提交 → 落分支 → 合并 → 推送）

本 skill 是 **worktree 三模式（分析 / 清理 / 固化）的固化环节**：依赖 `and-worktree-analyze` 前置盘点，对**目标 worktree**（默认当前工作目录，可指定 analyze 分类结果中的其他活跃 worktree）执行**收尾固化链**——提交 → 落分支 → 合并 master → 推送，防止 AI 会话工作只存在本地 worktree 而丢失。

**本 skill 目录**：即本 `SKILL.md` 所在目录；共享模块在 `../_shared/`。

**分支名规则权威源**：`references/branch-naming.md`（接口契约；当前由 AI 会话总结自动生成候选并直接执行，事后可 `git branch -m` 修改，未来从规范体系抽取）。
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

### Step 1 提交未提交工作（B1，默认执行）

1. 检查目标 worktree 工作区：`git status --porcelain`
2. **有未提交改动** → 基于当前会话内容总结生成 commit message（主题化一句话），**直接执行**（不等待确认）：
   ```bash
   git add -A
   git commit -m "<commit message>"
   ```
   报告提交 hash。commit message 执行后展示给用户，不满意可 `git commit --amend` 事后修改。
3. **无未提交改动** → 报告"工作区干净，跳过提交"（条件性跳过，非停止）

### Step 2 落分支（B2，默认执行）

- **游离态**：基于当前 HEAD 生成 kebab-case 候选分支名（规则见 `references/branch-naming.md`），**直接执行** `git switch -c <候选名>`（不等待确认），报告分支名。分支名执行后展示给用户，不满意可 `git branch -m` 事后修改。
- **已有分支**：跳过创建，直接使用现有分支（条件性跳过，非停止）。

### Step 3 合并主干（B3，默认直接执行）

- **默认直接执行**：先预判 `git merge-tree master HEAD`：
  - **无冲突** → 直接执行 `git merge master` 并报告结果，**无需额外确认**。
  - **有冲突** → 停下，报告冲突文件清单（`git diff --name-only --diff-filter=U`），分析冲突并给出解决建议与具体方案，展示给用户确认，确认后按其方案解决（人工或指定命令），再重新 `git merge master`。
  - **命令报错**（如引用不存在）→ 停下报告"无法合并"及原因，SHALL NOT 直接执行合并。
- **SHALL NOT 自动决定冲突解法**。

### Step 4 推送远端（B4，默认执行）

- 当前分支**无远端跟踪** → **直接执行** `git push -u origin <当前分支>`（建立跟踪），不等待确认
- **已有跟踪** → **直接执行**普通 `git push`，不等待确认
- 推送后报告远端分支地址
- **推送失败**（如远端拒绝、网络错误）→ 停下，报告失败原因，SHALL NOT 静默忽略

## 反触发

- 分析 / 盘点 / 分类 → `and-worktree-analyze`，不处理
- 清理 / 级联删除 → `and-worktree-cleanup`，不处理
- worktree 创建（`git worktree add`）→ opencode 内置，不处理
- 普通 git 操作（改文件、rebase、cherry-pick 等）不涉及"提交 + 收尾固化"→ 不触发本 skill

## 与 analyze / cleanup 的协作边界

- 本 skill 只做固化（提交/落分支/合并/推送），不做删除（那是 `and-worktree-cleanup`）
- cleanup 发现候选 worktree 脏时会指引调用者先运行本 skill 固化——固化完可再回 cleanup
- 三 skill 共享 `../_shared/` 的盘点 / 分类 / 门禁模块与契约文档

## 异常停止纪律（无异常不停止）

固化链四步（提交 → 落分支 → 合并 → 推送）在**无异常时连续执行、不停顿**，不设逐写确认门禁。仅在以下情形停下：

- **merge-tree 预判冲突**：`git merge-tree master HEAD` 检测到冲突 → 停下，进入冲突探索流程
- **合并产生冲突**：`git merge master` 冲突 → 停下，报告冲突文件清单（`git diff --name-only --diff-filter=U`），分析冲突并给出解决建议与方案，经用户确认后按其方案解决并重新合并，SHALL NOT 自动决定冲突解法
- **git 命令失败**：commit / merge / push 任一命令报错 → 停下，报告失败步骤与原因，SHALL NOT 跳过失败步骤继续
- **调用者显式中断**：用户要求停止 → 停下，报告已完成的链步骤

停止后 SHALL 汇总报告：已完成步骤、异常原因、下一步建议。除异常停止外，本 skill SHALL NOT 因等待用户确认而停顿。
