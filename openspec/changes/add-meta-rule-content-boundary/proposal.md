# Proposal：add-meta-rule-content-boundary

## Why

AGENTS-audit.md 三维度重构（前置 change `add-audit-conformance-dimension`）暴露出模型层缺一块地基：**「什么内容进 AGENTS-*.md、什么内容进 skill」没有 §六 级硬规则**，边界知识碎在四处（config.yaml context 白名单 / AGENTS-skill.md §四 / §六.8 Q1 / 契约表），谁也不是可引用的权威。后果已实证三处：维度③ N 行复述 `AGENTS.md` §六 元规则（同一主题四层）；§3.3 行表散文复述 norms 条款与 face 细则；§五「产出与边界」复述 `audit-run-standards.md` 的报告 / 证据纪律（单一能力产物规则越位进 norm，§六.7 双写）。补丁式瘦身治标，须先立法再执行。

## What Changes

- **AGENTS.md 立法 §六.11「规范与能力的内容边界」**（修宪，4.22 → 4.23）：治理规则与义务条款进 norms；单一能力的编排、执行纪律、产物形态、判定细则进 skill（SKILL.md 编排 + references/）；可机械判定的实现进脚本 / checker。判据 = 换一个 skill 或换一个项目仍然成立 → norms；只服务本能力 → skill。归族 = 单一权威家族；既有分散表述（config context 白名单、§六.8 Q1 作者集）声明为本条投影。
- **AGENTS-audit.md v2.0 → v2.1 瘦身（§六.11 首个应用）**：§3.3 行表瘦为登记簿四列（编号 / 锚 / 引擎 / 状态）——断言散文删除（锚 + face 承载）、适用形态列上收维度级、T级列删除（引擎列蕴含）；N 行锚直指 `AGENTS.md` §六.x（零复述）；§五 瘦为两条定性边界（只发现不修 / 沉淀引擎池），其余迁出。
- **audit-run-standards.md 吸收迁出项**（1.1 → 1.2）：报告 / 待登记清单 / finding 门槛 / 语义格纪律并入既有 §二 / §五，成为执行纪律唯一权威。
- **AGENTS-skill.md §四 加从属声明**：本节为 §六.11 的 skill 侧细则。
- **守卫测试扩展**（test_audit_conformance_cells.py）：登记簿列闭集断言（防列膨胀回潮）、报告纪律单权威断言（`dev-notes/analysis` 在 AGENTS-audit.md 零命中）、§六.11 立法在场断言；既有三断言照跑。
- **动态补全入规范**：登记簿加「扫漏条款」——执行时按维度抽取出未登记的同族义务 → 并入本轮判定 + 交加行裁决（登记簿是稳定簿记锚，完整性靠扫漏，不靠穷举）。
- **§六.11 贯彻到底（追加）**：三对象落点去项目耦合（语义定义 + 落点两形态：自查投影 / 指针按被审项目声明解析）；§3.3 行表 36 行按 §六.11 迁出 norm → `skills/aind-project-audit/references/cells.md`（单能力簿记进 skill），norm 只留维度模型与行生命周期，版本 2.2。

## Capabilities

### New Capabilities

（无——本仓不设 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `AGENTS.md`：§六 新增 §六.11 + 归族表（单一权威家族）加行；版本 4.22 → 4.23（修宪）。
- `norms/core/AGENTS-audit.md`：2.0 → 2.1（登记簿瘦列 + §五 迁出 + 扫漏条款；三维度模型与判定词汇不变）。
- `skills/aind-project-audit/references/audit-run-standards.md`：吸收迁出项，1.1 → 1.2。
- `skills/aind-project-audit/references/AGENTS-skill.md` 无涉；`norms/core/AGENTS-skill.md` §四 加从属声明一行。
- `skills/_shared/tests/test_audit_conformance_cells.py`：三断言扩展为六断言。
- `.dsh/skills/` 镜像同步（守卫覆盖）。
- **承载方式**：本 change 与前置 change `add-audit-conformance-dimension` 同分支承载（瘦身的基座 = v2.0 已实施态），随同一轮准出 / 准入合并；迭代页脚 change 清单随三件套起草补本 change。
- 下游承接项：无失效条文；config context 白名单的投影从属声明随 §六.11 落地（context 投影内容不改——目标项目分发自包含需要，仅从属关系入宪）。
