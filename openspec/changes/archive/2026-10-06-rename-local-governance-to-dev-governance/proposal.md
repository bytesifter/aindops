# Proposal

## Why

`and-local-governance` 的职责已包含「**派生部署环境（namespace）兜底回收**」，而名字里的 `local`（本地）只强调"开发机本地"、刻意区别于部署环境——**名实已不贴**；`local` 也无法表达"开发环境看管"这个整体。更名为 `and-dev-governance`（`dev` = 开发环境，**非 dev 分支**），使名字覆盖"开发环境对象看管 + 游离态固化 + 派生 ns 兜底回收"。

## What Changes

- **skill 改名** `and-local-governance` → `and-dev-governance`：目录 + `SKILL.md` 的 `name`/`description` + 全部源引用。
- **OpenSpec 能力改名**：OpenSpec 无原生能力改名 → 同 change 内 `REMOVED`(旧) + `ADDED`(新)，并置 `retire_capabilities: true`。
- **`andops-cli` spec**：「opencode command 部署」示例 skill 名 `and-local-governance` → `and-dev-governance`。
- **`.opencode/`**（command + skills 镜像）经 `and update` **重生成**（非手改）；**CLI 代码零改动**（`cli/` 目录派生，无写死 skill 名）。
- **点明命名**：`dev` = 开发环境（非 dev 分支），消除歧义。

## Capabilities

### New Capabilities
- `and-dev-governance`: 开发环境看管 + 游离态固化能力（原 `and-local-governance` 改名；含派生 ns 兜底回收；行为标准为 skill 内部 `references/governance-standards.md`）。

### Modified Capabilities
- `andops-cli`: 「opencode command 部署」需求示例 skill 名改为 `and-dev-governance`。

### Removed Capabilities
- `and-local-governance`: 改名为 `and-dev-governance`；采用声明与指针整体迁移到新能力。

## Impact

- **skills/**：`and-local-governance/` → `and-dev-governance/`；交叉引用 `and-integrate/{SKILL.md,references/integration-standards.md}`、`and-verify/{SKILL.md,references/verify-standards.md}`、`and-release/SKILL.md`、`_shared/references/deploy-contract.md`。
- **norms/**：`AGENTS-docs.md`、`AGENTS-glossary.md`、`agents-defaults.yaml`。
- **docs/ + 根**：`ops-skills-manual.md`、`process-vision.md`、`AGENTS.md`。
- **openspec/specs/**：能力改名（REMOVED + ADDED）+ `andops-cli` 示例。
- **.opencode/**：`and update` 重生成 command 与 skills 镜像。
- **不涉及**：`cli/` 代码（目录派生）、`openspec/changes/archive/**`、`dev-notes/**`（历史）。
- **前置**：`cleanup-skill-asset-residue` 先收口（它改动本 skill 的 `references/{norm-extraction,report-template}.md`，改名会移动这些路径）。
