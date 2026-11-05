# Tasks

## 1. 迭代三方案（齐备判据 `./norms/AGENTS-docs.md` §1.8）

- [ ] 1.1 建 `dev-notes/requirements/audit-qualify-admit-materials/README.md`：需求清单带 `R-<n>` 序号（R-1 五维审计覆盖、R-2 种子 finding 连根因入册、R-3 修复种子清单移交物、R-4 报告体例与只读边界合规），含判据摘要与下游承接项（显式写「无」）；验证：README 存在、含 `R-1` 至 `R-4` 标识、含下游承接项「无」声明。
- [ ] 1.2 建 `dev-notes/proposals/audit-qualify-admit-materials/README.md`：方案总览（决策摘要：D1 承载形态、D2 五维协议、D4 判定态口径、D5 审计基线），正文含迭代名 `audit-qualify-admit-materials`；验证：README 存在且正文含迭代名，决策与 `openspec/changes/audit-qualify-admit-materials/design.md` 一致。
- [ ] 1.3 建 `dev-notes/test-plans/audit-qualify-admit-materials/README.md`：以 `R-<n>` 标识引用其覆盖的需求项，内嵌 ` ```test-stances ` 表态段——三层均 `not_needed` 且理由非空（纯文档审计：无实现代码、无运行时产物、无入口交互，格式判据 `./norms/AGENTS-test.md` §1.3）；验证：README 存在、`R-<n>` 互引可检、表态段可被引擎解析（`extract_declared_stances` 喂入返回三态且无 error）。

## 2. 审计准备（基线与证据复核）

- [ ] 2.1 开工记录审计基线：apply 时 master 最新 commit 与记录时刻写入报告头部；验证：报告 `dev-notes/analysis/gate-material-alignment/README.md` 存在且头部含基线 commit 与时刻。
- [ ] 2.2 种子证据复核：对三个种子 finding 的 `<file>:<行号>` 逐条重核（行号可能漂移），按 design D3 补双锚（提交号 + 符号名）；验证：报告种子节每条含提交号 + 符号锚 + 复核结论，无仅行号的引用。

## 3. 五维审计执行（按 design D2 协议，每维独立成节，边审计边写）

- [ ] 3.1 维 1 规范↔引擎常量：机器比对 `norms/AGENTS-test.md` §3.2 括注排除清单 vs `FINGERPRINT_EXCLUDES` 常量字面；以合法 / 畸形表态样例喂 `extract_declared_stances` 核对 §1.3 三态行为；层枚举对照；验证：报告维 1 节逐条带证据与判定态（证实 / 证伪 / 无法判定）。
- [ ] 3.2 维 2 skill 标准↔引擎行为：`integration-standards.md` G3 判据声明 vs `judge()` JSON 输出面；`qualify SKILL.md` 门禁声明 vs 引擎 CLI 暴露面（含 docs_triad 独立调用面疑点）；验证：报告维 2 节逐条带证据与判定态。
- [ ] 3.3 维 3 模板↔标准↔产物：`_shared/templates/` 三份模板 vs 对应标准体例 vs master 最新真实报告各一份三方比对；验证：报告维 3 节含三方字段对照与判定态。
- [ ] 3.4 维 4 悬空引用扫描：`skills/` 全文扫描「被引用而无定义读点 / 生产者」的条款（种子三处表态消费 + 全量扩展），每条附引用原文与缺失判据；验证：报告维 4 节每条判定附可复核原文，无位置证据的判「无法判定」。
- [ ] 3.5 维 5 归档裁定↔树现状：合并信息含「宽松模式」的归档 change，其 `archive-ruling.md` 的「已落地」声称逐条对实际树核对；验证：报告维 5 节含核对清单与判定态。

## 4. 报告定稿与种子移交

- [ ] 4.1 报告判决节定稿：被证伪项与残留疑点独立成节；每个证实的 finding 归入修复种子清单（候选 change 粒度 + 机器可判定断言落点建议 + 置信度）；验证：报告三节齐备，种子逐条有候选 change 建议。
- [ ] 4.2 报告体例自检：`./norms/AGENTS-docs.md` §1.8 基调（假设 → 数据 → 判决）与格式要点（无 `---`、标题不跳级）+ `./norms/AGENTS-writing.md` 语言与模态标记；验证：自检清单逐项通过并在报告尾留痕。
- [ ] 4.3 只读边界核对：`git status` 改动仅在 `dev-notes/`（三方案 + analysis 报告）与 `openspec/changes/audit-qualify-admit-materials/` 内，`skills/`、`norms/`、引擎零改动；验证：`git status --porcelain` 输出核对并在报告尾留痕。

## Workflow follow-up

- 三方案齐备与 change 完成后，由上层治理状态驱动准出与收口（不在本 tasks 跟踪）。
- 修复种子清单作为移交物，由后续 change 逐条认领（提案时拍板方向）。
