# Tasks

> 本 change 只改 `norms/AGENTS-openspec.md` 两处文本，无代码、无测试代码；各任务验证为 grep 自检与规范一致性检查器。按本仓体例，tasks 不含收口/归档任务行。

## 1. §三 归档阶段引注去指派

- [x] 1.1 改写 `norms/AGENTS-openspec.md` §三 归档阶段引注（L46）：删除「原 5 项前置检查中的 4 项 …… 前移至合并门禁（`and-admit` ……）」整段与 `and-admit` 指针，保留机制句「`master 分支`位置约束 + openspec 工具原生 `validate` 作第二道防线」；验证：该行不再含 `and-admit`，且仍含「master」与「validate」

## 2. §六 归档时机去指派

- [x] 2.1 改写 `norms/AGENTS-openspec.md` §六「归档时机」L98：保留「归档动作在 feature 分支合并进 master 之后执行；未合并 → 不归档」，删除 `and-admit`、「合并门禁未过」「集成收口报告」；验证：§六 全文无 `and-admit`，且仍表达「合并后归档 / 未合并不归档」

## 3. 契约级校验

- [x] 3.1 `norms/AGENTS-openspec.md` 全文无上层 skill 点名：`grep -nE "and-admit|and-qualify|and-tidy|and-release" norms/AGENTS-openspec.md` 无命中
- [x] 3.2 规范一致性检查器通过：`python skills/_shared/tests/check_norms.py .` 退出码 0（无 error）
- [x] 3.3 `openspec validate --change decouple-openspec-charter-andops` 通过（`skip_specs` 不建 spec）
