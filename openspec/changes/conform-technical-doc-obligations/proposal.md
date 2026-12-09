# Proposal

## Why

`docs/technical/` 五篇（`assessment` / `mode-system` / `norm-ownership` / `report-renderer` / `shared-engine`）未满足 `norms/core/AGENTS-docs.md` §1.7 的两项写作义务：① 全部五篇 README 缺「决策摘要」组成（逐篇检索「决策」实测 **0 命中**，关键决策散落在正文，如 mode-system §4「环不是 mode 类型」）；② 均未以上游架构文档的**章节锚**引用 `docs/architecture/system-model.md`（两篇零架构引用，三篇仅页脚文件级引用，**§锚实测 0 命中**）。后果是技术方案层成为文档体系里唯一无锚层：读者取决策须通读正文，设计审计内容关每轮只能人工判「不合规」而无可复核依据（先例 `dev-notes/analysis/20261122-admit-design-audit-docs-restructure.md:30,32`）。

## What Changes

- 五篇 README 各增「决策摘要」组成：列本方案的关键决策（结论 + 理由 + 被否替代），条数不设固定值（`AGENTS.md` §六 拒绝固定条数判据）。
- 五篇 README 各补上游架构**章节锚**引用（指向 `docs/architecture/system-model.md` 的具体 §），替换现有的文件级「相关文件」引用。
- 增**可复核断言**（治根要求，见 design D3）：把「决策摘要组成存在」与「上游 §锚可达」做成机械可检项，避免下一篇新增文档再缺（否则只是修了存量、留下同样的复发路径）。
- 同步 `docs/technical/README.md`（若存在上游索引篇）的写作口径指针。

## Capabilities

（无——纯文档内容符合性修订；`skip_specs: true`，依据 `AGENTS.md` §六.9）

## Impact

- **文档面**：`docs/technical/{assessment,mode-system,norm-ownership,report-renderer,shared-engine}/README.md` 五篇。
- **判据指针**：`norms/core/AGENTS-docs.md` §1.7、`norms/core/AGENTS-project.md` §6.3（只引用，不改判据本体）。
- **守卫面**：`skills/_shared/tests/` 下的文档检查器（新增断言的落点，须按 F-146 教训处理「目标项目无该目录」的假红——缺失即跳过而非 error）。
- **审计消费方**：`aind-design-audit` 内容关（断言化后，内容关可机械复核，不再纯人工）。

## 触碰路径

```
docs/technical/assessment/README.md
docs/technical/mode-system/README.md
docs/technical/norm-ownership/README.md
docs/technical/report-renderer/README.md
docs/technical/shared-engine/README.md
docs/architecture/system-model.md
skills/_shared/tests/check_docs.py
```
