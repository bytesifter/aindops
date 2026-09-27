# Tasks

## 1. AGENTS.md §六 家族化重构

- [x] 1.1 §六 开头新增「四家族概览」表（单一权威 / 内容纪律 / 表述规范 / 流程边界）+ 约束句「新增元规则必须先归族，不新增孤立条目」，并为 9 条现有规则各自行内括注所属家族；验证：§六 含四家族概览表，§六.1-§六.9 均含家族括注且编号顺序不变
- [x] 1.2 新增 §六.10「引用化原则」（单一权威族）：[禁止]复述开源 / 官方标准正文，须引用权威源（附链接）+ 只收团队增量；工具已强制的规则不写进规范；验证：§六 含「引用化原则」条款，位于 §六.9 之后
- [x] 1.3 §六.4「引用格式」补一句：文件内小节引用用 `§x.y` 锚点；验证：§六.4 含文件内小节引用格式句
- [x] 1.4 更新 `AGENTS.md` 尾部版本 4.0 → 4.1、「最后更新」为 2026-09-27；验证：尾部版本字段为 4.1

## 2. and-norm-audit 审计增强（audit-dimensions ③）

- [x] 2.1 `skills/and-norm-audit/references/audit-dimensions.md` ③「边界与重复」增加检查项「规范正文是否以复述形式承载开源 / 官方标准已有内容」→ 判定引 `AGENTS.md` §六.10；验证：③ 含 §六.10 引用，且与 `openspec/changes/add-referencing-family-audit/specs/and-norm-audit/spec.md` 的 ③ 口径一致

## 3. 验证与归档

- [x] 3.1 验证 §六 编号 1-9 无改动、引用面零破坏：`openspec/specs/and-norm-audit/spec.md` 主 spec 的 §六.2-§六.9 枚举、`audit-dimensions.md` 锚点、`branch-naming.md` 的 §六.8 引用均仍有效；验证：grep 上述锚点全部命中
- [x] 3.2 运行 `openspec validate --all` 通过；验证：validate 全绿（含 add-referencing-family-audit 的 spec delta）
- [x] 3.3 归档本 change（含 spec delta 合并入主 spec）后再次 `openspec validate --all` 通过；验证：主 spec `and-norm-audit` 的 ③ 含「§六.10」且 validate 全绿
