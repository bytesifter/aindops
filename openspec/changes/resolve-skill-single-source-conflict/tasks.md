# Tasks

## 1. 解决 unmerged 冲突

- [x] 1.1 删除 `.opencode/skills/and-worktree-governance/SKILL.md`（`git rm`，解决 UU both modified）。验证：`git diff --name-only --diff-filter=U` 不再含该文件
- [x] 1.2 删除 `.opencode/skills/and-worktree-governance/references/norm-extraction.md`（`git rm`，确认 UD deleted by them）。验证：`git diff --name-only --diff-filter=U` 不再含该文件
- [x] 1.3 保留本分支指针化 spec：`git checkout --ours -- openspec/specs/and-worktree-governance/spec.md`（解决 UU）。验证：该文件仅含「行为标准权威指针」需求，无 17 条行为正文；`git diff --name-only --diff-filter=U` 不再含该文件

## 2. 删除复活残留（master merge 带回过已删文件）

- [x] 2.1 删除 `.opencode/skills/and-worktree-governance/references/report-template.md`（`git rm`，8c3c37f 已删又被 17f7531 复活）。验证：文件从工作区移除，`git status` 显示 D
- [x] 2.2 删除 `.opencode/skills/and-norm-audit/references/audit-dimensions.md`（`git rm`，and-norm-audit 复活残留）。验证：文件从工作区移除，`git status` 显示 D

## 3. 清理 .opencode/skills/_shared（保留 openspec-* 依赖）

- [x] 3.1 删除 `.opencode/skills/_shared/worktree_gate.py`、`worktree_classify.py`、`worktree_inventory.py`（`git rm`，仅 and-* 引用）。验证：三文件从工作区移除；`worktree_ops_gate.py`、`skill_cache.py` 仍存在
- [x] 3.2 删除 `.opencode/skills/_shared/references/` 目录（`git rm -r`，inventory/gate/classify 契约仅 and-* 引用）。验证：目录移除，`_shared` 下保留 worktree_ops_gate.py / skill_cache.py / tests

## 4. 修订关联 change 规划产物

- [x] 4.1 修订 `openspec/changes/consolidate-governance-standard-into-skill/tasks.md`：任务 5.1 由「同步 .opencode/skills 副本」改为「删除 .opencode/skills 副本（跟随 master 单一来源化）」，并在 5.2 验证中注明 `.opencode/skills/` 不再承载 and-*。验证：tasks.md 任务 5.1 文本为删除方向，5.2 验证项与单一来源化一致

## 5. 集成验证与 merge 收口

- [x] 5.1 全仓 grep 验证：`.opencode/skills/` 下无 and-*（and-worktree-governance / and-norm-audit）路径引用残留，`skills/_shared/` 与 `.opencode/skills/_shared/` 保留文件一致。验证：grep 零命中，fc 对比两处 _shared 保留文件无差异
- [x] 5.2 确认 `git diff --name-only --diff-filter=U` 为空（全部冲突已解决），`git status` 无未合并路径。验证：无 UU/UD 标记
- [x] 5.3 提交 merge：`git add -A` + `git commit -m "merge master: 单一来源化删除 and-* 副本，保留治理标准指针化 spec"`。验证：`git log -1` 显示 merge 提交，工作区干净无未合并路径
- [x] 5.4 额外处理（实现中发现）：删除 `.opencode/skills/and-worktree-governance/references/governance-standards.md` 副本残留（本分支同步副本时新增，不在 master 删除清单，按单一来源化收尾），提交修正 `829cf84`。验证：`.opencode/skills/` 无 and-* 目录，工作区干净
