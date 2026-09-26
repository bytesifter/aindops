## Why

规范体系的维护目前**没有可复用的审计资产**——本轮的十几项问题，全靠"临时派 4 个 subagent 跑一遍 8 维度"发现，靠人肉记忆与手工复核。这套 8 维度审计法有效但未固化。

现有审计/校验 skill 都不覆盖"规范体系自身"：

- `audit-design-system` 审**项目的设计文档体系**（只把"规范自洽"当门禁顺带检测）
- `audit-implementation` 审**代码 vs 设计声明**
- `audit-openspec` 审**change 的上游引用**
- `validate-article` 审**技术文章**

需要把 8 维度固化为一个可复用的只读审计 skill，专审 `AGENTS-*.md` 规范体系。

## What Changes

- 新增技能 `skills/audit-norms/`（`SKILL.md` + `references/audit-dimensions.md` + `sync.sh`），按 8 维度只读审计规范体系。
- 新增 OpenSpec 能力 `norm-audit` 描述其行为契约。
- 8 维度中的**确定性项**复用并适度扩展 `.githooks/check-spec-consistency.sh`；**语义项**由 AI 判定。
- 审计判定以规范体系既有元规则为准（层归属单一权威、主题单一权威、引用单向可达、默认值与规范分离、模态统一、规范事实纪律等），不发明规范外标准。

## Capabilities

### New Capabilities
- `norm-audit`: 规范体系自审计能力——8 维度、确定性 + 语义、只读报告。

### Modified Capabilities
（无）

## Impact

- 新增文件：`skills/audit-norms/SKILL.md`、`skills/audit-norms/references/audit-dimensions.md`、`skills/audit-norms/sync.sh`
- 可能修改：`.githooks/check-spec-consistency.sh`（补齐确定性维度检查）
- 新增主 spec：`norm-audit`
- 不修改任何代码
