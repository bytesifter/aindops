# Proposal

## Why

docs 页脚「最后更新」落后于最后实质内容修订：fbcbeb73（2026-12-09）向三篇技术文档各新增「决策摘要」9-10 行，页脚仍 2026-11-22；eb5dec1f（2026-12-10）改 quick-start 示例路径 1 行，页脚仍 2026-11-20（台账 F-205；2026-12-11 审计二轮 C1 复跑扩面，候选 29 篇）。根因是语义未钉死：「最后更新」该取什么日期没有权威判据，何为「实质修订」全凭各次提交自觉，时效漂移随内容变更持续累积；检查格 C1 的判据「页脚『最后更新』≥ 最后实质修订日」（`./norms/core/AGENTS-audit.md` §四 C1 行）也因该语义无权威落点而只能事后报候选。本 change 先钉死语义；刷 29 篇页脚由姊妹 change `refresh-doc-footer-freshness` 承载（F-205 拆件：本件 = 件2 语义钉死，norms/ 面先行；姊妹件 = 件1 刷页脚，纯 docs 面）。

## What Changes

- 根 `AGENTS.md` §六.2「元数据标准」增判据：「最后更新 = 最后实质修订（内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订）」——语义唯一落点，同时覆盖规范正文与 `docs/` 文档两域（§六.2 本就同时约束两域）。
- `norms/core/AGENTS-docs.md` §1.4 随行一句：把 docs/ 文档的「最后更新」与「版本」同源对齐（同取最后实质修订 / 其所属发布；语义正文仍归 §六.2，本处为指针式对齐，design 已裁定并记录理由）。
- 两文件页脚元数据 bump（「最后更新」+「版本」）。
- 不改任何 `docs/` 文档页脚（姊妹 change 件1 承载）；不改 checker 与审计脚本。

## Capabilities

### New Capabilities

（无。本仓不设 specs——`openspec/` 仅作变更工作台，见 `./AGENTS.md` §六.9；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。）

### Modified Capabilities

（无。同上；本 change 为规范语义修订，无 spec 级行为变更可申报。）

## Impact

- 触碰面（实施）：根 `AGENTS.md` §六.2 与页脚、`norms/core/AGENTS-docs.md` §1.4 与页脚——均为 norms 行为面（根 `AGENTS.md` 是 norms 路由表面），按 `./norms/core/AGENTS-docs.md` §2 纯文档豁免条款，行为面 [禁止] 视作纯文档，承载迭代走全三件套。
- 验证：`check_norms` rc=0（主判据）；`docs/reference/norm-map.md` 主题行核对（元数据主题仍指 §六.2，预期零改动）。
- 下游依赖：姊妹 change `refresh-doc-footer-freshness` 的刷页脚判据引用本 change 产出（依赖顺序：本 change 先合并）；台账 F-205 行按两件合并视角关闭（本 change 关「钉死语义」子项，关闭注记交 admit 复核）。
- 并行核对：与同批 `fix-docs-self-section-anchor` 触碰面不同小节（本件 §1.4，彼件 §1.6 与 flow §二），无文本冲突。
