# 参照实现要求（外仓 myagent）

本 change（`converge-config-declaration-face`）只改本仓（andops）的声明面 / 配置归属判据 / and-doctor schema。
以下属 **外仓 `D:\code\myagent`** 的参照实现落地范围，由外仓 change `migrate-myagent-deploy-entry` 承接；本 change 不实现。

## 一、声明面 / 配置归属（对齐本仓规范 §九）

- **`active` 归机器层**：`.opencode/machines/active`（内容 = 机器名）；`.opencode/andops.yaml` 只留 `env`（适用性）+ 项目侧键。
- **机器 ≠ 环境**：机器由 `machines/active` 选；部署环境由 `deploy/envs/<env>.env` 另取（入口 `--env`）；不要求同名 / 同数。
- **配置归属（按消费者）**：机器键进 `machines/`，应用键进 `deploy/envs/`；跨面同名合法、取值可不同；只守「种类」与「面内 schema」。

## 二、配置种类归位

- **密钥只进密钥文件**：`envs/example.env` 删密钥键占位（`SSH_PASS` / `*_API_KEY` / `GAODE` / `AMAP` / `SKILLS_SSH_KEY` / `MCP_SSH_KEY`）；密钥项只在 `*.secrets.env.age`。
- **个人项只进 local**：`NS_PREFIX` 从入库 `env` 移到 `*.local.env`。
- **删默认别名** `deploy/.env`；**删除** `REPO_DIR_ON_TARGET`（A1 后作废）。
- **补缺**：`deploy/envs/115.env`（base）。
- **面内 schema 齐**：`machines/<m>.env` 与 `envs/<env>.env` 的键集统一；`machines/` 面按 and-doctor §三 C 的 schema（禁填 `CARRIER` 等应用键）。

## 三、与执行模型迁移的关系

执行模型（入口本地化 / 回收 / rev tag / `check --json`）的迁移要求见 change `migrate-myagent-deploy-entry` 的 proposal / design；本文件只补**配置面**要求。
