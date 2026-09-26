## Why

`audit-norms` skill 有两处易混 / 自指：

1. **自指读感**：它用规范元规则去审规范，却没声明"元规则本身不在审计范围"——读起来像"用甲的规则判甲"，循环。
2. **依据指错层**：`references/audit-dimensions.md` 的依据引用的是 **openspec 内部 spec**（`norm-layer-model`，在 `openspec/` 里、不随规范部署），而非真正部署、人人可见的**规范正文**（`AGENTS.md` §六、`AGENTS-*.md`）。规范与内部 spec 混淆。

结果是"规范 vs skill"看似平级、互相依据，谁是权威不明。需收紧为**单向层级**：规范定标准，skill 用标准审文件。

## What Changes

- `skills/audit-norms/SKILL.md` 增「层级与范围」：本 skill 是**工具**，以规范元规则为**给定标准**审规范文件；**不判断元规则本身的合理性**（该层属人工/外部评审）；skill 只读规范、不定义规范。
- `skills/audit-norms/references/audit-dimensions.md`：判定依据改引**规范正文**（`AGENTS.md` §六 / `AGENTS-*.md` 条款），不引内部 spec；`AGENTS-*.md` 中无对应元规则的通用质量维度（④ 内部一致性、⑧ 时效性）显式声明为**审计方法的通用项**。
- `norm-audit` 能力增 2 条要求：「审计层级与范围」「判定依据指向规范正文」。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
- `norm-audit`: 新增「审计层级与范围」与「判定依据指向规范正文」两条要求（收紧工具定位与依赖方向）。

## Impact

- 修改文件：`skills/audit-norms/SKILL.md`、`skills/audit-norms/references/audit-dimensions.md`
- 修改主 spec：`norm-audit`（新增 2 条）
- **顺序依赖**：`norm-audit` 主 spec 由尚未归档的 `add-norm-audit-skill` 创建——**须先归档该 change，再归档本 change**
- 不修改任何代码
