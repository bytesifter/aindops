## Why

`skills/` 下自研的审计类 skill 存在硬编码规范文件名 / 项目路径 / change 内部编号的残留，与"经项目根 `AGENTS.md` 定位规范、运行时抽取"的家族范式（`audit-design-system`、`audit-implementation` 已声明的方式）不一致，导致规范演进后漂移：

- `audit-openspec` 完全未抽取——细化链与 `docs/roadmap.md`、`docs/architecture/`、`docs/technical/<topic>/` 全写死在 SKILL 与 `lint.py`，且 `lint.py`/`references` 引用已归档 change（`openspec/changes/add-doc-lifecycle-flow`）的内部 spec。
- `audit-implementation` 正文声称"skill 不写死任何声明类型或路径"，其声明源表却硬编码 `AGENTS-openspec.md §三`、`AGENTS-docs.md §1.2/§1.7` 与 `docs/architecture/`、`docs/technical/<topic>/`。
- `audit-norms` 硬编码 `.githooks/check-spec-consistency.sh` 路径与可避免的具体规范文件名（其审计对象即规范体系，与元规则的耦合属域内固有，保留但显式声明）。
- `audit-design-system` 已合规，无需改动。

## What Changes

- **`audit-openspec` 改为规范驱动**：Step 0 经项目根 `AGENTS.md` 定位规范体系与适用规范集，运行时抽取"细化链 + 各层上游文档落点 + 缺位声明规则"；`lint.py` 与 SKILL 不再写死 `docs/` 路径与 change 编号；上游锚点分类改为依据抽取的层定义。
- **`audit-implementation` 去硬编码**：删除 SKILL 与 spec 中的具体规范文件名（`AGENTS-openspec.md`/`AGENTS-docs.md`）与 `docs/` 路径；四类声明源改为"按其声明范围运行时定位"，使自称与实现一致。
- **`audit-norms` 去除可避免硬编码**：一致性校验脚本路径改为运行时发现（规范体系自带脚本），可避免的具体文件名改为泛引用；对"以规范元规则为给定标准"的域内固有引用予以显式声明。
- **防复发门禁**：`.githooks/check-spec-consistency.sh` 新增一项——`skills/` 下出现具体 `AGENTS-*.md` 字面文件名（`AGENTS.md` 入口与 `AGENTS-*.md` 通配除外）即失败；门禁置于全部对齐完成之后。
- `audit-design-system` 不改。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `openspec-upstream-audit`: 上游三层（愿景/架构/技术方案）的落点与细化链从"写死在 skill/spec"改为"经项目根 `AGENTS.md` 定位规范后运行时抽取"；移除 change 内部编号引用。
- `implementation-audit`: 四类声明源的定位从"硬编码规范文件名与 `docs/` 路径"改为"运行时抽取/发现"，与"不写死任何声明类型或路径"的既有声明一致。
- `norm-audit`: 一致性校验脚本改为运行时发现；去除可避免的具体规范文件名，保留并显式声明"以规范正文元规则为给定标准"的域内固有引用。

## Impact

- 修改：`skills/audit-openspec/SKILL.md`、`skills/audit-openspec/lint.py`、`skills/audit-openspec/references/audit-criteria.md`
- 修改：`skills/audit-implementation/SKILL.md`、`skills/audit-implementation/references/audit-criteria.md`
- 修改：`skills/audit-norms/SKILL.md`、`skills/audit-norms/references/audit-dimensions.md`
- 修改：`.githooks/check-spec-consistency.sh`、`.githooks/test-check-spec-consistency.sh`（新增门禁与测试）
- 修改主 spec：`openspec/specs/openspec-upstream-audit/spec.md`、`openspec/specs/implementation-audit/spec.md`、`openspec/specs/norm-audit/spec.md`（delta）
- 不改 `audit-design-system`
- 最小副作用：为让门禁全仓通过，删除 `skills/validate-article/lint.py` 的硬编码规范引用（该文件在 `refactor-validate-article-norm-driven` 中会被删除，改动无残留）
