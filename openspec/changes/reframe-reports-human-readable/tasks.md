# Tasks

## 1. 治理报告模板重构（governance-report.md）

- [x] 1.1 重构 `skills/_shared/templates/governance-report.md` 为人读层 + 契约层双面结构：人读层＝要点（结论先行）/ 总览（**会话为锚**，列为 `worktree | branch | changes | 状态 | 处置`）/ 残区（无会话对象）/ 图例；契约层＝新增稳定小节 `## 候选对象（未合并）`（汇总未合并 master 的 worktree/branch/session + 类型 + change + 原因）。验证：模板含上述小节，且标题 `worktree 环境治理报告` 与「环境看管规范版本」行仍在。
- [x] 1.2 在模板「填写规则」注明新语义：会话锚（master N:1 → 多行共享 `worktree=master`，可折叠为 `master 会话 ×N` 摘要）、短把手（`M`=master、`W#`=迭代 worktree）与「图例随每份报告自带」。验证：填写规则含这三项。
- [x] 1.3 保留既有约定：分两次写（总览先落、结果补落）、落点 `dev-notes/governance/<YYYYmmdd-HHMMSS>.md`、报告独立于被删会话存在。验证：模板仍声明这三点。

## 2. 集成与测试报告模板

- [x] 2.1 重构 `skills/_shared/templates/integration-report.md` 人读层（要点节 + 收窄表格），保留既有动作小节（合并门禁与合并 / 变更归档 / 收口提交与发布 / 集成验证结果 / 未合并 / 异常）。验证：结构含要点节且各动作小节齐全。
- [x] 2.2 `skills/_shared/templates/test-report.md` 保持结构、仅对齐头部风格；`失败：<数字>` 与 `未执行` 标记**逐字不动**。验证：模板中该字段格式与现状一致，且 `python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿。

## 3. 契约同步（references）

- [x] 3.1 同步 `skills/and-discard/references/discard-standards.md` §二/§三/§六：候选来源由「读 保留/待合并/异常 散文节」改为「读稳定小节 `## 候选对象（未合并）`」；保留报告定位（标题/版本行）与「报告＝菜单」口径。验证：§三 不再要求按旧散文节名取候选，且指向稳定小节。
- [x] 3.2 同步 `skills/and-tidy/references/governance-standards.md` §八 与 `skills/and-admit/references/integration-standards.md` §八 的结构指针（仍以模板为唯一权威），并使报告要求与模板小节一致。验证：两文件无旧列名/旧节名残留、均指向模板。

## 4. 副本刷新与整体验证

- [x] 4.1 经 `and update` 刷新分发副本 `.opencode/skills/**`，并跑 `python skills/_shared/tests/check_skill_copy_sync.py`，验证 0 处不一致。
- [x] 4.2 整体自测：全仓 grep 确认三份模板与相关 references 无旧列名（如 `会话(活跃/闲置)`）残留、契约字段（`失败：<数字>`、`候选对象`）在位；`python -m pytest skills/_shared/tests -q` 全绿。验证：两项检查均通过。
