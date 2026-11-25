# 迭代：norm-tier-and-authority（2026.11.25）

规范体系归属层重构批：把「加载条件」与「归属层」拆成两个维度，建立核心层（`norms/core/`）、流程层（`norms/flow/`）、默认值层（`norms/defaults/`）与项目扩展层（项目根指针）的物理落点，并把核心层契约改为「权威 + skill 侧同名生成快照」。

- 台账锁定：2026-11-25 派发 9 条（F-40 / F-47 / F-48 / F-49 / F-62 / F-104 / F-125 / F-130 / F-144），承接 `2026.11.25-norm-tier-and-authority/norm-tier-and-authority/feature/norm-tier-and-authority`。
- 承载 6 条 change（见页脚清单）：4 条小件先落，`align-norm-tiers` 承载布局重构，`widen-retired-name-scan` 按新布局配扫描面。
- 证据寻址默认落本目录 `test-reports/`（由准出阶段产出）。
- 内容面取 `code`：本批除规范正文外，改动含 `cli/src/opencode.ts`（默认值分发泛化）、`deploy/deploy.sh`（注释与 reason）、`skills/_shared/tests/`（checker 扩面与新增对拍）。

**批次**：2026.11.25
**分支**：feature/norm-tier-and-authority
**change 清单**：align-defaults-hosts-readers, record-env-abandon-gap-anchor, relocate-input-note-rule, align-target-write-domains-authority, align-norm-tiers, widen-retired-name-scan
**内容面**：code

**最后更新**：2026-11-25
**版本**：0.1
