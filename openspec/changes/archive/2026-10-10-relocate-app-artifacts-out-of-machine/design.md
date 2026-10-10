# Design

## Context

动机与范围见 `proposal.md`。本设计固化探索中已确认的归属裁决，并记录连带决策与延后项。相关现状约束（已核实）：

- `and-machine` 仅本仓安装（`metadata.distribute: false`），非-andops 项目无法向机器声明自己的基础镜像清单——这是历史上把 `BASE_IMAGES` 放进机器面的直接原因（`add-machine-env-skill` design D14 gamma）。
- `purge` 现行判据为"命名空间首段不在机器基线清单即删镜像"，`orphans.sh` 把"有 tag 的非基线镜像"显式让给 `purge`（`scripts/reclaim/orphans.sh` 注释）。
- 就绪判定 `checks/check.sh` **不检查基础镜像**（只查 registry 可达），`prepare-base-images` 是 best-effort——故"机器就绪 = 基础镜像已备"本就与实现不符。
- 三件套现有模型的原点是 `分支派生对象 = 目标机工作树 + ns + 镜像 tag`（`AGENTS-deploy.md §四/§八`）；`and-tidy` 经入口 `recycle` 兜底回收。
- `AGENTS-openspec.md §九`：规范（`AGENTS-*.md`）变更不建行为 spec；skill 行为契约才有 spec。

## Goals / Non-Goals

**Goals:**

- 把"应用制品"的两处（基础镜像 seed / 应用镜像选择性删）移出机器面，使 `and-machine` 成为纯机器域。
- 固化原则：**生产与清理同源；机器↔应用跨域只传只读信息**。
- 让预热、清理各归其位（qualify/admit 生产、tidy 清理）。

**Non-Goals:**

- 不改机器供给其余部分（runtime/registry/k8s/监控/buildkit/age）。
- 不引入机器→项目的程序化通道。
- 不实现外仓（myagent）的 `warm` / `prune` 抓手与 Dockerfile 参数化。
- 不迁移 101 上既有 `/var/cache/myagent-prep`。

## Decisions

### D1 基础镜像 seed 移出机器面（机器零应用知识）

删 `lib/baseline.env` 的 `BASE_IMAGES`、`provision/prepare-base-images.sh`、`configure-runtime.sh` 与 `prepare-runtime.sh` 中"源域→本地 registry"的 mirror 派生；保留 registry 载体与 insecure 信任、通用 `docker.io` 加速。

**理由**：`BASE_IMAGES` 是项目 Dockerfile 的 `FROM` 集（换项目即变，`machine-standards.md §三` Q2 判据应落项目面）。
**备选**：机器读项目声明来预热 → 否决：仍耦合，且破坏"机器禁读他仓"。
**连带**：`am_baseline_repos/images` 的"判非基线"用途随之作废（`DEPLOY_IMAGES` 仍供 seed）。

### D2 `purge` 收窄：机器不选择性删应用镜像

`制品销毁` 只清**机器自证对象**：二进制缓存（`CACHE_DIR`）；镜像轴的"非基线命名空间即删"判据作废。悬空镜像（无 tag）仍归 `orphans`（客观垃圾、机器自证）。

**理由**：D14 alpha 只把硬编码前缀换成判据，未改变"机器删应用镜像"这一动作；按命名空间首段判据会令 `library/*` 搭便车、`oven/*` 被删，行为不可预测。
**连带**：撤销 `orphans.sh` 把"有 tag 非基线镜像"让给 `purge` 的口径——应用镜像清理归应用侧（见 D4）。
**备选**：判据收紧到"只动机器自身命名空间" → 否决（错位只是变小，未消除）。

### D3 原则：生产与清理同源；跨域只传只读信息

机器制品：机器生产（provision seed）→ 机器清理（二进制缓存 / 悬空镜像）。应用制品：应用生产 → 应用清理。跨域仅"只读观测"，且交付走**线下报告 + 人**，不建程序化通道。

**理由**：seed（机器生产应用制品）与 purge（机器清理应用制品）是同一不变量的两次违反；该原则同时封住两类错位。

### D4 预热归 qualify/admit；清理与占用分析归 tidy

- `warm`（可选）：入口暴露预热抓手时，`and-qualify` / `and-admit` 于构建前驱动。
- `prune` + 占用分析：`and-tidy` 负责"应用制品 / 缓存占用分析（治理报告新节）"，人工从报告确认后**经入口**清理。
- `and-tidy` **不承担预热**（名字对应职责：tidy = 收敛）。

**理由**：预热是"准备"、清理是"收敛"，两类动作对应两类 skill；tidy 现有 `分支派生对象` 模型锚点是分支，而预热缓存是**项目级缓存**，故归 tidy 的**项目级**审计轨（非分支兜底轨）。

### D5 机器只读占用画像（可选）— 命名空间中立、线下交付

机器可产出 registry 占用画像（非基线命名空间 × tag 数 × 占用）；**不带项目标签、不改任何对象**，供机器岗线下转述给开发岗。是否实施为可选；接口形态（并入只读面 or 独立只读动词）属实现细节。

**理由**：机器作为 registry 主人有跨项目全局视角；只读输出是自己服务的遥测，不构成"机器知道应用"。

### D6 预热镜像落点（A/B）延后为外仓实现细节

"落共享 registry 专属命名空间"还是"落构建机本地 store"，在 D2 之后**不再牵扯机器边界**（机器不删应用镜像），降级为 myagent 侧工程取舍，本仓不定。

### D7 `CACHE_DIR` 去项目字面量

`.opencode/machines/101.env` 的 `CACHE_DIR=/var/cache/myagent-prep` 属机器声明面出现项目派生字面量，改中性名；`machines/README.md` 键清单补齐 `CACHE_DIR` / `REGISTRY_DATA_DIR`。

## Risks / Trade-offs

- **[离线保证语义转移]** 机器供给不再产出基础镜像 → "机器就绪即可离线 build"改由应用自预热保证 → 缓解：写进 `AGENTS-deploy.md` 与 README，避免被当 bug。
- **[purge 收窄留残留]** 机器不再清应用镜像，单次机器复位（不跑 tidy）会留应用镜像 → 缓解：由 `and-tidy` 项目级审计兜底；残留只占空间、不破坏就绪。
- **[跨仓未兑现]** myagent 未暴露 `warm` / `prune` 前，qualify/admit/tidy 只能记「不适用」→ 缓解：规范/标准以"未暴露则跳过、不臆断"承接，不阻断。
- **[在途 change 冲突]** `add-machine-egress-declaration` 同改 `configure-runtime.sh` / `prepare-runtime.sh` → 缓解：本 change 在其后落，或与其合并落地顺序。
- **[副本同步]** `.opencode/skills/and-machine/**`、`.opencode/commands/and-machine.md` 是安装副本 → 由 `check_skill_copy_sync.py` 守护，改动后须同步。

## Migration Plan

1. andops 侧：改 `norms/`（`AGENTS-deploy.md`、`AGENTS-glossary.md`）、共享块（`safety-redlines.md`、`governance-report.md`）、四个 skill 与其 `references/`、机器声明面；同步 `.opencode/` 副本。
2. 规范档案变更走 `skip_specs`（不建 spec）；skill 行为契约按本 change 的 delta 归档合入。
3. 外仓（myagent）：入口 `warm` / `prune` 抓手 + Dockerfile 参数化 + README，另 change 承接。
4. 回滚：纯文本 / skill 脚本变更可 revert；101 上既有 `/var/cache/myagent-prep` 与既有镜像不动，回滚无数据损失。

## Open Questions

- **机器占用画像是否实施、形态如何**：可延后（只读、无副作用）；不改变本 change 的 spec、方案与任务分解。
- **预热镜像落点 A/B**：可延后到外仓 change（见 D6）。
