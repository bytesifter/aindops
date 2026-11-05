# Design：institute-iteration-doc-triad

## Context

三方案落点与权威边界规范已声明（AGENTS-docs §1.8：openspec = 加工层，引用迭代层而非替代），缺的是执行三件：①proposals 无产出义务条款；②引擎无存在性检查；③qualify/admit 无门禁校验。faf43de 案已证明门禁判据顺序必须「写计划 → 提交 → 重跑四层」——证据绑在含计划的树上；机制无洞，洞在「没人写计划」。用户模型已拍板（见 proposal Why），本设计只解决机械与编排落地。

## Goals / Non-Goals

**Goals:**

- 准出/准入时刻，任一 change 的三样（requirements / proposals / test-plans）在 worktree 中存在且上下对齐，机械可判
- 判据唯一权威在 AGENTS-docs §1.8；skill 指针引用、引擎机械执行——规范改判据，门禁即时跟随
- 消除 T2 证据自指过期（治理报告退出指纹树）

**Non-Goals:**

- 不钉死三方案的产出时机（何时写由人自主，openspec 工作期间自然产出；门禁只认时刻快照）
- 不补 0/195 存量；不改 AGENTS-test §三；不做语义对齐的全自动判定（语义面 AI 判定留痕，机械面只查存在 + 互引）
- 不改解析器与复述守卫（Change A 范围）

## Decisions

### D1 存在性检查的机械定义（docs_triad）

`worktree_merge_check.py` 新增检查，对 change 名 `<name>` 逐一验证：

```
dev-notes/requirements/<name>/README.md   存在且非空
dev-notes/proposals/<name>/README.md      存在且非空（或单文件 proposals/<name>.md，落点随 §1.8 定稿）
dev-notes/test-plans/<name>/README.md     存在且非空
互引 grep：test-plans 正文须含指向 requirements 项的引用（R 项标识）；proposals 正文须含 change 名
输出字段：docs_triad: { requirements: ok|missing, proposals: ..., test-plans: ..., cross_refs: ok|broken }
任一 missing/broken → 门禁 fail（fail-closed）
```

- 三目录均以 change 名（= feature 迭代名）为目录键，per-change 粒度（用户拍板 Q4），与「禁止跨 change 混放」同向。
- 「非空」阈值：文件存在且含至少一个二级标题 + 一个引用锚，防空壳文件骗过存在性。
- 备选「per-worktree 并集」：不采纳——表态语义有歧义，无法回答「这个 change 的计划在哪」。

### D2 对齐语义的分层判定

- **机械面（引擎判）**：同名目录齐 + 文件非空 + 互引 grep 命中。
- **语义面（AI 判 + 留痕）**：R 项 → 技术决策 → needed 测试层通过标准的链覆盖——由 qualify/admit 的 AI 在门禁环节判定，结论写入测试报告/收口报告（留痕），引擎不判语义。
- 判据正文的唯一权威写进 AGENTS-docs §1.8 新小节；qualify/admit 只写指针句「三方案存在与对齐判据见 AGENTS-docs.md §1.8」，符合 Change A 纪律。

### D3 fail-closed 一步到位（用户拍板 Q2）

无宽限期、无 warning 档：`docs_triad` 任一 missing 即门禁 fail。理由：判据是存在性的，补一篇薄文档成本低；拦住即是提醒；过渡期会让「计划无作者」现状续命。在途存量 change 被拦后按同一判据补齐即可过。

### D4 FINGERPRINT_EXCLUDES 加 dev-notes/governance/

治理报告记录指纹本身，留在树内使 master 侧证据自指过期（T2 案）。报告不是被测代码，退出指纹树；排除仅限 `dev-notes/governance/`，三方案文档（requirements/proposals/test-plans）**留在树内**——它们是被验证对象的一部分，证据指纹必须覆盖含计划的树（faf43de 教训）。

### D5 义务条款的规范措辞（AGENTS-docs §1.8）

- proposals 义务与 :173 requirements 触发条款同构：以「迭代（feature/change）为单位产出」表述，[必须] 落 `dev-notes/proposals/<迭代名>/`；产出义务随迭代建立，存量不追溯（向前生效）。
- 对齐语义小节同时给机械判据（供引擎）与语义判据（供 AI），措辞与 D1/D2 一一对应，[禁止] 在 norms 写引擎字段名（引擎实现细节归 skill/引擎层）。

## Risks / Trade-offs

- [fail-closed 拦住不知情的在途迭代，造成体感中断] → 门禁报错信息直接给补课路径（缺哪个文件、落点模板指引）；本仓迭代均由本人驱动，成本低
- [互引 grep 过脆（格式变化即 broken）] → 互引锚用 R 项标识约定（如 `R-<n>`），约定随 §1.8 定稿；grep 失败在报错中给出实际正文片段辅助定位
- [proposals 落点（目录 README vs 单文件）未定] → 实施时按 §1.8 既有 requirements/test-plans 的形态对齐（目录 + README），与现状 29 个 test-plans 的目录形态一致
- [双门（qualify/admit）都校验存在重复劳动] → 引擎一次判定、双门复用同一 `docs_triad` 结果；qualify 在准出时刻判，admit 在准入时刻重判（防准出后删文档的窗口）

## Migration Plan

1. 先落规范条款（AGENTS-docs §1.8）——判据先行，引擎与 skill 均引用它
2. 引擎 `docs_triad` + FINGERPRINT_EXCLUDES + 测试；对存量树跑一次只读验证
3. qualify/admit 门禁区加指针句校验；config.yaml context 补全
4. 回退：引擎改动独立提交，可单独回退；规范条款回退不影响引擎（引擎判据内聚自洽）

## Open Questions

（无——粒度、节奏、落点形态均已随探索拍板；proposals 目录形态按 D5 对齐现状定稿。）
