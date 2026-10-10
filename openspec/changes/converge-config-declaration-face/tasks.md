# Tasks

## 1. 声明面分家（机器层 / 应用层）

- [x] 1.1 新增 `.opencode/machines/active`（内容 = 机器名，从 `andops.yaml` 迁入）
- [x] 1.2 从 `.opencode/andops.yaml` 删除 `active`；保留 `env` + `skills.*`；更新文件头注释
- [x] 1.3 删 `.opencode/machines/README.md`

## 2. 规范：声明面 + 配置归属判据

- [x] 2.1 `norms/AGENTS-deploy.md` 新增「声明面」要点：机器（`machines/active` → `machines/<machine>.env`）与部署环境（项目 `deploy/envs/`）是两个输入；`env` 仅表环境层适用性
- [x] 2.2 新增「配置归属判据（按消费者）」正文：仅 skill → `machines/`；仅应用 → `deploy/`；都出现 → 各写各的（同名可不同值）；密钥随面进 `*.age`；个人进 `*.local`；只守种类 + 面内 schema
- [x] 2.3 §七①「缺活跃环境声明」表述按 D2 修正

## 3. and-doctor：schema 自负

- [x] 3.1 `skills/and-doctor/references/doctor-standards.md`：机器键 schema 落本文件；事实来源顺序去 `machines/README.md`
- [x] 3.2 `skills/and-doctor/scripts/checks/check.sh`：报错文案去 `machines/README.md`；机器 schema 删 `CARRIER`；补 `K8S_VERSION` / `DNS_SERVERS` 等并统一

## 4. 三件套口径

- [x] 4.1 `skills/and-qualify|and-admit|and-tidy/SKILL.md`：「活跃环境取 `active`」改为「机器取 `active`；部署环境另取」；`check --env <活跃环境>` 表述修正

## 5. 配置收敛（本仓 + 参照要求）

- [x] 5.1 `.gitignore` 调整（`machines/active` 入库；`*.local.env` 仍忽略）
- [x] 5.2 本仓 `.opencode/machines/101.env` 面内 schema 复核（`DNS_SERVERS` / `K8S_VERSION` 等是否齐）
- [x] 5.3 记录"参照实现要求"（外仓 myagent）：删 `deploy/.env` 别名、种类归位、补 `115.env`、`REPO_DIR_ON_TARGET` 删除

## 6. 副本与验收

- [x] 6.1 同步 `.opencode/skills/**`；跑 `check_skill_copy_sync.py`、`check_declaration_keys.py`
- [x] 6.2 跑 `and-doctor` 自检（`scripts/checks/check.sh`）确认 L2/L3 对 `machines/active` 仍绿
- [x] 6.3 复核：`andops.yaml` 无 `active`；`machines/` 无 `README.md`；规范含「声明面」「配置归属判据」
