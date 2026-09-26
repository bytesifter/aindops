## Why

`norm-audit` spec 把 ② 交叉引用里的「单向 / 可达 / 无环」**统标为审计通用项**（无 §六 依据）。但以 `AGENTS.md` §六 为唯一权威重扫后发现：

- 「无环」= 同一主题的双向规则依赖 = 两个文件都在维护该主题规则 = 直接违反 §六.7「主题单一权威」；
- 「单向」（下层反向成为上层规则的权威）同样落 §六.7；
- 只有「可达」确实没有 §六 依据。

这个「错标」是 R1 的根：因为把三者都当通用项，Change 2 用「规则依赖」口径时只给「环」加了限定，spec 与 skill 便在「可达」上分岔。按「以 `AGENTS-*.md` 为准」原则，需重锚 ② 的依据映射。

## What Changes

- **MODIFIED「八维度审计范围」**：② 依据拆分为——目标存在 / 章节锚 → §六.4「引用格式」；单向、成环 → §六.7「主题单一权威」（按规则依赖判定）；可达 → 审计通用项。新增场景「可达为通用项」（仅规则依赖指向未加载文件才报）。
- **MODIFIED「判定依据指向规范正文」**：把「② 中的单向 / 可达 / 无环」收窄为「② 中的**可达**」——单向/无环 已有 §六.7 依据，不再列为通用项。
- **实现同步**（归档前）：`skills/audit-norms/references/audit-dimensions.md` ② 依据与口径按上述重锚；`skills/audit-norms/SKILL.md` ② 行与 Step 2 措辞对齐。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `norm-audit`: ② 交叉引用的**依据映射**与**通用项范围**——单向/无环改挂 §六.7，可达保留为通用项；判定按「规则依赖」口径统一。

## Impact

- 主 spec：`openspec/specs/norm-audit/spec.md`（经本 delta 于归档时合并）
- 审计 skill：`skills/audit-norms/references/audit-dimensions.md`、`skills/audit-norms/SKILL.md` 及部署副本
- 不改任何 `AGENTS-*.md`、不改校验脚本、不修改代码
- 与 R2/R4（规范内容小修）分属不同 change（R2/R4 走 `skip_specs`）
