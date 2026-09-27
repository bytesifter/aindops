# Tasks

## 1. skill 目录重命名

- [x] 1.1 `git mv skills/audit-norms skills/and-norm-audit` 并改 SKILL.md frontmatter `name: and-norm-audit`；验证：目录与 name 一致，git 识别为 rename
- [x] 1.2 `git mv skills/audit-design-system skills/and-design-system-audit` 并改 name；验证：同上
- [x] 1.3 `git mv skills/audit-implementation skills/and-implementation-audit` 并改 name；验证：同上
- [x] 1.4 `git mv skills/audit-openspec skills/and-openspec-upstream-audit` 并改 name；验证：同上
- [x] 1.5 `git mv skills/validate-article skills/and-validate-article` 并改 name；验证：同上
- [x] 1.6 `git mv skills/worktree-manage skills/and-worktree-manage` 并改 name；验证：同上

## 1A. SKILL.md 内部旧名引用同步

- [x] 1A.1 同步 `skills/and-norm-audit/SKILL.md` 内部旧名：标题 `# audit-norms`→`# and-norm-audit`；description 与正文中的 `audit-design-system`→`and-design-system-audit`、`audit-implementation`→`and-implementation-audit`、`audit-openspec`→`and-openspec-upstream-audit`、`validate-article`→`and-validate-article`；验证：grep 该文件无旧 skill 名残留
- [x] 1A.2 同步 `skills/and-design-system-audit/SKILL.md` 内部旧名：标题、description、正文中的 `audit-*` 与 `validate-article` 引用改为新名；验证：grep 无旧名残留
- [x] 1A.3 同步 `skills/and-implementation-audit/SKILL.md` 内部旧名：标题、description、正文中的 `audit-*` 与 `validate-article` 引用改为新名；验证：grep 无旧名残留
- [x] 1A.4 同步 `skills/and-openspec-upstream-audit/SKILL.md` 内部旧名：标题、description、正文中的 `audit-design-system` 与 `validate-article` 引用改为新名；验证：grep 无旧名残留
- [x] 1A.5 同步 `skills/and-validate-article/SKILL.md` 内部旧名：标题 `# validate-article`→`# and-validate-article`；缓存路径 `skill-cache/validate-article/`→`skill-cache/and-validate-article/`；验证：grep 无旧名残留（分支示例 `validate-article-source-registry` 保留）
- [x] 1A.6 同步 `skills/and-worktree-manage/SKILL.md` 内部旧名：标题 `# worktree-manage`→`# and-worktree-manage`；验证：grep 无旧 skill 名残留（分支示例 `validate-article-source-registry` 保留）

## 2. spec 目录重命名（内容不变）

- [x] 2.1 `git mv openspec/specs/norm-audit openspec/specs/and-norm-audit`；验证：spec 内容字节不变，目录新名
- [x] 2.2 `git mv openspec/specs/design-system-audit openspec/specs/and-design-system-audit`；验证：同上
- [x] 2.3 `git mv openspec/specs/implementation-audit openspec/specs/and-implementation-audit`；验证：同上
- [x] 2.4 `git mv openspec/specs/openspec-upstream-audit openspec/specs/and-openspec-upstream-audit`；验证：同上
- [x] 2.5 `git mv openspec/specs/validate-article openspec/specs/and-validate-article`；验证：同上
- [x] 2.6 `git mv openspec/specs/worktree-manage openspec/specs/and-worktree-manage`；验证：同上

## 3. 联动与验证

- [x] 3.1 全文扫描确认 6 个 SKILL.md 的 name 与目录一致、SKILL.md 内部无旧 skill 名残留（标题/description/正文/缓存路径）、spec 需求文本未变；验证：grep `^name:` 六项均 `and-*`，grep 六个 SKILL.md 无旧 skill 名（除保留的分支示例），spec 内容 diff 为空（仅路径变）
- [x] 3.2 `openspec validate --all` 通过（spec 目录改名后合法）；验证：validate 全绿
- [x] 3.3 更新 `andops-cli` skill 注册清单为新名（若该 change 已 apply）；验证：注册清单六项为 `and-*`，`and update` 重建 command 后 `/and-<新名>` 可触发 — 条件未满足跳过：`add-andops-cli` 尚未 apply（无 `cli/` 目录、无注册清单），待该 change 实现时按本映射表同步新名
- [x] 3.4 归档本 change：`openspec archive` 后 `openspec validate --all` 通过；验证：validate 全绿（skip_specs 不建 spec）
