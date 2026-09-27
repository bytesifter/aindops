# Tasks

## 1. 规范正文落地（AGENTS-project.md）

- [x] 1.1 在 `norms/AGENTS-project.md` §五「通用开发规范」新增「5.3 分支管理」小节，内容含：采用 GitHub Flow（附官方 Guide 出处，写全名避免与 Git Flow 混淆）、master 唯一长期分支（集成 + 测试、时刻可部署）、`feature/<kebab-case 动词短语>` 唯一开发分支（worktree 承载、合并即回收）、tag `v<主>.<次>.<补>` 发布（semver、事件驱动、人工/CI 执行）、只向前修复、--no-ff 合并；并更新文件尾部「版本」4.1 → 4.2、「最后更新」为 2026-09-27；验证：grep 到「5.3 分支管理」小节且版本号为 4.2
- [x] 1.2 确认新增小节正文只写规则、不写实现——不含任何 skill 名（and-stale-cleanup / worktree-manage），分支回收仅表述为「合并即回收」；验证：grep 新增小节内无 skill 名出现

## 2. skill 引用指针更新

- [x] 2.1 更新 `skills/and-worktree-manage/references/branch-naming.md`：「未来：从规范体系抽取（预留）」段改为「规范已就绪：经项目根 AGENTS.md 定位 AGENTS-project.md §5.3，抽取分支命名规则」，保留「候选名仍经用户确认」门禁；验证：文件不再含「未来应落 AGENTS-*.md」待办表述，且明确指向 §5.3

## 3. 验证与归档

- [x] 3.1 验证 `AGENTS.md` §二 路由表无需变更（无新增规范文件，分支管理并入既有 AGENTS-project.md）；验证：§二 程序项目层表与 `norms/` 实际文件清单一致
- [x] 3.2 运行 `openspec validate --all` 通过；验证：validate 全绿（skip_specs 不建 spec）
- [x] 3.3 归档本 change：`openspec archive` 后再次 `openspec validate --all` 通过；验证：validate 全绿
