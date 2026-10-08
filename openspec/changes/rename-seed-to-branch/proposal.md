# Proposal

## Why

`norms/AGENTS-deploy.md §四` 与收口三件套（`and-qualify` / `and-admit` / `and-tidy`）以 `seed` 指代"被部署的分支"，并围绕它编写了"seed 派生三对象（目标机工作树 + ns + 镜像 tag）同生共死"的概念包装。但实现侧 `seed` 的用法极轻——`myagent/deploy/deploy.sh` 中 `SEED_NAME` 全仓**只有一处功能用法**（推导 k8s namespace），目标机工作树路径仍是固定 `/root/myagent`、镜像 tag 仍绑定 `Chart.appVersion`。也就是：**规范重、实现轻**，`seed` 实质是"分支名"的一个玄学别名。这已造成团队理解障碍（"为什么要强调种子这个概念"），并将拖累即将设计的机器域 skill（其标准要按把手措辞）。

现在做，是因为机器域 skill（`add-machine-env-skill`）的标准文件要引用同一把手；先前统一措辞，避免新 skill 一起背着 `seed` 概念落地。

## What Changes

- **`seed` → `分支`（CLI `--seed` → `--branch`）**：连带改写 `norms/AGENTS-deploy.md` §三（provision/recycle/清单）、§四（章节名"git 级身份与 seed" → "git 级身份与分支"）、§五（目标机目录约定）、§六（共享值/本地域）、§八（清理归属）。
- **删"seed 概念"包装**：把"seed 派生三对象"降述为一句陈述——**一个 `(项目, 分支)` 在目标机对应 一工作树 + 一 ns + 一 tag**；保留派生的**纯函数不变式**（目标机工作树路径/`ns` 为分支的纯函数，`recycle` 无需额外路径即可定位、幂等）。
- **同步非 norm 文本**：`norms/AGENTS-glossary.md`、`skills/{and-qualify,and-admit,and-tidy}` 的 `references/*-standards.md` 与 `SKILL.md`、`docs/ops-skills-manual.md`、`docs/process-vision.md`、`.opencode/skills/` 分发副本。
- **不改行为**：部署契约（`provision` / `recycle` / `check --json` / 清单 `--json` / 就绪三态 / 清理归属）**语义不变**，只换词与去除概念包装。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- 无。

> 本 change 为**纯规范 / 措辞变更**：按 `AGENTS.md §六.9`，规范内容（`AGENTS-*.md`）变更走 `skip_specs`，不建行为 spec；skill 行为契约 spec（`openspec/specs/and-*`）为**指针式**且自带"行为标准变更不同步 spec"条款，故本 change 不产生任何 spec delta（`.openspec.yaml` 置 `skip_specs: true`）。

## Impact

- **规范**：`norms/AGENTS-deploy.md`（§三/§四/§五/§六/§八）、`norms/AGENTS-glossary.md`（"部署接口规范"与"seed 派生三对象"两条）。
- **skill 行为标准**：`skills/and-qualify/references/verify-standards.md`、`skills/and-admit/references/integration-standards.md`、`skills/and-tidy/references/governance-standards.md`、`skills/*/SKILL.md`；分发副本 `.opencode/skills/*`（由 CLI `and update` 同步）。
- **团队文档**：`docs/ops-skills-manual.md`、`docs/process-vision.md`。
- **实现侧（外仓）**：入口 CLI `--seed` → `--branch` 与"目标机工作树路径为分支纯函数"的落地属 `myagent`（外仓），随其自身 change 承接；本 change 只改 andops 侧文本。
- **不涉及**：`openspec/specs/`、`deploy.sh` 任何实现、机器域能力。
