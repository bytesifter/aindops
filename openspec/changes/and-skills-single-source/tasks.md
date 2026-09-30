# Tasks

## 1. 删除前准备与证据固化

- [x] 1.1 生成 `.opencode/skills/and-*`（6 目录）与 `_shared` 待删文件（worktree_gate.py / worktree_classify.py / worktree_inventory.py / references/）的哈希清单，写入提交信息；验证：`Get-FileHash` 输出清单完整记录 6 目录 + 4 项待删对象
- [x] 1.2 复核保留清单 `.opencode/skills/_shared/{worktree_ops_gate.py,skill_cache.py}` 与 `skills/_shared/` 对应文件哈希一致（SAME）；验证：逐文件 MD5 对比输出为 SAME

## 2. 删除僵尸副本

- [x] 2.1 `git rm -r` 删除 `.opencode/skills/` 下 and-* 6 个目录（and-design-system-audit / and-implementation-audit / and-norm-audit / and-openspec-upstream-audit / and-validate-article / and-worktree-governance）；验证：`git status --short` 显示 6 目录整体删除且不含误删文件
- [x] 2.2 `git rm` 删除 `.opencode/skills/_shared/` 下 worktree_gate.py / worktree_classify.py / worktree_inventory.py 及整个 references/ 目录；验证：`git status --short` 显示 4 项删除，且 worktree_ops_gate.py / skill_cache.py 未被删除

## 3. 删除后验证与收口

- [x] 3.1 验证 `skills/` 侧 and-* 权威副本完整：6 个 skill 目录 + `_shared` 5 脚本 + `references/` 3 契约全部存在且被 git 跟踪；验证：`git ls-files skills/` 与目录实列核对无缺
- [x] 3.2 验证 `.opencode/skills/` 目录仅剩 openspec-* 官方 skill 与 `_shared` 保留的 2 个脚本；验证：目录列举无 and-* 条目、`_shared` 下无 references 目录
- [x] 3.3 全库 grep 确认无残留引用已删路径（`.opencode/skills` 下对 worktree_gate / worktree_classify / worktree_inventory / `_shared/references` 的引用）；验证：grep 零命中
- [x] 3.4 单次提交删除（commit message 引用 1.1 的哈希清单与 design.md D1 保留依据）；验证：`git log -1` 显示提交、`git status --short` 工作区干净
