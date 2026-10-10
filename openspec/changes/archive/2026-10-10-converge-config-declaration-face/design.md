# Design

## Context

见 `proposal.md - Why`。现状键与消费者（代码 grep 核实）：

- 机器域 `skill` 读：`HOST / SSH_USER / REGISTRY / REGISTRY_REPO / BUILD_HOST / PROXY / PROXY_ENABLE / DNS_SERVERS / K8S_VERSION / HELM_VERSION / CACHE_DIR / REGISTRY_DATA_DIR / MONITOR`
- 应用入口读：`HOST / SSH_USER / REGISTRY / REGISTRY_REPO / BUILD_HOST / PROXY / PROXY_ENABLE / CARRIER / SSH_PASS / PG_* / AMAP_* / GAODE_* / SEED_* / SKILLS_*/MCP_* / REPO_DIR_ON_TARGET / NS_PREFIX`
- 声明面现状：`.opencode/andops.yaml` 的 `active`（机器名）+ `env`（`auto|skip` 适用性）+ `skills.*`；`machines/<active>.env`；`deploy/envs/<env>.{env,secrets.env.age,local.env}`。
- `and-doctor` 引 `machines/README.md` 为「机器键 schema」，但该文件非 CLI 生成、仅 andops 有（下游悬空）；`check.sh` 另有一份 `req/opt/der` 键表（doc/code 两份）。

## Goals / Non-Goals

**Goals：**
- 声明面按域分家（机器层 / 应用层），`active` 归机器层。
- 机器 `≠` 环境，各自来源明确。
- 配置归属判据（按消费者）成规范正文，可在未来机械校验。

**Non-Goals：**
- 不改契约动词语义（归 `slim-deploy-contract-to-seam`）。
- 不合并两命名空间（v3 决定：`machines/` 与 `deploy/` 各自独立）。
- 不做跨面"同键值一致"校验（v3 明确取消）。

## Decisions

### D1 `active` 归机器层

**决策**：`active` 从 `.opencode/andops.yaml` 迁到机器层（`machines/active` 指针文件，内容为机器名）；`andops.yaml` 只留 `env` + `skills.*`。
**理由**：`active` 描述"哪台机器"，属机器域；与应用/技能层的 `env`/`skills` 混层违反领域划分。它是**使用者的选择**，但**归档到机器层**。
**备选**：留在 `andops.yaml`（观察者选择）→ 用户否决（域不纯）。

### D2 机器 / 环境解耦（E2）

**决策**：机器由 `active`（机器层）选；**部署环境**由项目层 `deploy/envs/` 声明，消费方按运行选定；二者可不同。规范「声明面」节定义两个输入。
**理由**：`active` 是机器名，入口 `--env` 是环境名；把二者当同一值会把机器名当环境名（实测失败）。
**备选**：E1 同名（机器==环境）→ 否决（一台机可多环境；且 `active` 已归机器层）。

### D3 配置归属判据 = 按消费者（v3）

**决策**：见 proposal「配置归属判据」。**跨面同名合法、取值可不同；不做一致性校验。**
**理由**：同名可以是不同之物（`PROXY` 机器侧 socks5 / 应用侧 http；A1 下 `HOST` 机器地址 / 应用 localhost）。只守"种类"与"面内 schema"。
**备选**："共享键集合 + 值一致" → 否决（用户指出同名可不同值）。

### D4 机器键 schema 归 and-doctor

**决策**：删 `.opencode/machines/README.md`；schema 移进**可分发**的 `and-doctor`（references）；其事实来源与 `check.sh` 文案改指自身。
**理由**：声明面在每项目创建，但 schema 只落 andops 单仓 → 下游悬空；schema 应随**可分发的判定者**走。

### D5 配置收敛动作

**决策**：删默认别名 `deploy/.env`；个人覆盖合为一处 `*.local.env`；种类归位（密钥只进 `*.age`、`NS_PREFIX` 进 `local`）；删 `REPO_DIR_ON_TARGET`；`machines/` 与 `envs/` 面内 schema 补齐 / 统一（`K8S_VERSION` / `REGISTRY_DATA_DIR` / `DNS_SERVERS`），补缺 `115.env`。
**理由**：`deploy/.env` 是第二默认易歧义；种类混放是安全风险；面内 schema 不齐导致 and-doctor 误判。

## Risks / Trade-offs

- [迁 `active` 触碰 and-machine（它曾默认读 active）] → 由 `relocate-machine-boundary-authority` 先使 and-machine 与 active 解耦。
- [`machines/active` 与 `*.env` 同目录，glob 误读] → 指针文件用无扩展名 `active`；`machines/*.env` glob 不受影响；README 说明。
- [下游项目仍引用 `machines/README.md`] → schema 归 and-doctor 后，文档引用一并改；`and-doctor` 可分发，下游可得。
- [两 change 在 §二 同段改动冲突] → 与 `slim-deploy-contract-to-seam` 协调提交顺序。

## Migration Plan

1. 本仓：迁 `active` → `machines/active`；删 `README.md`；补规范「声明面」+「配置归属判据」；改 and-doctor schema + `check.sh`；三件套口径。
2. 外仓（参照实现要求，另 change）：配置种类归位 / 删别名 / schema 补齐。
3. 回滚：纯文本 + 配置布局，`git revert`。

## Open Questions

- 部署环境名的**缺省**来源（消费方不显式传时）——留待落地时按项目约定确定；不影响本 change 的声明面结构。
