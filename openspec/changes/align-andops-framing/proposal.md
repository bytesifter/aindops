# Proposal

## Why

产品当前被自己的活跃文档描述成「运维 / DevOps」，而实际在打造的是 **AI-native 产研工具**。这个错位不是措辞洁癖：它把能力清单、路线图与评估口径一起带偏——读者会拿 CI / 运维工具来对标；真正的交付缺口被「运维已建」的印象掩盖；这组 skill 的自身定位也长期挂在错误的环节（生命周期里的「运维」）上。

本次把口径统一到 **产研 / 收口与看管**，让自我描述与实际定位一致。动机来自近期对 skill 效果与产品定位的讨论（见 `dev-notes/requirements/restructure-ops-skills/README.md` 的迭代背景与本 change 的 design）。

## What Changes

- **G1 skill 集口径**：把这组 skill（`and-verify` / `and-integrate` / `and-dev-governance`）从「运维三件套 / 运维类 skill」正名为「**收口与看管**」（收口 = verify/integrate，看管 = governance），并同步其散落称谓。
- **G2 产品品牌口径**：把品牌释义从「AI Native for DevOps」调整为产研口径；`AndOps` 名保留，缩写 `A·N·D` 重新配义为「AI Native Dev」。
- **G3 品牌/口径连带**：CLI 品牌字符串（`cli/package.json`、`cli/src/index.ts`；`cli/dist/index.js` 由构建再生）与 `openspec/config.yaml` 项目上下文中「and-* 审计与运维 skill」的称谓一并纳入。
- **同步副本**：`deploy-contract.md` 在 `skills/` 与 `.opencode/skills/` 各有一份，口径变更需两处同步，避免再产生僵尸副本。
- 纯文案 / 口径变更（含 CLI 品牌字符串源码与 `openspec/config.yaml` 上下文）；**无行为逻辑 / API / 依赖变更**。
- **不改**：生命周期环节「运维」（`docs/process-vision.md` §三/§四/§六）、已发文章（`articles/`）、历史 change 归档（`openspec/changes/archive/`）、历史迭代需求（`dev-notes/requirements/restructure-ops-skills/`，本次保留为历史记录）。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——纯文案口径变更，不改任何 skill 的行为契约。）

> 本 change 无 spec 级行为变更，`.openspec.yaml` 置 `skip_specs: true`。
> 各 skill 的 `SKILL.md` `description` 本 change **不改**（其文本不含「运维」；L1 收紧属另一议题）。

## Impact

- **文档**：`README.md`、`cli/README.md`、`docs/process-vision.md`、`docs/ops-skills-manual.md`、`AGENTS.md`（§二 注）
- **skill 内部契约**：`skills/_shared/references/deploy-contract.md`（+ `.opencode/skills/_shared/references/deploy-contract.md` 副本）
- **CLI 品牌文案**：`cli/package.json`、`cli/src/index.ts`（仅字符串）；`cli/dist/index.js` 由构建再生
- **项目上下文**：`openspec/config.yaml` 的 `context` 中「and-* 审计与运维 skill」称谓
- **不改**：`norms/` 正文、`openspec/specs/`、`articles/`、`openspec/changes/archive/`、历史迭代需求
- **无行为逻辑 / API / 依赖变更**（仅字符串文案与上下文文本）
