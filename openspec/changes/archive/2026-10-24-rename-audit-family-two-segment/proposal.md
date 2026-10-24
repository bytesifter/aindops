# Proposal

## Why

`AGENTS-skill.md` §二 的命名规则 `and-<对象>-<动作>`（段2=对象、段3=动作，两段都必须在）在现存 12 个 skill 中有 2 个四段名不满足字面形态：`and-design-system-audit`（对象段复合 design-system）与 `and-openspec-upstream-audit`（对象段复合 openspec-upstream）。规则与产物自同一提交（f2b54e3）诞生，字面冲突一直未裁决；且对象段复合使「段序 / 段数」无法机械化检查（哪段是动作需人工判读）。改为两段单词后，审计家族四个对象（norm / design / upstream / implementation）恰好铺满细化链各层，家族形态齐整且命名规则恢复全量机械可判。

## What Changes

- **[BREAKING] 改名 2 个 skill**（标识迁移，五面对齐；行为语义零变更）：
  - `and-design-system-audit` → `and-design-audit`（对象 design，与 `and-implementation-audit` 构成设计侧 / 实现侧对偶）
  - `and-openspec-upstream-audit` → `and-upstream-audit`（对象 upstream，沿用 skill 自述的「上游引用」域词）
- **五面对齐**：`skills/<s>/` 目录、`SKILL.md` frontmatter `name`、`openspec/specs/<s>/` 目录、`.opencode/commands/<s>.md`、`.opencode/skills/<s>/` 副本。
- **旧名台账**：`norms/retired-names.yaml` 新增 2 条改名记录；既有 2 条旧名记录（`audit-design-system` / `audit-openspec`）的 `new` 目标更新为最终名。
- **活跃面旧名清零**：约 24 处 / 12 文件（根 `AGENTS.md`、`docs/` 2、`norms/retired-names.yaml`、2 份指针 spec、6 个 skill 的 `SKILL.md` 与 `references/` 交叉引用）。
- **规范微编辑**（`./norms/AGENTS-skill.md` §二，按 `../AGENTS.md` §六.9 走 skip_specs 不建行为 spec）：补一句「对象段 [必须] 为单个词」，[禁止] 对象段内连字符复合，堵住四段名复发。
- **不改行为语义**：两个 skill 的执行入口 / 门禁 / 义务 / 停止纪律、`references/audit-standards.md` 行为正文、`lint.py` 行为均不变；`SKILL.md` `version` 不动（改名非行为变更）。

## Capabilities

### New Capabilities

无。本 change 为标识迁移与规范微编辑，不引入新行为。

### Modified Capabilities

无。两份受影响 spec（`and-design-system-audit`、`and-openspec-upstream-audit`）为指针式采用声明，Requirements 不变；spec 目录改名属五面标识对齐，在实现期直接迁移并经 `check_skill_contracts.py`（I1 五面 + I2 旧名）验证，不产生 delta。本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

## Impact

- **规范**：`norms/AGENTS-skill.md` §二 一句（skip_specs）；`norms/retired-names.yaml` 新增 2 条 + 更新 2 条既有条目目标。
- **skill**：`skills/and-design-system-audit/` → `skills/and-design-audit/`、`skills/and-openspec-upstream-audit/` → `skills/and-upstream-audit/`（目录改名 + 内部自引用替换）。
- **spec**：`openspec/specs/and-design-system-audit/`、`openspec/specs/and-openspec-upstream-audit/` 目录改名 + 指针文本内名替换（Requirements 不变）。
- **交叉引用**：根 `AGENTS.md`（§三）、`docs/architecture/README.md`、`docs/roadmap.md`、`skills/and-env-ready/`、`skills/and-implementation-audit/`、`skills/and-norm-audit/` 中的反触发 / 协作边界指针。
- **`.opencode/` 面**：旧 `commands/<old>.md` 与 `skills/<old>/` 副本清理，经 CLI 再生 / `local_copy_sync` 自举。
- **验证义务**：合并及归档之后按 `AGENTS-skill.md` §二改名纪律复跑旧名终检（五面 + 旧名扫描），feature worktree 内终检结构性看不见空壳目录与归档写回。
