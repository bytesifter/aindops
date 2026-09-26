# Tasks

## 1. skill 骨架

- [x] 1.1 创建 `skills/worktree-manage/` 目录，写入 `SKILL.md`（frontmatter：name=worktree-manage、description 含触发条件与反触发、metadata.requires 声明 git）；验证：文件存在且 frontmatter 可被 opencode 解析（description 不出现"生成/部署"等易误触词汇）
- [x] 1.2 创建 `skills/worktree-manage/references/branch-naming.md`，记录分支名接口契约（当前：AI 会话总结生成候选 → 人确认；未来：从项目根 `AGENTS.md` 定位规范体系抽取分支命名规则）；验证：文件存在，且 SKILL.md 中引用该文件作为分支名规则权威源（不内嵌规则常量）

## 2. 能力 1：差异分析与冲突预判（只读）

- [x] 2.1 在 SKILL.md 定义能力 1 工作流：游离态判定（`git symbolic-ref -q HEAD` 失败即游离）→ 差异清单（`git diff --stat master...HEAD`）→ 冲突预判（`git merge-tree master HEAD`）；验证：在仓库真实 worktree 上手动跑通三个命令并核对输出与 git 状态一致
- [x] 2.2 定义能力 1 输出契约：游离态报告"无可推分支"+ 按当前 HEAD 与 master 的差异结论；分支态报告差异清单 + 合并结论（可安全合并/有冲突/无法合并）；验证：分别在有分支 worktree 与游离态 worktree 上验证输出形态符合契约

## 3. 能力 2：交互式合并主干 + 落分支 + 推送

- [x] 3.1 在 SKILL.md 定义分支名门禁：AI 读当前会话上下文 → 总结生成 kebab-case 候选名 → 展示请求用户确认 → 未确认不执行任何写操作；游离态且未确认时禁止 `git switch -c`；验证：按 SKILL.md 指令模拟会话，确认门禁在写操作前必然停下等待用户答复
- [x] 3.2 定义游离态落分支执行：确认后基于当前 HEAD 执行 `git switch -c <候选名>`；已有分支则跳过创建；验证：在游离态 worktree 上确认后执行 switch，分支锚点等于原 HEAD（`git rev-parse HEAD` 前后一致），未提交改动保留
- [x] 3.3 定义合并执行：确认后 `git merge master`（master → 当前分支），冲突时报告冲突文件清单并停止、不自动解决；验证：制造一次冲突合并，确认输出含冲突文件清单且工作区停在冲突状态
- [x] 3.4 定义推送执行：确认后首次 `git push -u origin <当前分支>` 建立跟踪，已有跟踪则普通 `git push`；验证：在测试分支上推送一次，确认远端出现分支且 `git branch -vv` 显示跟踪关系

## 4. 集成验证

- [x] 4.1 在真实 worktree 端到端验证收尾闭环：游离态 → 会话总结候选名 → 人确认 → switch -c → merge master → push -u origin；验证：全程只作用于当前 worktree，远端出现分支，`git worktree list` 中该 worktree 不再游离
- [x] 4.2 验证单 worktree 作用域限定：执行 skill 全程后确认其他 worktree 的分支与工作区无任何变化；验证：对比执行前后 `git worktree list` 与其他 worktree 的 `git status`
- [x] 4.3 归档本 change 并同步主 spec：`openspec archive` 后确认 `openspec/specs/worktree-manage/spec.md` 存在且 `openspec validate --all` 通过
