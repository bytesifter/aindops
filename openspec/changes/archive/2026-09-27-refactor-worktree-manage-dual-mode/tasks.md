# Tasks

## 1. SKILL.md 双模式重组

- [x] 1.1 重写 `skills/and-worktree-manage/SKILL.md`：声明双模式结构（模式 1 分析默认、模式 2 提交代码含完整收尾链）；验证：SKILL.md 含双模式标题与默认分析说明，frontmatter 合法
- [x] 1.2 实现模式 1（分析）：A1 状态 / A2 差异 / A3 冲突预判 / A4 推送状态（`git status -sb` 或 rev-list 对比 origin）；验证：分析输出含 master 差异 + origin 关系（领先/落后/未跟踪）
- [x] 1.3 实现模式 2 步骤 B1（提交）：检查未提交改动 → 会话总结 commit message → 确认 → `git add -A` + `git commit`；无改动则跳过；验证：有/无未提交改动的场景分别核对提交与跳过行为
- [x] 1.4 实现模式 2 步骤 B2-B4（收尾链）：落分支（游离态经确认 switch -c，已有分支跳过）→ 合并 master → 推送远端（`push -u` 建跟踪）；验证：完整链各步骤顺序执行且逐次确认
- [x] 1.5 升级冲突处理：合并冲突时停下来、分析冲突文件、给出解决建议与具体方案、展示待确认，确认后按方案解决并重新合并；验证：制造冲突核对输出含"建议+方案+待确认"

## 2. 验证

- [x] 2.1 端到端双模式验证：模式 1 分析输出含 origin 关系；模式 2 提交到推送完整走通（含游离态落分支路径）；验证：在隔离测试仓库跑通两条模式路径
- [x] 2.2 `openspec validate --all` 通过（spec delta 合法）；验证：validate 全绿
- [x] 2.3 归档本 change 并同步主 spec：`openspec archive` 后确认 `openspec/specs/and-worktree-manage/spec.md` 含新需求且 `openspec validate --all` 通过；验证：主 spec 更新、validate 全绿
