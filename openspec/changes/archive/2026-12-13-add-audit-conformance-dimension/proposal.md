# Proposal：add-audit-conformance-dimension

## Why

审计能力 v1.2 的机械主力是树模型系（`tree_view.py` 词族），「项目实现符合 norms」缺位只是表象，根因在模型层：2026.12.11 四家合规审计保真迁移时**按对象类立组**（规范面 / 文档面 / 代码面 / change面），「符合性」被切成四段孤岛——跨对象的义务簇（工作台形态 / 台账纪律 / 测试义务 / 声明面自洽 / 入口形态）无组认领；叠加 §五 沉淀规则把符合性机械面持续毕业到门禁侧（N1/N2/N6/N7 → check_norms），审计手中机械引擎只剩树系。三轮审计跑下来「只有一个维度」是这两个根因的必然结果。补组式加格（在孤岛旁再立小岛）不解决孤岛与沉淀流失，须在模型层把审计立为三维度。

## What Changes

- **AGENTS-audit.md 重构为三维度组织**（BREAKING：组闭集 → 维度闭集，点名口径从组名改为维度名）：
  - **维度① 树模型审计**——项目对象的组织结构健全性；判定词汇 = 树词族（孤立 / 重叠 / 断层 / 偏离），仪器 = `tree_view.py` 四扫描；既有 C4 / BC1 等结构格归位。
  - **维度② 符合 norms 定义**——义务注册表：每行 = 义务簇 | 条款锚（指针，不复述义务正文）| 引擎（既有 checker / 语义面）| 适用形态；既有 D 组 / I 组 / U 组与 C1 / C2 / C6 / C9 / C10 归位为对象域行，新增跨对象义务簇 X1–X7 为首批新行。
  - **维度③ 规范体系自洽（andops 特殊）**——规范一致性检查器族（`check_norms.py` 等，`AGENTS.md` §六 点名的机器可判定面）+ 规范面 N 组语义面 + C3 / C5 / C7 / C11；仅规范源在场的仓适用（下游无 `norms/`，天然不适用）。
- **符合性判定语义入 §二**：义务三态（满足 → 通过；[必须] 未满足或 [禁止] 命中带证据指针 → 不通过；条款条件未命中 → 不适用），复用既有判定态词表，零新词汇。
- **规范基址两形态**：自查（root 含 `norms/` 布局）与下游指针（经根 `AGENTS.md` 指针解析 AINDops 规范源，失败 fail-closed 记不适用）——维度①②同一套格子两形态通用，维度③按定义 andops 特殊。
- **格子编号全保**：29 个既有格编号不变（台账承接、复审规则、报告引用零破坏），仅按维度重排归属；新增行用 X 编号。
- **守卫测试**：维度闭集与 SKILL.md 点名一致 + 29 格迁移完整性（在维度表中恰出现一次、无遗漏无重号）+ 机械行引擎文件存在。

## Capabilities

### New Capabilities

（无——本仓不设 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `norms/core/AGENTS-audit.md`：模型层重构，版本 1.2 → **2.0**（BREAKING：点名口径组名 → 维度名；判定语义 / 格子编号 / 循环语义不变）。
- `skills/aind-project-audit/`：SKILL.md scope 行；`references/` 四 face 归属注释更新 + 新增 `conformance-face.md`（维度②跨对象义务簇细则）；`audit-run-standards.md` 选格口径改维度点名。
- `skills/_shared/tests/`：守卫测试新增（迁移完整性 + 口径一致性 + 引擎存在性）。
- `.dsh/skills/` 装配副本同步（`check_skill_copy_sync` 守卫覆盖）。
- 兼容面：格子编号不变 → 台账承接行、复审规则（关闭行所属格复跑）、既有报告引用全部不受影响；点名口径变更传播三处（AGENTS-audit.md / SKILL.md / audit-run-standards.md）一次变更内同步。
- 下游承接项：本变更为模型重构，**无失效条文**，无退役声明义务。
