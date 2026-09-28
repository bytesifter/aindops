# Tasks

## 1. 前置归档

- [ ] 1.1 归档 `restructure-worktree-skills` change（`openspec archive restructure-worktree-skills`），使 `and-worktree-solidify`/`analyze`/`cleanup` 三个能力 spec 进入主 specs、移除旧 `and-worktree-manage`，验证 `openspec list --specs` 含 `and-worktree-solidify` 且不再含 `and-worktree-manage`

## 2. SKILL.md 改写（skills/and-worktree-solidify）

- [x] 2.1 更新 description：固化链描述从「提交（确认后）→ 落分支（经确认）→ 合并（默认）→ 推送（确认后）」改为「无异常不停止、连续执行；仅冲突/报错/失败才停下」，验证 description 不再含"确认后"
- [x] 2.2 改写 Step 1 提交：有未提交改动时自动生成 message 并直接 `git add -A` + `git commit`（不等待确认），报告 hash；无改动报告并跳过；说明可 `git commit --amend` 事后修改，验证步骤不再要求用户确认
- [x] 2.3 改写 Step 2 落分支：游离态自动生成候选名并直接 `git switch -c`（不等待确认），报告分支名；已有分支跳过创建；说明可 `git branch -m` 事后修改，验证不再有"展示给用户确认，确认后执行"措辞
- [x] 2.4 改写 Step 4 推送：无跟踪直接 `git push -u origin <分支>`、有跟踪直接普通 `git push`（不等待确认），报告远端分支地址；推送失败停下报告，验证不再有"经用户确认后"
- [x] 2.5 将 §交互式确认纪律改为 §异常停止纪律：列出四类停止条件（merge-tree 预判冲突 / 合并冲突 / git 命令失败 / 调用者显式中断），删除"除合并默认执行外每个写操作必须停下等待确认"条款，验证该段不再要求逐写确认

## 3. spec 归档同步

- [ ] 3.1 归档本 change 后同步主 spec `and-worktree-solidify/spec.md`：4 个 MODIFIED Requirement（提交未提交工作 / 落分支默认执行 / 推送远端默认执行 / 固化收尾链无异常不停止），验证 `openspec validate --changes --strict` 通过

## 4. 端到端验证

- [x] 4.1 在目标 worktree 实测完整固化链：有未提交改动 + 游离态场景，全程无确认停顿（提交→落分支→合并→推送连续执行），验证单次调用输出含提交 hash、分支名、合并结果、推送结果四项汇总
- [x] 4.2 实测可跳过路径：已有分支的 worktree 固化时落分支被跳过、无改动时提交被跳过，验证跳过步骤在报告中标注且不停止链
- [x] 4.3 实测异常停止：构造合并冲突（或注入 push 失败），验证链在异常点停下并报告失败步骤与原因，不跳过失败继续（合并冲突停止 + 命令失败停止均已实测）
