# Design

## Context

- 表态解析 `extract_declared_stances()`（`worktree_merge_check.py:796`）只做形状校验：`not_needed` 的 `reason` 非空即可（`:870-872`）。
- 判定循环 `:1890-1896`：`stances.get(layer) != "needed"` → `per_layer[layer] = "skipped"`，**不读声明面**。
- 声明面已可机械读：`test_units_of()`（`:877`）返回 `[{"name", "layers", "carrier"}]`，`_expected_units_for(layer, units)`（`:1612`）给出该层的义务单位。
- 实案：`dev-notes/feature/2026.11.22-skill-evidence-engine/test-plan.md:24` 的理由称「`test_units` 未声明 systest 层」，而 `deploy/project.yaml:27-36` 声明 `andops` 有 `systest`；同文件 `:13` 散文又写「三层建议全 needed」。
- `norms/core/AGENTS-test.md` §1.3 已定「表态段与散文矛盾以表态段为准，矛盾交 AI / 人判」，未覆盖「理由 vs 声明面事实」。

## Goals / Non-Goals

**Goals**：把「理由声称未声明、声明面却有义务」这类**可机械判**的矛盾挡在门禁；把「声明面覆盖但计划豁免」降为提示 + 语义面留痕；模板不再养出互斥散文。

**Non-Goals**：不改 §1.3 三态语义与 fence 格式；不给 `not_needed` 增 schema 字段；不把「声明面覆盖 = 必须跑」当规则（合法豁免仍然存在）。

## Decisions

### D1 机械窄判：只在「否定声明 + 声明面覆盖」时阻断

当 `stance == not_needed` 且 `reason` 同时满足：

1. 含否定声明词（最小集：`未声明`、`未在声明面声明`、`not declared`，大小写不敏感）；
2. 点到该层名（`unit` / `systest` / `e2e`）；
3. `_expected_units_for(layer, units)` 非空（声明面确有单位负该层义务）；

→ `reasons` 追加「表态理由与声明面矛盾：声明面 {units} 负 {layer} 义务（`deploy/project.yaml`）——改理由或改声明」并阻断。

- 理由：这是唯一能机械判的矛盾形态；三条同时成立时误判面最小。
- 备选：任何 `not_needed` 而声明面覆盖即阻断——否决：会禁掉合法豁免（如本轮无运行时改动却声明了 systest）。

### D2 声明面覆盖提示进 `notes`，不改 `allowed`

不构成 D1 矛盾但声明面覆盖该层 → `notes` 记「声明面 {units} 负 {layer} 义务，计划豁免；语义面须留痕（人 + 依据）」。

- 理由：`notes` 是既有「不阻断提示」通道（模块头契约），执行者可见且不退化为红。

### D3 语义面加固：`waiver` 要求引用声明面结论

`gate-rubric.md` §三 `waiver` 补：`not_needed` 的理由 [必须] 引用声明面结论（声明文件 + 行，或「人判」+ 依据 + 人 + 时间）；无引用记 `needs_human`。

- 理由：机械面只管「矛盾」，理由的正当性仍需语义面判；要求引用使判定可复核。

### D4 模板口径：去掉互斥散文的土壤

`templates/dev-notes/test-plan.md` 分层表态说明补一句「理由 [必须] 与声明面一致；不要保留与表态段互斥的『建议全 needed』类散文」。不改骨架小节，`docs_triad` 结构判据不受影响。

### D5 拒绝 `basis:` 字段方案（本轮不做）

- 理由：给 `not_needed` 增字段要改 `norms/core/AGENTS-test.md` §1.3 正文 + 解析器 + 全部既有 test-plan，代价大于收益；若后续 D1 误伤频发再升级为字段方案。

## Risks / Trade-offs

- [Risk] 否定词识别误伤（如「本轮无 systest 对象」不含否定词，安全；但「未声明」也可能出现在正当引述里）→ 缓解：三条同时成立才阻断；reason 文案给出改法；用例覆盖合法豁免形状。
- [Trade-off] 只挡「假事实」不挡「主观理由」→ 接受：正当性由 D3 的语义面与 D1 的提示承担。

## Migration Plan

1. 解析与判定接入 + 三态用例（矛盾阻断 / 合法豁免 / 无声明面）；
2. `gate-rubric.md` §三 一行；
3. 模板说明一行；
4. 存量 test-plan 不复改（新行按新口径；`not_needed` 理由若恰好命中 D1 需改，属合规修复）。

回滚：删除判定分支即回现状；`notes` 与 rubric 改动可逆。
