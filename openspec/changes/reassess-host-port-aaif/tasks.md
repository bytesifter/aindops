# Tasks

## 1. host 端口分类（D-30 ①）

- [x] 1.1 实现：`compatibility.md` §3.2 区分 adapter 宿主（`.opencode` / `.dsh`）与原生加载宿主（Claude Code / Codex 等）；原生宿主只装规范指针 + 声明面
- [x] 1.2 实现：`compatibility.md` §4 兼容矩阵「宿主」行同步（原生加载 + 其他 adapter；已裁定不造 adapter）

## 2. frontmatter 与外部锚（D-30 ②③）

- [x] 2.1 实现：`AGENTS-skill.md` §一 标准事实更新（2025-10 发布 / 2026-10-22 捐入 AAIF）与规范链接改 `agentskills.io/specification`
- [x] 2.2 实现：同节增 frontmatter 兼容裁决（顶层 `version` 扩展字段；宿主拒收 → 迁 `metadata.version` + 同步 checker）

## 3. 页脚与回归

- [x] 3.1 实现：两文件页脚刷新（版本 / 最后更新）
- [x] 3.2 回归：`check_norms.py .` 0 error / 12 warning（未新增）；`check_docs.py .` OK
- [x] 3.3 文档影响分析：改动在 `docs/architecture/` 与 `norms/core/AGENTS-skill.md`；无 CLI / skill / 部署实现改动
