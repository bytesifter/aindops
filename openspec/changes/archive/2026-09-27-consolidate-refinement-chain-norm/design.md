## Context

动机见 `proposal.md`。现状：细化链信息在 `AGENTS-project.md §6.3`、`AGENTS-docs.md §1.2/§1.7`、`agents-defaults.yaml layout.docs` 三处重复。`audit-openspec` 已改为运行时抽取细化链（见 `refactor-validate-article-norm-driven` 同期的 `align-audit-skills-norm-driven`），需要单一权威源。用户已定性：文档落点**强制、所有项目公用**，属规范而非可覆盖默认值。

## Goals / Non-Goals

**Goals:**

- `AGENTS-project.md §6.3` 成为细化链唯一权威（层/顺序/落点/必须性/缺位）
- `AGENTS-docs.md` 去重，改为指针
- `agents-defaults.yaml` 保留内容但显式声明链落点的强制归属

**Non-Goals:**

- 不改链的语义（层数、顺序、必须性内容不变）
- 不改任何 skill 代码或行为契约
- 不新建独立规范文件

## Decisions

### 决策 1：`§6.3` 为细化链唯一权威

- **选择**：层清单 / 顺序 / 各层落点 / 必须性 / 缺位规则全部在 `§6.3` 承载；补显式小标题（如「细化链（权威源）」）便于 `audit-openspec` 抽取。
- **理由**：单一权威（§六.7）；抽取单源、不再合并多源或触发冲突门禁。
- **备选**：新建独立规范文件（否决，新增结构且牵动层归属）；不改（否决，重复持续）。

### 决策 2：落点属"规范"，非"默认值"

- **选择**：`docs/roadmap.md`、`docs/architecture/`、`docs/technical/<topic>/` 由 `§6.3` 以**规范语气**承载（强制落点）。
- **理由**：用户定性——这些落点所有项目公用、强制、不可覆盖，不符合 `agents-defaults.yaml`"可覆盖默认值"的前提；§六.5 管的是"默认目录结构"，强制约定不在其列。
- **备选**：继续归 `agents-defaults`（否决，定性错误——把强制当可覆盖）。

### 决策 3：`agents-defaults layout.docs` 保留内容 + 标注（决策 i）

- **选择**：保留目录树内容，补注「链相关目录为强制落点，权威见 `AGENTS-project.md §6.3`，非可覆盖默认」。
- **理由**：用户判断"配置只是内容，参考或强制是规范定义的事情"；保留树的可读性，同时声明权威在规范。
- **备选**：(ii) 从 defaults 移除三条目——更严格的单源，但目录树不完整；用户选 (i)。

### 决策 4：`AGENTS-docs` 去重改指针

- **选择**：`§1.2` 删除与链重复的落点与「有升级迭代则必须」表述，改指针 `§6.3`；`§1.7` 已指向 `§6.3`，保持。
- **理由**：§六.7 主题单一权威。

## Risks / Trade-offs

- [§6.3 与 layout.docs 仍有路径字符串重复] → 语义权威唯一（§6.3），layout 仅为内容/示意；决策 i 已接受该软重复。
- [抽取读到两处路径] → §6.3 明标权威、layout 标注"非默认"；若有歧义以 §6.3 为准。
- [skill 未同步新权威] → 本次不改 skill；`audit-openspec` 抽取自动跟随规范变更（其 spec 已声明运行时抽取）。

## Migration Plan

1. 改 `AGENTS-project.md §6.3`（固化 + 小标题）。
2. 改 `AGENTS-docs.md §1.2`（去重 + 指针）。
3. 改 `agents-defaults.yaml layout.docs`（补注）。
4. 运行 `bash .githooks/check-spec-consistency.sh` 确认通过。
5. 回滚：`git` 还原三个文件。
