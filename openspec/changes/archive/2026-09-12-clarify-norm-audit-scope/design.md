## Context

动机见 `proposal.md` - Why。`norm-audit` 主 spec 由尚未归档的 `add-norm-audit-skill` 创建（当前只在 change delta 中）。本 change 对 `audit-norms` 做**范围与依赖方向收紧**，改动集中在 skill 文件，spec 层为对 `norm-audit` 补 2 条要求。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 立「规范（权威）> skill（工具）」的单向层级
- 明确审计范围：合规审计（文件 vs 元规则），不含元规则审计
- 判定依据指向规范正文，不指内部 spec
- 通用质量维度显式声明

**Non-Goals:**
- 不改八维度本身（维度不变）
- 不引入元规则层审计（明确排除）
- 不改 skill 的确定性/语义分工

## Decisions

### 决策1：立单向层级

**选择**：规范（权威，标准的唯一来源）→ skill（工具，运行时读规范、只读）→ 规范文件（审计对象）。skill 引规范 = 工具读标准，不是平级互依。

**理由**：消除"两者互相依据、谁是权威不明"的混乱。

### 决策2：范围限定为合规审计

**选择**：skill 只审「规范文件是否符合元规则」，**不审元规则本身**。元规则层评审明确排除（人工 / 外部）。

**理由**：用元规则审元规则是真正的自指、无法自证；分清后不循环。

### 决策3：依据引规范正文

**选择**：`references/audit-dimensions.md` 的「依据」改指 `AGENTS.md` §六 / `AGENTS-*.md` 条款，不再出现 `norm-layer-model` 等内部 spec 名。

**理由**：依据应指向真正部署、人人可见的规范正文；内部 spec 是记账，不随规范部署。

### 决策4：④⑧ 显式声明为通用项

**选择**：④ 内部一致性、⑧ 时效性在 `audit-dimensions.md` 中标注「审计方法的通用项（规范正文无对应元规则）」并给判定口径。

**理由**：6/8 维度可追溯到元规则，2/8 是通用质量项；显式声明避免伪装成规范要求。

## Risks / Trade-offs

- [顺序依赖：norm-audit 主 spec 未建立] → proposal 注明须先归档 `add-norm-audit-skill`；本 change 用 `ADDED` 避开 MODIFIED-not-found
- [依据改指正文后，正文措辞可能不精确] → 正文即权威，措辞随规范迭代
- [通用项声明后仍被当规范要求] → 报告口径明确标注"通用项"

## Migration Plan

- apply：改 `SKILL.md` 与 `references/audit-dimensions.md` → sync 部署 → 校验
- 回滚：skill 文件可 git 还原；主 spec 删除 `norm-audit` 增量
- 归档：**先归档 `add-norm-audit-skill`**，再归档本 change（sync `norm-audit` 新增 2 条）

## Open Questions

（无）
