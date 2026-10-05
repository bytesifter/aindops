# Tasks

> 本 change 的交付物：`and-integrate` 收口的顺序收敛（单发布点 / 退役硬门控② / 锚点降级采样定死），含共享判定引擎 `worktree_classify.py` 与其单测。proposal / design 是过程契约，不是交付物本身。
> 实现走后续 `/opsx-apply`；本 change 为 skill 行为标准变更（`skip_specs: true`），不改 `norms/`，不改 `and-verify` / `and-local-governance`。

## 1. 判定引擎：master 提交判定收敛（`_shared/worktree_classify.py`）

- [x] 1.1 改 master worktree 分支判定：工作区脏 → `disposal=solidify` + `master_commit=true`，删除 `has_in_progress_change` 前置与 `master_commit_anchor` 门控，`reason` 更新为「master 工作区脏，收口提交（归档产物 / 历史滞留）」。验证：新增单测「脏 master + 存在 in-progress change → `master_commit=true`」通过
- [x] 1.2 补/改单测 `skills/_shared/tests/test_worktree_classify.py`：覆盖（a）脏 master 有 in-progress → `master_commit=true`；（b）干净 master → 不自保护提交（`master_commit=false`）；（c）branch 级 `change in-progress` 门控不变（既有用例仍过）。验证：`python -m pytest skills/_shared/tests/test_worktree_classify.py` 全绿
- [x] 1.3 同步 `skills/_shared/references/classify-contract.md`：`solidify` 行、master 判定说明、版本记录，去掉「无 in-progress / complete 锚点」门控表述，改为「脏即收口提交」。验证：grep 该文件无「无 in-progress change」硬门控残留

## 2. `and-integrate` 流程与标准

- [x] 2.1 改 `skills/and-integrate/SKILL.md` Step 2：合并只做本地 `git merge feature/<分支> --no-ff --no-edit`，删除其后的 `git push origin master`。验证：Step 2 代码块内无 `push`
- [x] 2.2 改 SKILL Step 4 为「收口提交与发布」：`git add -A` → 若脏则 `commit`（message 锚定本轮处理对象，无则记「历史滞留收口」）→ **若 HEAD 领先 `origin/master` 则 `push`**；退役三条件表述。验证：Step 4 含「领先即 push」且无「无 in-progress change」三条件
- [x] 2.3 改 SKILL 硬边界「M 链门控」条与 description 的 ⑤ 措辞，与新判定一致。验证：grep `SKILL.md` 无「无 in-progress change」残留
- [x] 2.4 重写 `skills/and-integrate/references/integration-standards.md` §六：提交由「脏」决定、发布由「领先」决定、锚点降为提交信息锚点（来源=本轮处理对象，[禁止] 读 post-archive `openspec list`）、②③退役。验证：§六 含新判据且无三条件残留
- [x] 2.5 同步 `skills/and-integrate/references/report-template.md` 的对应表述（收口判定口径）。验证：grep 该文件无三条件残留

## 3. 生成物与收口验证

- [x] 3.1 执行 `and update --repo <本仓 worktree>` 重生成 `.opencode/skills/`（源仓库场景）；验证：源与生成物对应文件 MD5 逐一致
- [x] 3.2 全仓复核：`skills/` 下无「无 in-progress change」硬门控残留（branch 级「in-progress 分支保留 / 不 pending_merge」表述除外）；`openspec validate fix-integrate-closeout-order` 通过。验证：grep 结果与 validate 输出
