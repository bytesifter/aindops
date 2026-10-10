# Proposal

## Why

规范 §七① 引用「缺**活跃环境声明**」，却从不定义这个声明面。而 `and-qualify` / `and-admit` / `and-tidy` 的 `SKILL.md` 把「活跃环境」等同于 `.opencode/andops.yaml` 的 `active`——但 `active` 是**机器名**，入口 `--env` 要的是**部署环境名**，二者不是一回事：实测把机器名当环境名传给入口 → `envs/<机器名>.env` 不存在 → 失败。此外：**① 混层**：`active`（机器概念）与 `env`（应用层适用性）、`skills.*` 同处 `andops.yaml`；**② 悬空权威**：`machines/README.md` 是一份**跨项目**机器键 schema，却只存在于 andops 单仓，而被**可分发**的 `and-doctor` 引用（下游项目引用到不存在的文件）；**③ 配置错位**：密钥键出现在非密 `envs/example.env`、`NS_PREFIX`（个人项）出现在入库 `env`、`REPO_DIR_ON_TARGET`（作废）残留、面内 schema 不齐（`K8S_VERSION` / `REGISTRY_DATA_DIR` / `DNS_SERVERS` 声明与实际不一致、缺 `115.env`）。

## What Changes

- **声明面分家**：`active`（"哪台机器"——使用者执行 skill 时的选择）从 `.opencode/andops.yaml` **迁到机器层** `machines/`；`andops.yaml` 只留应用 / 技能层（`env` 适用性 + `skills.*`）。
- **机器与环境解耦（E2）**：机器由 `active`（机器层）选；**部署环境**由项目层（`deploy/envs/`）另行声明，消费方按运行选定——两者是**不同输入**，规范补「声明面」节明确各自来源。
- **配置归属判据进规范（按消费者）**：
  - 仅机器域 skill 消费 → `.opencode/machines/<machine>.env`；
  - 仅应用入口消费 → `deploy/envs/<env>.env`；
  - 双方都出现 → **各写各的**（同键名含义 / 取值**可不同**，不做跨面一致性校验）；
  - 密钥随所在面进 `*.secrets.env.age`；个人项进 `*.local.env`；
  - **只守两条**：① 种类（非密 / 密钥 / 个人）不许混；② 面内 schema 齐。
- **机器键 schema 归位**：删 `.opencode/machines/README.md`；schema 归**可分发**的 `and-doctor`（其事实来源、`check.sh` 文案改指自身）。
- **配置收敛**：删默认别名 `deploy/.env`；个人覆盖合为一处；种类归位（密钥只进 `*.age`、`NS_PREFIX` 进 `local`）；删 `REPO_DIR_ON_TARGET`；面内 schema 补齐并统一。
- **三件套口径修正**：`SKILL.md` 的「活跃环境取 `active`」改为「机器取 `active`；部署环境另取」。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本仓约定：skill 行为变更只维护在 `references/`，`openspec/specs` 保留采用声明与指针；`skip_specs: true`。）

## Impact

- **规范**：`norms/AGENTS-deploy.md`（补「声明面」节 + 「配置归属判据」）
- **声明面**：`.opencode/andops.yaml`（active 迁出）、`.opencode/machines/`（新增 `active` 指针、删 `README.md`）
- **skill**：`skills/and-doctor/**`（schema 自负、事实来源、`check.sh`）、`skills/and-qualify|and-admit|and-tidy/SKILL.md`
- **配置**：项目 `deploy/envs/`（种类归位、补缺、删别名）、`.gitignore`
- **副本**：`.opencode/skills/**`
- **依赖**：`slim-deploy-contract-to-seam`（判据口径先落规范）
- **外仓参照**：myagent 侧配置归位随 `migrate-myagent-deploy-entry` 落地
