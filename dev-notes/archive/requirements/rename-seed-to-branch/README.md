# 迭代需求：rename-seed-to-branch

> 本迭代把开发/测试机部署接口的**把手** `seed` 统一为 **`分支`**（CLI `--seed` → `--branch`）。`seed` 实为"被部署分支"的别名——规范重、实现轻（`myagent/deploy/deploy.sh` 里 `SEED_NAME` 仅一处功能用法：推导 ns）。改动覆盖 andops 侧文本：`norms/AGENTS-deploy.md`、`norms/AGENTS-glossary.md`、根 `AGENTS.md` 路由表、三件套 `references/*-standards.md` 与 `SKILL.md`、`skills/_shared/templates/`、`docs/`。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `rename-seed-to-branch` 引用本文档。
> 最后更新：2026-10-08

## 一、外仓承接项（myagent）

> 本 change 只改 andops 侧文本；以下属 `D:\code\myagent`（外仓）的实现范围，供其自身 change（`slim-machine-from-deploy` 等）承接。

- **入口 CLI `--seed` → `--branch`**：`myagent/deploy/deploy.sh` 的全局 `--seed` 更名为 `--branch`；ns 推导改为 `ns = <NS_PREFIX>-<branch>`。
- **目标机工作树路径为分支纯函数**：由固定 `REPO_DIR_ON_TARGET=/root/myagent` 改为 `~/.andops/worktrees/<project>/<分支>` 纯函数，使 `recycle --branch` 无需额外路径即可定位。**BREAKING**：存量 env 的 `REPO_DIR_ON_TARGET` 语义需迁移。
- **归属**：`myagent` 外仓。本 change 与其无跨仓硬门控（改动为措辞对齐，接口语义不变）。

## 二、非目标

- 不改任何实现（`deploy.sh`、脚本）：本 change 只改 andops 侧规范 / 文档 / skill 行为标准文本。
- 不改 `SEED_*` / `seed.sql` / "播种" 等**应用域**语义（演示集播种），与本把手无关。

## 三、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `rename-seed-to-branch` 的 `proposal.md` / `design.md` 引用本文档。
- 部署接口权威：`norms/AGENTS-deploy.md`。
