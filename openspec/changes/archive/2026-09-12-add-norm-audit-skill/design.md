## Context

动机见 `proposal.md` - Why。本仓库已有 `skills/audit-{design-system,implementation,openspec}`、`validate-article` 的固定结构（`SKILL.md` + `references/` + `sync.sh`）。`check-spec-consistency.sh` 已含部分确定性检查（层归属、触发层、元数据、中英夹杂词、加粗模态、章号、引用可达的部分）。本 change 把 8 维度审计法固化为 `audit-norms` skill，并补齐确定性检查。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 8 维度审计法固化为可复用 skill
- 确定性与语义分离
- 判定依据规范自身元规则

**Non-Goals:**
- 不实现"一键自动修复"（只读）
- 不替代其他 audit/validate skill
- 不在 skill 里写死规范内容（判定依据运行时读规范）

## Decisions

### 决策1：skill 结构对齐现有 audit skill

**选择**：`skills/audit-norms/` 含 `SKILL.md`（工作流）+ `references/audit-dimensions.md`（8 维度判定细则）+ `sync.sh`（部署到 `~/.config/opencode/skills/audit-norms/`），与 `audit-design-system` 同构。

**理由**：一致的目录与部署方式，降低维护成本与认知负担。

### 决策2：8 维度判定细则集中在 references

**选择**：8 维度的具体检查项与判定标准写入 `references/audit-dimensions.md`；`SKILL.md` 只给工作流与维度索引。

**理由**：与现有 skill 的"SKILL.md 流程 + references 细则"模式一致；细则可迭代。

### 决策3：确定性与语义分离

**选择**：

| 维度 | 类型 |
|------|------|
| ① 归属与加载 | 确定性（层成员 vs 路由/加载表）+ 语义 |
| ② 交叉引用 | 确定性（存在/单向/可达/无环） |
| ③ 边界与重复 | 语义（+ 辅助 grep） |
| ④ 内部一致性 | 语义 |
| ⑤ 可执行性 / 正确性 | 语义（含事实纪律） |
| ⑥ 元数据 | 确定性 |
| ⑦ 语言政策 | 确定性（中英夹杂词表、加粗模态） |
| ⑧ 时效性 | 语义（+ webfetch 核实） |

确定性项 SHALL 由 `.githooks/check-spec-consistency.sh`（扩展）或 skill 内 lint 完成；语义项 AI 判定。

**理由**：确定性才可脚本化，语义靠理解；分离后结果可信且可复跑。

### 决策4：判定依据元规则，不发明

**选择**：AI 判定以 `norm-layer-model` 的元规则与规范正文为准，报告引「文件 + 条款」；不引入严重度分级。

**理由**：与 `audit-design-system` 的"不发明规范、不裁决冲突"一致。

## Risks / Trade-offs

- [确定性检查与语义判定重复/冲突] → 明确分工：能脚本化的不靠 AI 断言
- [规范演化后细则过时] → 细则是"方法"、不是"规范"，可随迭代更新；skill 不内联规范内容
- [审计结果无优先级、难落地] → 按维度分组 + 文件:行定位，人工决策（与现有审计口径一致）
- [skill 部署路径差异（Windows）] → `sync.sh` 沿用现有 copy 方式

## Migration Plan

- apply：建 skill 三件套 → 扩展确定性脚本 → sync 部署 → 冒烟
- 回滚：删除 `skills/audit-norms/`；脚本与规范可 git 还原
- 归档：sync 新能力 `norm-audit` 到主 spec

## Open Questions

（无）
