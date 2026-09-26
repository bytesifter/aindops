## Why

`norm-audit` spec 将 ② 交叉引用写为硬要求「目标存在、单向、可达、**无循环**」，但其判定依据栏指向 `AGENTS.md` §六.4「引用格式」——而 §六.4 只规定「相对路径 + 章节锚」，**并未规定单向 / 可达 / 无环**。同时该 spec 的「依据规范自身元规则」条列举了规范正文并不存在的规则（「引用单向可达」「共享与方言分离」）。后果：② 把图论意义上的任意 A↔B 判为不合规，而现存两个环（`AGENTS-language` ↔ `AGENTS-project`、`AGENTS-ts` ↔ `AGENTS-ts-vue`）实为「同主题互指 / 前置依赖」，属无害。需把 ② 判环口径收敛到「规则依赖意义」，并把无规范依据的子项按规范要求显式声明为通用项。

## What Changes

- **MODIFIED「八维度审计范围」**：② 表述改为「目标存在、章节锚有效；并在**规则依赖**意义上判定单向、可达、无环」；新增场景「引用环按规则依赖判定」——仅当两条边为**同一主题的规则依赖**时才判环，主题互指 / 前置依赖 / 信息性交叉引用不判环。
- **MODIFIED「依据规范自身元规则」**：将「既有元规则」清单对齐 `AGENTS.md` §六 实际条款，移除规范正文不存在的「引用单向可达」「共享与方言分离」。
- **MODIFIED「判定依据指向规范正文」**：将 ② 中的单向 / 可达 / 无环并入「无规范依据的审计通用项」（`§六.4` 仅规定引用格式），要求显式声明为通用项并给出判定口径。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `norm-audit`: ② 交叉引用维度的**判环口径**收敛为「同一主题的双向规则依赖」，并将无规范依据的 ② 子项声明为审计通用项；同步修正「既有元规则」清单。

## Impact

- 主 spec：`openspec/specs/norm-audit/spec.md`（经本 delta 于归档时合并）
- 审计 skill：`skills/audit-norms/references/audit-dimensions.md`、`skills/audit-norms/SKILL.md`（口径同步，实现阶段）
- 不修改任何 `AGENTS-*.md`（规范内容另见 `tighten-norm-markers-and-facts`）
- 不修改任何代码
