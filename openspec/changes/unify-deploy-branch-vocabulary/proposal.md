# Proposal

## Why

仓库内部署身份词并存：规范、glossary、docs、`and-admit` / `and-qualify` / `and-tidy` 用「**分支 / 分支派生 / --branch**」，而 `and-discard`（SKILL + standards）与 `governance-report` 模板仍是「**seed / seed 派生 / --seed**」。根因是 `62a6a17`「在 v2.0 上重放 seed→分支」只改了一部分文件，漏网未同步。同名对象两种叫法违反 `../AGENTS.md` §六.7 主题单一权威；且外仓 myagent 实现的是 `--seed`，与规范 / skill 的 `--branch` 对不上，调用即失败。`seed` 还与部署入口的「播种」语义（`seed` 动词 / `SEED_DEFAULTS`）撞名。

## What Changes

- **统一身份词为「分支 / 分支派生 / `--branch`」**：消费方只传 `分支`，入口派生「目标机工作树 + 命名空间 `ns` + 镜像 tag」三对象。
- **补完 replay 漏网**：`skills/and-discard/SKILL.md`、`skills/and-discard/references/discard-standards.md`、`skills/_shared/templates/governance-report.md` 的 `seed / seed 派生 / --seed` 全部改为 `分支 / 分支派生 / --branch`。
- **副本同步**：`.opencode/skills/**` 与 `skills/**` 逐字一致。
- **非目标（外仓）**：myagent 的 `--seed` → `--branch` 改名归 change `migrate-myagent-deploy-entry`（外仓，见本仓 `converge-config-declaration-face` 的参照实现要求），本 change 不实现。
- 纯改名，**不改契约语义**（不新增 / 不删除动词，不改 `ns` 合成规则）。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本仓约定：skill 行为正文在 `references/`，纯改名不产生 spec delta；本 change 置 `skip_specs: true`，与 `deploy-target-local-git-supply` 先例一致。）

## Impact

- **skill**：`skills/and-discard/SKILL.md`、`skills/and-discard/references/discard-standards.md`
- **共享**：`skills/_shared/templates/governance-report.md`
- **副本**：`.opencode/skills/and-discard/**`、`.opencode/skills/_shared/templates/governance-report.md`
- **跨仓依赖（非本 change）**：myagent `deploy/deploy.sh` 的 `--seed` → `--branch`；msg 见 `migrate-myagent-deploy-entry`
- **不动**：`openspec/changes/archive/**`、`dev-notes/**` 历史、`norms/AGENTS-deploy.md`（本就用「分支」）
