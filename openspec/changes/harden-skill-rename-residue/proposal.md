# Proposal

## Why

`and-validate-article → and-article-validate` 改名（`f2b54e3`，2026-10-17）在**长期主干**上留下两类"旧名残留"，且 **andops 自家门禁全绿、只有下游报红**：

1. **幽灵 skill**：被改名的 8 个 skill 中，唯一带 Python 代码者（原 `and-validate-article`）在**主 worktree** 里遗留了只剩 `__pycache__/` 的空壳目录——`git mv` 只移动 tracked 文件，删不掉被忽略的 `__pycache__`。CLI 以「目录存在」判定 skill 存在，于是空壳被提升为**幽灵 skill**：进入部署清单、生成空 `description` 的 command、拷贝出空壳副本，并使 `and update` 的反向清理失效（`pruneStale` 判 `inExpected=true`，视为"活的"）。下游 `mynewapi` 已被感染（`.andops-manifest.json` 列 `and-validate-article`、幽灵 command 文件与副本目录俱全），其 `and-env-ready` **S0 报 FAIL**。

2. **幽灵 spec**：`openspec/specs/and-qualify/` 与 `and-readiness/` 在改名时本已 `git mv` 到新名，但改名 change 按非目标豁免了 `openspec/changes/**`；其中多个在飞 change 仍带**旧名 spec delta**，归并时按 delta 里的旧名写回（`55698ab`，`git status: A`），**复活**了两个旧名 spec。后果：改名 change 自己的 P0 判据 R3（`git grep` 旧名 = 0）**在当前主干上是红的**（8 命中，全在这两个 spec），而 tasks 5.1 白纸黑字记着"✅ 0 命中"。

两类残留**同根**：改名只覆盖了被显式列出的面，凡是"未改名却仍持旧名"的层都会留下残留；且残留只在 merge / 归档**之后**、且（skill 幽灵）只在**长期 worktree** 才出现——干净 feature worktree 结构性地看不见。这已是**同类第三次**（`2026-10-05-cleanup-userlevel-skill-residue`、`2026-10-06-cleanup-skill-asset-residue` 都只清了现场、未防复发；其中 pycache 在 10-05 清过一次，10-06 原位长回）。

调查还暴露一个既有的 **spec 内部矛盾**：「command 部署」需求写"无 `SKILL.md` 的目录 SHALL NOT 生成 command"，而「CLI skill 注册清单与现行 skill 集合一致」需求把 skill 集合定义为"`skills/` 下的 `and-*` 子目录集合"——两者对"无 `SKILL.md` 的 `and-*` 目录"给出**相反结论**，CLI 实现跟了后者。幽灵 skill 正是踩在这个矛盾上。

## What Changes

- **止血（清现场）**：删除 `skills/and-validate-article/` 与 `.opencode/skills/and-validate-article/`（空壳）；退役 `openspec/specs/and-qualify/` 与 `and-readiness/`（幽灵 spec：其行为要求已分别由 `and-feature-qualify` / `and-env-ready` skill 的 `references/` 承载，属重复物）。
- **硬化（CLI 判据）**：把 skill 存在基准由「目录 + `and-` 前缀」改为「目录 + `and-` 前缀 + **含 `SKILL.md`**」（`cli/src/opencode.ts` 的 `listSourceSkills`）——一处改、四处受益（部署清单 / command 生成 / 副本拷贝 / 反向清理），并使下游 `and update` 能自动 prune 幽灵项。
- **收敛 fail-open 默认值**：读不到 `SKILL.md` 时不再静默判"可分发"、不再静默产出空 `description` 的 command（空 `description` 本身即异常指纹）。
- **判据补位（门禁）**：新增**仓库级只读探针**，报出「空壳 skill 目录」与「旧名 spec 目录」，使 andops 自身门禁即可抓到，而非等下游客报红。
- **流程（防复发）**：在 `norms/AGENTS-skill.md` 补"改名 / 移动 skill 纪律"——验收点须**前移到 merge（及归档携带 change）之后**复跑，并规定**引用被改名对象的在飞 change** 如何处置（幽灵 spec 的唯一堵口）。
- **BREAKING**：无（环境级亦无）。本 change 只动标识、判据与门禁；各 skill 的执行入口 / 门禁 / 义务 / 停止纪律语义**不变**。
- **下游**：CLI 修好后，`mynewapi` 等已分发项目跑一次 `and update` 即自动清理幽灵项（`inExpected=false` → 整棵子树 stale → 删除，含被忽略文件）。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

- `andops-cli`: 修订「CLI skill 注册清单与现行 skill 集合一致」——把 skill 集合定义由「`skills/` 下的 `and-*` 子目录集合」**收敛**为「`skills/` 下**含 `SKILL.md`** 的 `and-*` 子目录集合」，消除与「command 部署」需求（无 `SKILL.md` 不生成 command）的内部矛盾——这是**修既有 spec↔代码裂缝**，非新增能力。

## Impact

- **CLI 代码**：`cli/src/opencode.ts`（`listSourceSkills` / `readSkillDistributable` / `readSkillDescription` 派生点），`cli/dist/*.js`（`npm run build` 重建；src 与 dist 同步提交）。
- **清理目标**：`skills/and-validate-article/`、`.opencode/skills/and-validate-article/`、`openspec/specs/and-qualify/`、`openspec/specs/and-readiness/`。
- **门禁**：`skills/_shared/tests/` 新增探针，并同步 `.opencode/skills/_shared/tests/` 副本。
- **规范**：`norms/AGENTS-skill.md`（改名纪律）。
- **下游 / 环境**：`mynewapi` 等已分发项目跑 `and update` 自动清理；andops 主 worktree 需跑 `and update` 重生成 `.andops-manifest.json`（确认不再含旧名）并使 `and-env-ready` S0 转绿。
- **不涉及**：任何 skill 行为语义、机器域、生产部署、`openspec/changes/archive/**` 与 `dev-notes/**` 历史（records 不改）。
