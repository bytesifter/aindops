## Why

B1 把「层归属」收敛到单一权威后，第二类残留问题暴露：**同一规则被抄成多份，且指针会反向指、指到不可达文件**。具体：

- `AGENTS-openspec.md` 与 `AGENTS-project.md §6` 逐字重复 TDD 表与归档一致性检查（`openspec.md:5` 嘴上说「详见 §6.1」，下面仍抄整表）
- `AGENTS-language.md`（横切层）把文档/注释语言细则外派给程序项目层的 `docs.md`/`comments.md` → 配置/文档项目读到「不加载」的文件（死引用），且与 `docs.md:88`/`comments.md:37` 形成循环引用
- 同主题双写：`docs.md §1.5`≈`language §三`（还打架：`[参考]建议` vs `应`）、`docs.md §1.7`≈`project.md §6.3`、`project.md §5.1`≈`language §3.3`、`project.md §5.2`≈`notebook §三`
- 死指针：`python.md:202` 指向 `./AGENTS-openspec.md §二`（应指 `project.md §6.2`）
- 无锚点引用：`comments.md:126/127` 写「§文档注释」而非 `§3.10`/`§4.8`
- 过时清单：`openspec.md §四` skill 表列了 3 个不存在的 skill，漏 `sync-specs`/`update-change`

改一处忘一处必然漂移，需一次性收敛为「**每主题单一权威 + 单向可达引用**」。

## What Changes

- 强化治理元规则：新增**主题单一权威**（同一主题规则仅一处权威文本，其余仅指针）；**引用格式**扩展为**单向且可达**（权威不反向指下层，禁止死引用与循环引用）。
- 去重：`AGENTS-openspec.md` 的 TDD/归档一致性/上游规则 → 只留 skill 阶段钩子 + 指针（权威在 `AGENTS-project.md §6`）。
- 修死引用/循环：`AGENTS-language.md:54/:58` 删除外派 `docs.md`/`comments.md` 的指针，语言规则归 `language.md` 自身；保留 `docs.md`/`comments.md` → `language.md` 的单向指针。
- 去双写：`docs.md §1.5` 语言部分仅留指针；`docs.md §1.7` 流程部分指针到 `project.md §6.3`；`project.md §5.1` 语言部分指针到 `language.md`；`notebook §三` 存放规则指针到 `project.md §5.2`。
- 修正引用：`python.md:202` 改指 `./AGENTS-project.md §6.2`；`comments.md:126/127` 补锚点 `§3.10`/`§4.8`；`openspec.md §四` skill 表更正为实装集合。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
- `norm-layer-model`: 新增「主题单一权威」要求；将「引用格式」扩展为「引用单向且可达（禁死引用、禁循环）」。

## Impact

- 修改规范文件：`AGENTS-openspec.md`、`AGENTS-project.md`、`AGENTS-language.md`、`AGENTS-docs.md`、`AGENTS-comments.md`、`AGENTS-notebook.md`、`AGENTS-python.md`
- 修改主 spec：`norm-layer-model`（新增 1 条、修改 1 条）
- 明确不含：父子规范边界与 `articles/` 三方结构（B3）、语言栈内容硬错（B4）、全量空格/模态替换（B5）
- 不修改任何代码
