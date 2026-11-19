# change ↔ 代码一致性核对（2026.11.19-skill-independence）

- 范围：本分支携带的 5 条 change 的 proposal / design / tasks 对树与实现的声称
- 方法：逐条 change 抽取「声称」，对树核对（目录存在性 / 文件内容 / checker 输出 / grep）
- 判定：仅**带 `<file>:<lines>` 证据的 CRITICAL** 停下；其余记账继续（verify-standards §三）

## 核对表

| change | 声称 | 核对证据 | 结论 |
|---|---|---|---|
| split-skills-single-mode | 28 个 `and-*` 目录、每目录一行 mode、无旧名、`act` 不再出现 | `check_skill_contracts` rc=0（四面/旧名/章结构/模式全 0）；`skills/` 28 目录；`mode-matrix` 28 行 | pass |
| split-skills-single-mode | `AGENTS-skill.md` §16/§88 与 `mode-system.md` §2 已改写 | 文件内容（动作段动词 / 一 skill 一 mode / mode 长期保留）；`check_norms` 0 errors | pass |
| refactor-harvest-three-layer | harvest 不再消费他轮报告；三层定名；判型/查重归 register | `harvest-standards.md` §五 为「不消费」；`ledger-standards.md` §二 含判型 + 查重；`ledger-contract.md` §四 新增 harvest 行 | pass |
| move-version-placeholder-to-docs | 无 `and-version-release` 目录 / 命令；checker 常量已摘；文档改「发布能力（未实现）」 | 目录不存在；grep 活跃面 0 命中；`check_skill_contracts.py` 无 PLACEHOLDER 常量；`mode-matrix` 无 release 行 | pass |
| add-iteration-draft | 新增 draft skill（SKILL + draft-standards）；mode-matrix +1 | 目录 + 两文件在；`mode-matrix` 有 `and-iteration-draft | draft` 行；manifest 28 | pass（3.1 未完成 = 人判放行，见报告） |
| author-skill-map | skill-map 与 28 目录逐名一致；占位不写命令形态 | 提取表格名与 `skills/` 目录集合 `SETS-EQUAL`；`docs/README.md` 四处登记在；`check_docs` OK | pass |

## 结论

- **CRITICAL（带 file:lines 证据）：0**
- 记账：`add-iteration-draft` 任务 3.1（master 侧台账回写）未完成 —— 属跨树单写者动作，已由人判放行并承接至 admit 侧（判据 `ledger-contract.md` §四）。
- 备注：迭代目录名（`2026.11.19-skill-independence`）与分支后缀（`split-skills-single-mode`）不一致，入口默认解析不可达；本轮用显式 `EV_ROOT/EV_LATEST` 钉证据面（`AGENTS-test.md` §3.2 合法路径）。

**最后更新**：2026-11-19
**版本**：0.1
