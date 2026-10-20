# Proposal

## Why

两次 skill 改名（`rename-skills-and` 加 `and-` 前缀、`align-skill-naming` 改为 `and-<对象>-<动作>`）只完成了标识迁移，没有清理活面正文：32 处旧名仍在根 `AGENTS.md`、`norms/`、`docs/` 与 5 个 skill 中。根 `AGENTS.md` 本身还在指 `audit-design-system` / `validate-article`，路由表与现行 skill 名不一致。

同时，11 份 skill spec 中有 6 份违反 `norms/AGENTS-openspec.md` §一「skill 采用声明必须为指针式」：它们把 `SKILL.md` / `references/` 的行为正文复述进 spec，形成三份拷贝。`and-openspec-upstream-audit` 的 spec 还与 skill 自相矛盾：Purpose 与场景标题写死「三层上游（愿景/架构/技术方案）」，Requirement 与 SKILL 却规定「层数、层名全部运行时抽取」。

现有守卫不覆盖这两类问题：`check_norms.py` 管规范一致性，`check_skill_residue.py` 管空壳目录与悬空 spec，但都不查旧名、不查指针式。下一次改名会重新长出来。

## What Changes

- **旧名清零**：32 处 / 13 文件。根 `AGENTS.md` 2（`audit-design-system` / `validate-article`）、`norms/AGENTS-article.md` 1、`docs/architecture/README.md` 1、5 个 skill 27（`and-article-validate` 12 / `and-design-system-audit` 6 / `and-implementation-audit` 5 / `and-norm-audit` 1 行 4 名 / `and-openspec-upstream-audit` 3），另含 `and-env-ready` 的 1 处 `and-doctor` 溯源。有意保留的历史教训与 `andops-cli` 退役 skill 示例进入允许清单。
- **6 份 spec 指针化**：`and-design-system-audit` / `and-implementation-audit` / `and-openspec-upstream-audit` / `and-norm-audit` / `and-article-validate` / `and-env-ready`。用 delta 删除 40 条行为 requirement，新增 1 条「行为标准权威指针」；6 处 Purpose 按 OpenSpec 指令直改主 spec。行为语义不变，只改契约形态。
- **修一处自相矛盾**：`and-openspec-upstream-audit` 的 spec 不再写死「三层」，与 skill 的「运行时抽取」一致。
- **新增旧名台账** `norms/retired-names.yaml`：旧名 → 现行名，另列允许清单（历史教训 / 退役示例）。
- **新增守卫** `skills/_shared/tests/check_skill_contracts.py`：五面一致性 + 旧名扫描 + 指针式检查；接入 `_shared` 测试套件，并在根 `AGENTS.md` §六 的检查器声明处登记。
- **不改行为语义**：6 个 skill 的执行入口 / 门禁 / 义务 / 停止纪律不变。

## Capabilities

### New Capabilities

无。守卫是仓库内测试工具，不是用户可见能力，不新建 capability。

### Modified Capabilities

- `and-design-system-audit`: 删除 6 条行为 requirement，新增 1 条指针 requirement；spec 改为采用声明与指针。
- `and-implementation-audit`: 删除 7 条，新增 1 条。
- `and-openspec-upstream-audit`: 删除 3 条，新增 1 条；同时消除「三层」与「运行时抽取」的矛盾。
- `and-norm-audit`: 删除 9 条，新增 1 条。
- `and-article-validate`: 删除 9 条，新增 1 条。
- `and-env-ready`: 删除 6 条，新增 1 条；清除 `and-doctor` 旧名。

## Impact

- **规范 / 文档**：`AGENTS.md`、`norms/AGENTS-article.md`、`docs/architecture/README.md`、`norms/retired-names.yaml`（新增）。
- **skill**：`skills/and-article-validate/{engine.py,tests/test_cache.py}`、`skills/and-design-system-audit/references/audit-criteria.md`、`skills/and-implementation-audit/references/audit-criteria.md`、`skills/and-openspec-upstream-audit/{references/audit-criteria.md,lint.py}`，以及上述 6 个 skill 的 spec Purpose。
- **spec**：`openspec/changes/converge-skill-contracts/specs/<capability>/spec.md` 6 份 delta；6 份主 spec 的 Purpose 直改。
- **测试**：`skills/_shared/tests/check_skill_contracts.py` + 对应单测。
- **部署副本**：`.opencode/skills/**` 由 `and update` 刷新；`.opencode/.andops-manifest.json` 随 `AGENTS.md` 哈希更新。
- **非目标**：不改 6 个 skill 的行为；不做 audit 三件套的验证补齐（下一个 change）；不处理 myagent 下游旧名；不碰 installs registry / buildkit / version-release。
- **风险**：40 条 REMOVED 需逐条匹配现有 requirement 名，名称不一致会使归档失败；主 spec Purpose 直改会让 change 与主 spec 短暂不同步；在飞分支 `feature/extract-verification-pipeline-contract` 只碰 `and-machine-manage` / `andops-cli` spec 与 `and-env-ready` references，不碰这 6 份 spec，冲突面小。
