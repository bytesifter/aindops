## Context

动机见 `proposal.md`；行为契约见 `specs/*/spec.md`。约束与现状：

- 同仓已有**规范驱动**家族范式：`audit-design-system` 与 `audit-implementation` 声明"运行时经项目根 `AGENTS.md` 定位规范并抽取判定标准，不写死类型/路径"（见 spec `design-system-audit`、`implementation-audit` 及 `AGENTS.md` 层归属）。
- 现状不一致：`audit-openspec` 完全未抽取（细化链与 `docs/` 路径写死，`lint.py`/`references` 引已归档 change）；`audit-implementation` 自称不写死却硬编码规范文件名与路径；`audit-norms` 硬编码校验脚本路径。
- `audit-norms` 的审计对象即规范体系，与规范元规则的耦合属**域内固有**，不能简单清零。

## Goals / Non-Goals

**Goals:**

- 让三个审计 skill 的判定标准/声明源定位一律经项目根 `AGENTS.md` 运行时确定，删除硬编码规范文件名、项目文档路径、change 内部编号
- 用机器门禁防复发

**Non-Goals:**

- 不改 `audit-design-system`（已合规）
- 不重构 `validate-article`（见 `refactor-validate-article-norm-driven`）
- 不让 `audit-norms` 摆脱"以规范元规则为给定标准"的域内固有依赖
- 不发明跨 skill 的共享契约 spec（本次各 skill 在自身 spec 声明）

## Decisions

### 决策 1：`audit-openspec` 改为抽取式（对齐 `audit-design-system`）

- **选择**：Step 0 经项目根 `AGENTS.md` 定位规范体系；运行时抽取"细化链（层数与各层定义）+ 各层文档落点 + 缺位声明规则"；`lint.py` 的锚点分类改为依据抽取的层定义，删除写死的 `docs/roadmap.md`、`docs/architecture/`、`docs/technical/<topic>/`；删除 `lint.py`/`references` 中对已归档 change 内部 spec 的引用。
- **理由**：与家族范式一致；细化链本就是规范（`AGENTS-project` §6.3 细化链）内容，应从规范抽取而非写死。
- **备选**：保留写死链路（规范演进漂移）；只改注释不改逻辑（未解决实质）。均否决。

### 决策 2：`audit-implementation` 去硬编码、使自称与实现一致

- **选择**：删除 SKILL 与 `references` 中的 `AGENTS-openspec.md §三`、`AGENTS-docs.md §1.2/§1.7`、`docs/architecture/`、`docs/technical/<topic>/`；四类声明源改为"经项目根 `AGENTS.md` 定位后确定"。
- **理由**：其 spec 已声明"不写死任何声明类型或路径"，现状却相反；修正后 spec 与实现自洽。
- **备选**：修改 spec 使之承认硬编码（违背家族范式）。否决。

### 决策 3：`audit-norms` 去除可避免硬编码，保留域内固有引用

- **选择**：一致性校验脚本路径改为运行时发现（规范体系自带脚本，不写死 `.githooks/...`）；可避免的具体规范文件名改为泛引用或运行时定位；对"以规范元规则为给定标准"的引用予以显式声明（属审计对象，非硬编码依赖）。
- **理由**：audit-norms 审计规范体系本身，必须引用其元规则与工具；清零既不现实也无意义。分类处理（可避免的去掉、固有的声明）。
- **备选**：完全豁免（用户要求所有 skill 都修）；激进清零（破坏审计功能）。均否决。

### 决策 4：门禁防复发，且置于最后

- **选择**：在 `.githooks/check-spec-consistency.sh` 新增检查——`skills/` 下出现具体 `AGENTS-*.md` 字面文件名即失败；放行入口 `AGENTS.md` 与通配 `AGENTS-*.md`。同步在 `.githooks/test-check-spec-consistency.sh` 增测试用例。
- **理由**：与既有检查 #13（引用可达）同风格；含具体文件名的匹配模式可精确实现。
- **时序**：必须在三 skill 对齐完成后才启用，否则现状即触发失败；故门禁是本 change 的最后一步。
- **备选**：不加门禁（靠人工）；门禁放最前（阻塞开发）。均否决。

## Risks / Trade-offs

- [`audit-openspec` `lint.py` 改造后行为变化] → 抽取式 L1 的确定性下降；缓解：机械锚点存在性仍可机检，语义判定交 AI（与其三层设计一致）。
- [规范定位失败] → 按 `audit-design-system` 的既有做法声明缺位，不误报。
- [门禁误伤合法引用] → 放行 `AGENTS.md` 与通配 `AGENTS-*.md`；audit-norms 的固有引用改为泛引用后不触发。
- [`audit-norms` 域内引用边界模糊] → 以"是否可运行时定位/泛化"为界：可泛化的去掉，不可的显式声明为域内固有。

## Migration Plan

1. 先改 `audit-openspec`（抽取式 + 去 change 引用）。
2. 再改 `audit-implementation`（去硬编码）。
3. 再改 `audit-norms`（去可避免硬编码 + 声明固有）。
4. 三 skill 完成后，新增门禁 + 测试，运行 `bash .githooks/test-check-spec-consistency.sh` 与 `bash .githooks/check-spec-consistency.sh` 确认通过。
5. 回滚：`git` 还原 skill 与 `.githooks`。
