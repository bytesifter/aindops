# Tasks

## 1. 守卫测试（先红）

- [x] 1.1 编写测试 `skills/_shared/tests/test_audit_conformance_cells.py`：① 迁移完整性——AGENTS-audit.md 三维度行表中既有 29 格编号（N1–N8 / D1–D3 / I1–I4 / U1–U3 / C1–C11 / BC1）恰出现一次，无遗漏无重号；② 口径一致——SKILL.md 点名清单与 §3.1 维度闭集（树模型 / 符合性 / 规范体系自洽）一致；③ 引擎存在——机械行引擎列引用的脚本文件在仓内存在。验证：`python -m pytest skills/_shared/tests/test_audit_conformance_cells.py -q` 首跑红（三维度未立法）

## 2. AGENTS-audit.md 三维度重构

- [x] 2.1 实现代码（规范立法）：AGENTS-audit.md——§一 对象模型补「要求面」（norms 作为义务来源）与规范基址两形态（自查 / 指针，design D4）；§二 判定词汇补符合性三态（design D5）；§三 从五组重排为三维度行表（29 格编号全保迁位 + X1–X7 首批注册行，行结构含条款锚 / 适用形态字段，design D1/D2/D6）；§3.1 组闭集 → 维度闭集 + 点名口径（design D7）；§五 补「已沉淀 checker = 审计机械层引擎池」声明；元数据 bump 1.2 → 2.0（BREAKING 注记）。验证：`check_norms.py .` rc=0；任务 1.1 断言①③转绿

## 3. 判定面与 skill 接线

- [x] 3.1 实现代码：`skills/aind-project-audit/references/conformance-face.md`（维度②跨对象义务簇 X1–X7 判定细则：依据 / 检查项 / 判定，形态对齐既有 face；含三态映射、基址两形态取数差异、checker 适用性判定）。验证：文件落地且被 AGENTS-audit.md 维度②行表引用（锚可达）
- [x] 3.2 实现代码：四个既有 face 归属注释更新——`norm-face.md` → 维度③、`docs-face.md` / `code-face.md` / `change-face.md` → 维度②（判定口径原文不动）；`audit-run-standards.md` §一 选格口径改三维度点名 + 维度②对象域子点名；SKILL.md scope 行同步。验证：任务 1.1 断言②转绿；`check_norms.py .` / `check_skill_contracts.py` rc=0
- [x] 3.3 装配副本同步：`skills/aind-project-audit/**`、`skills/_shared/tests/` 新测试文件经 `skills/_shared/tests/local_copy_sync.py` 同步至 `.dsh/skills/`。验证：`check_skill_copy_sync.py` rc=0；`check_core_snapshot.py` rc=0

## 4. 文档映射与全量回归

- [x] 4.1 文档影响核对：`docs/reference/skill-map.md` 的 aind-project-audit 行描述如涉组名 / 维度则同步；变更-文档映射（`AGENTS-docs-flow.md` §二）核对无漏项。验证：核对结论留痕（同步或免改各记一行 + 依据）
- [x] 4.2 全量回归：`python -m pytest skills/_shared/tests -q` 全绿；`check_norms.py .` / `check_skill_contracts.py` / `check_docs.py` rc=0。验证：各命令退出码 0

## Workflow follow-up

- 按 AINDops 收口链执行准出（aind-feature-qualify）与准入收口（aind-feature-admit）；本 tasks 不承载收口指派。
