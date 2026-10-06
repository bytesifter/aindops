# Tasks

> 交付物：把 skill/能力/命令名 `and-local-governance` → `and-dev-governance`，源与能力改净，历史不动，CLI 零改动。设计见 `design.md`。
> **前置**：`cleanup-skill-asset-residue` 先收口（它改动本 skill 的 `references/`）。
> 历史（`openspec/changes/archive/**`、`dev-notes/**`）保留旧名，不在本 change 范围。

## 1. skill 目录与自身改名

- [x] 1.1 `git mv skills/and-local-governance skills/and-dev-governance`；改 `skills/and-dev-governance/SKILL.md` 的 `name: and-dev-governance` 与 `description`（点明 `dev` = 开发环境，非 dev 分支）。验证：目录名为 `and-dev-governance`；SKILL.md 无旧 `name`
- [x] 1.2 改 `skills/and-dev-governance/references/governance-standards.md` 内对旧名的自指（标题/正文）。验证：该文件内无 `and-local-governance` 残留

## 2. 交叉引用与规范/文档

- [x] 2.1 改其它 skill 源引用：`skills/and-integrate/{SKILL.md,references/integration-standards.md}`、`skills/and-verify/{SKILL.md,references/verify-standards.md}`、`skills/and-release/SKILL.md`、`skills/_shared/references/deploy-contract.md`。验证：这些文件内无旧名
- [x] 2.2 改规范：`norms/AGENTS-docs.md`、`norms/AGENTS-glossary.md`、`norms/agents-defaults.yaml`。验证：无旧名
- [x] 2.3 改文档与根：`docs/ops-skills-manual.md`、`docs/process-vision.md`、`AGENTS.md`。验证：无旧名

## 3. OpenSpec 能力与 CLI 重生成

- [x] 3.1 核对 OpenSpec deltas 已就位：`specs/and-local-governance/spec.md`（REMOVED）、`specs/and-dev-governance/spec.md`（ADDED + Purpose）、`specs/andops-cli/spec.md`（MODIFIED 示例）；`.openspec.yaml` 含 `retire_capabilities: true`。验证：`openspec validate rename-local-governance-to-dev-governance` 通过
- [x] 3.2 跑 `and update`（源仓库场景）重生成 `.opencode/commands/` 与 `.opencode/skills/`。验证：生成 `and-dev-governance.md` 与 `.opencode/skills/and-dev-governance/`；旧 `and-local-governance.md` 与 `.opencode/skills/and-local-governance/` 被 prune

## 4. 整体回归

- [x] 4.1 全仓 grep `and-local-governance`：**活内容（skills / norms / docs / AGENTS）归零**；`openspec/changes/archive/**`、`dev-notes/**` 历史可保留；**主 spec（`openspec/specs/and-local-governance` 退役 + `andops-cli` 示例）由本 change 的 delta 在归档时收敛**，不作 apply 硬判。验证：`git grep` 结果只落历史路径与主 spec（归档目标）
- [x] 4.2 镜像与校验（apply 可达部分）：`skills/` 与 `.opencode/skills/` 逐字一致；`openspec validate rename-local-governance-to-dev-governance` 通过。（`openspec list --specs` 的旧→新由**归档**兑现：`and-dev-governance` 出现、`and-local-governance` 退役，属归档阶段结果。）
