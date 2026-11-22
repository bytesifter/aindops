# 迭代：docs-restructure（环三部分 / docs 收敛 / 产品理念）

## 范围

- 三个 change 同一分支：`adopt-ring-three-parts`（模型三部分与判据层）、`converge-docs-taxonomy`（docs 类型 / 落点 / 契约迁移 / 根 README）、`add-product-philosophy`（产品理念文档 / 标题 / CLI 身份）。
- 改动面：`docs/architecture/system-model.md`、`docs/reference/skill-map.md`、`docs/reference/loops.md`、`docs/charter.md`、`docs/README.md`、根 `README.md`、`docs/architecture/README.md`、`docs/reference/contracts/`（迁移 9 文件）、`docs/technical/<topic>/`（迁移 5 文件）、`docs/concepts/product-philosophy/`（新增）、`norms/AGENTS-docs.md`、`cli/package.json` / `cli/README.md` 文案。

## 说明

- 内容面声明 `mixed`：命中 design 面（docs 结构 / 文档体系）与 norm 面（`norms/AGENTS-docs.md` 变更）；code 面无独立审计面。
- 形态未声明纯文档：本轮 diff 触及 `norms/`、`cli/` 与 `openspec/`，不满足纯文档白名单，三件套照旧（从严口径）。
- 证据寻址落本目录 `test-reports/`；目标机 101（`.dsh/machines/active`）。

**批次**：2026.11.22
**change 清单**：adopt-ring-three-parts, converge-docs-taxonomy, add-product-philosophy
**内容面**：mixed
**分支**：feature/docs-restructure

**最后更新**：2026-11-22
**版本**：0.1
