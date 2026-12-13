# Proposal：refresh-doc-footer-freshness（docs 页脚时效补刷）

## Why

审计格 C1 实证：29 篇 docs 文档页脚「最后更新」早于该文件最后实质修订日（台账 F-205 件1 扩面；候选全表见 `dev-notes/analysis/2026.12.11-project-audit/README.md` F-2 节，Top：`docs/architecture/technology.md` 与 `docs/user-guide/operator.md` 各差 21 天、`docs/getting-started/quick-start.md` 差 20 天、`docs/reference/contracts/{evidence,report}.md` 与 `docs/reference/report-schemas.md` 各差 19 天、三篇 technical README 各差 17 天）。页脚是文档新鲜度的取数面：fbcbeb73（2026-12-09）改三篇 technical 文档正文后页脚仍写 2026-11-22，eb5dec1f（2026-12-10）改 quick-start 后页脚仍写 2026-11-20——「最后更新」已不能指认真实修订时点，读者与审计按页脚取新鲜度会取到假值。逐篇补刷是台账 F-205 件1 的既定裁决，必须先把「最后更新」日期语义钉死（件2），再执行存量补刷（件1）。

## What Changes

- 逐篇刷新 29 篇 docs 页脚「最后更新」为该文件最后**实质内容**修订日：`git log --follow` 逐篇核实，排除纯格式 / 锚点 / 元数据提交；判据引用姊妹 change `pin-doc-footer-semantics`（件2）产出的语义条款，**实施顺序依赖：件2 先合并**
- 同刷各篇「版本」行：按 `norms/core/AGENTS-docs.md` §1.4「版本 = 该文档最后一次内容变更所属的发布」执行，取数以各篇最后实质修订提交日期对照 `docs/architecture/compatibility.md` §7 版本线（映射规则见 design.md）
- 验收：复跑审计 C1 检查面对拍 + 29 篇逐篇复核（机械面探查结论与验收形态见 design.md），29 篇差值归零
- 本 change diff 仅 docs/ 面；如实记录：本批次为 mixed 批（含 D-52 cli 代码改动），迭代级纯文档豁免不适用，T2 由迭代统一跑（tasks 注明此事实，不声明豁免）

## Capabilities

skip_specs: true（`.openspec.yaml` 已声明）——本仓不设 specs（AGENTS.md §六.9），页脚补刷为存量文档维护动作，无 spec 级行为面。

- New Capabilities：无
- Modified Capabilities：无

## Impact

- **docs/ 29 篇页脚两行**（「最后更新」+「版本」；按 docs/ 子目录分布的逐篇清单见 tasks.md）
- **无代码改动**：不触碰 norms / skills / 台账 / dev-notes；变更工件仅限本 change 目录
- **联动**：台账 F-205 件1 由本 change 承载（关闭注记交 admit 复核）；页脚「最后更新」日期语义权威 = 件2 `pin-doc-footer-semantics`，语义条款先于本 change 合并；下轮 `aind-project-audit` 复跑 C1 复核

## 触碰路径

```
docs/（29 篇页脚行，逐篇清单见 tasks.md）
```
