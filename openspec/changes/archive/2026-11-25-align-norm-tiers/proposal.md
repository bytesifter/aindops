# Proposal

## Why

规范体系只有**加载轴**没有**归属轴**：根 `AGENTS.md` §二 用「横切 / 程序项目 / 文档项目 / 触发」四层回答「何时加载」，却回答不了「谁能改、改到哪里、怎么送达」。实测后果三类：

1. **无处安放**：`norms/business/`（业务可改规范）在册却不在任何层（F-40）；目标项目拿到的 business 复制件没有任何口径说明（F-48 / F-49）。
2. **位置错位**：核心契约住在 skill 复制面——`safety-redlines.md`（141 处引用 / 60 文件）、`base-definition.md`、17 份 `*-contract.md` 全在 `skills/_shared/references/`，与 skill 私有实现混住；规范性权威因此只能靠「skill 副本」送达，形成事实上的双正文（F-62 同族）。
3. **默认值不可覆盖**：`norms/core/AGENTS-code.md` §三 六节语言规范（TS / Vue / Java / Spring Cloud / Python / Go）硬编码在 core 正文，项目改不了；而 business 三件已有「模板 → 复制 → 哈希基线 → blocked / `--force-norms`」的成熟机制却只服务这一处。

同类内容还在漂移：`readiness-standards.md` 三份（`and-env-fix` 与 `and-env-warm` 字节完全相同，三份标题都写 `and-env-diagnose`）、`inspection-standards.md` 两份（标题分别写 `and-env-tidy` / `and-feature-discard`，都被搬进了 inspect skill 而未改标题）。

本仓已登记 D-33「内核 / 业务定制 / 原子能力复用 / 规范类」通用性分层判据但未立项；若不先把层模型定清，D-33 与本 change 会长出两套判据。本迭代已锁定 F-40 / F-47 / F-48 / F-49，把它们一次收进同一模型是顺手的事。

## What Changes

- **四层归属模型**：核心层 `core`（原子能力与契约，不可改）／流程层 `flow`（流程规则，值可覆盖、步骤不可改）／默认值层 `defaults`（AndOps 出默认、项目可覆盖）／项目扩展层 `project`（项目根，指针 + 声明）。
- **核心层新根 `norms/core/`**：`base-definition.md` + `safety-redlines.md` + 17 份 `*-contract.md` 迁入，成为唯一手改面；`skills/_shared/references/` 同名文件降为**生成快照**（头部标 `<!-- andops:snapshot from norms/core/<file> @ <sha> -->`），文件名与引用路径不变。
- **快照机制**：新增 `skills/_shared/sync_core_snapshot.py`（生成）与 `skills/_shared/tests/check_core_snapshot.py`（哈希对拍）；快照 `[禁止]` 手改，不一致即红。
- **13 份 `norms/AGENTS-*.md` 按层归位**：核心规则留 `norms/core/`，流程规则进 `norms/flow/`，`AGENTS-code.md` §三 六节拆为 `norms/defaults/` 的默认文件；`norms/business/` 归入默认值 + 项目复制件的统一机制。
- **根 `AGENTS.md` §二 重写**为四层归属表，加载条件降为表内一列；覆盖公式：**项目扩展 > 默认值 > 流程层 > 核心层**，核心层不可覆盖。
- **流程层去重**：`readiness-standards.md` 3 → 1（诊断版为基线，修复 / 整备只留差异指针）、`inspection-standards.md` 2 → 1（按看管 / 废弃本职拆回，标题回正）。
- **默认值接入分发**：`norms/defaults/` 与 business 共用「模板 → 复制 → 哈希基线 → blocked / `--force-norms`」链路，`cli/templates/` 与 `deployBusinessNorms` 相应扩展。
- **BREAKING**：`norms/AGENTS-*.md` 迁入子目录后，仓内 618 处 `norms/AGENTS-` 引用将以脚本批量重写；`skills/_shared/references/` 文件名不变，141 处安全地板引用零改动。

## Capabilities

本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 属规范体系与本仓工具实现面，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- 规范面：`norms/` 13 份正文 + 2 份 yaml + `norms/business/` 4 份；`skills/_shared/references/` 19 份；`skills/*/references/` 23 份（去重后缩减）。
- 工具面：新增 2 个脚本（快照生成 / 对拍）；`check_norms.py`、`check_skill_contracts.py`、`check_docs.py` 的扫描面与断言跟随新布局。
- 分发面：`cli/src/opencode.ts` 的 `deployBusinessNorms` 泛化为默认值分发；`cli/templates/` 增默认值模板。
- 文档面：根 `AGENTS.md` §二、`docs/architecture/system-model.md` §2、`docs/reference/skill-map.md`、`docs/reference/mode-matrix.md` 的相关表述。
- 引用面：618 处 `norms/AGENTS-` 引用（脚本重写）、141 处 `safety-redlines` 引用（快照同址，零改动）。

## 下游失效条文（回收钩子）

- 根 `AGENTS.md` §二 的四层表述（横切 / 程序项目 / 文档项目 / 触发）整体失效，由新归属表替代。
- 各 `norms/AGENTS-*.md` 文件头的「归属：触发层 / 程序项目层 / 文档项目层 / 横切层」行。
- `docs/architecture/system-model.md` §2「层 = 规范 / 契约 / 能力 / 流程 / 载体」与层数引用。
- `norms/core/AGENTS-skill.md` §二「共享代码与契约放 `skills/_shared/`」——契约迁出后该句失效。
- `norms/defaults/agents-defaults.yaml` `hosts` 段注释（本迭代另一 change 已覆盖，本 change 只按新层引用）。

## 触碰路径

```text
norms/
skills/_shared/references/
skills/_shared/tests/
skills/_shared/sync_core_snapshot.py
skills/*/references/
cli/src/opencode.ts
cli/templates/
AGENTS.md
docs/architecture/
docs/reference/
```
