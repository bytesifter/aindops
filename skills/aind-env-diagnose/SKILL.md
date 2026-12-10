---
name: aind-env-diagnose
version: 0.1.3
description: "项目五面只读诊断（执行入口=当前项目，可分发）：对配置（声明面根 / 机器声明面 / 项目层面 deploy 配置）· skill（工具面 / 副本 / 漂移）· 机器（环境就绪经入口 check --json + 机器底座只读转述）· 项目实现（入口契约可观测形态）· 制品（镜像清单与命名）逐面产出绿 / 红 / 跳过 + 原因，并出就绪度报告（`--json` 机器读面）。只读：不修复、不整备、不动机器。当用户要求检查项目配置与就绪、aind init/update 后上手诊断时使用。反触发：配置修复（走 aind-env-fix）、制品预热与缺失声明生成（走 aind-env-warm）、机器供给 / 修复 / 回收（走 aind-machine-provision）、机械安装 / 更新（走 aind CLI）、部署环境诊断（走 aind-feature-qualify / aind-feature-admit / aind-env-tidy）。"
metadata:
  requires:
    bins: [bash, ssh, git]
---

# aind-env-diagnose 项目五面诊断（只读 · 执行入口=当前项目）

本 skill 是**项目智能诊断器**的唯一入口：只读五面诊断 + 就绪度报告。它站**机械层之上**、只做**智能判定**，不修复、不整备。

**执行入口**：**当前项目**（源仓库或下游项目均可，可分发）。
**作用对象**：当前项目的**五个面**——配置 / skill / 机器 / 项目实现 / 制品。
**标准权威源**：`references/readiness-standards.md`（本 skill 只执行其诊断段：§二 / §三 / §六）。

## 执行入口

**当前项目**（源仓库或下游项目均可，可分发）。诊断在项目根执行；机器面经**入口就绪读面**（`check --json`）判定，须在**目标机 worktree 内**执行方可取得 JSON（执行机非目标机 → 位置态跳过，见停止）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `diagnose` | 能力 | 环境.项目 | observe→assess | — | — | declaration, readiness |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 作用对象（五面 · 诊断宽）

| 面 | 只读诊断内容 |
|----|--------------|
| 配置 | `声明面根`（`aindops.yaml` / `exec-env.local.env` / manifest / 副本）· 机器声明面 `machines/<m>.env` 与 `machines/active`（判据 `./norms/flow/AGENTS-deploy.md` §九）· 项目层面 `deploy/envs/<env>.env` 与 `deploy/project.yaml` |
| skill | 工具面 / 副本一致性 / 版本漂移 |
| 机器 | 环境就绪（**只读**，经入口 `check --json` 就绪读面；未产出 JSON → 位置态跳过）· 机器底座（**只读转述** `aind-machine-provision check`；仅 aindops，下游 SKIP） |
| 项目实现 | 入口契约的**可观测形态**（判据 `./norms/flow/AGENTS-deploy.md` §三；入口存在 / 标准动词具备 / 就绪读面形态） |
| 制品 | 镜像清单（Dockerfile `FROM` ∪ 部署清单 `image`）齐备性 / 命名合规 |

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `json` | 可选 | `off` | 布尔 | skills/_shared/scripts/env-ready/check.sh --json | 取声明默认 |

- `json`：输出机器可读就绪度报告


## 安全红线（永久 · 不随档位放宽）

- **只读**：诊断不发任何写动作；[禁止] 修复 / 整备 / 生成声明（分别走 `aind-env-fix` / `aind-env-warm`）。
- [禁止] **机器写**动作（供给 / 修复 / 回收 → `aind-machine-provision`）。
- [禁止] **改实现**（`deploy/*` 脚本语义 → 项目自身）；[禁止] 重复机械安装动作（→ `aind` CLI）。
- [禁止] 直连集群 / 机器执行**写**动作；[禁止] 判运行态（归 ops 三件套 / `aind-machine-provision`）。
- 共享块见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 需要做的事（义务）

- **[义务] 只读五面诊断**：配置 / skill / 机器 / 项目实现 / 制品。逐面产出**绿 / 红 / 跳过 + 原因**。机器面经**就绪读面**（入口 `check --json`）判**环境就绪**（含应用 / 镜像）；入口**未产出** JSON（执行机非目标机）→ **跳过（位置态）** + 引导「须在目标机 worktree 内执行」，[禁止] 记为未就绪红项。机器面另 [必须] **只读转述**机器底座（`aind-machine-provision check`；仅 aindops，下游 SKIP），[禁止] 重新判定 / 动写。
- **[义务] 语义判定**：适用性（读声明 `env`，[禁止] 存在性推断）、自洽（`active` ↔ `machines/<active>.env`）、机器键 schema。
- **[义务] 产出就绪度报告**（人读；`--json` 机器读面），含逐面状态、原因、整体结论与 `env` 声明、红项**下一步引导**（修复 → `aind-env-fix` / 整备 → `aind-env-warm` / 人工）。

## 停止（目标塌）

- 源仓库指针**不可达** → 记「源不可达，跳过源比对」；其余失败**记账 + 继续到出报告**。
- 就绪面**位置态**（执行机非目标机，入口未产出 JSON）→ **跳过 + 引导**「须在目标机 worktree 内执行」，[禁止] 记为未就绪红项。
- 标准未覆盖某对象 → 停、不臆断。

## 标准驱动

- 五面诊断阶梯、语义判据（适用性 / 自洽 / 机器键 schema）、源可达性两级口径 [必须] 运行时引用 `references/readiness-standards.md`（skill 内部唯一权威）。
- 机器域边界指针引用 `./skills/aind-machine-provision/references/machine-standards.md`（复述即违规）。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/env-ready/check.sh` | **只读**五面判定（配置 / skill / 机器 / 项目实现 / 制品 + `--json`） |

用法：`bash ./skills/_shared/scripts/env-ready/check.sh [--repo <路径>] [--json]`

## 反触发

- 配置修复（缺补 / 错正）→ `aind-env-fix`。
- 制品预热 / 生成缺失声明 → `aind-env-warm`。
- 机器供给 / 修复 / 回收 → `aind-machine-provision` / `aind-machine-repair` / `aind-machine-retire`（本 skill 只读转述其 `check` 结论）。
- 机械安装 / 更新 / 回滚 → `aind` CLI。
- `deploy/*` 实现缺陷 → 项目自身；本 skill 只读诊断形态。
- 制品清理 → `aind-env-tidy`（经入口 `prune` · 人工确认）。
- 收口 / 集成 / 看管 / 废弃 → `aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`。
- 文档体系 / 实现自洽审计 → `aind-norm-audit` / `aind-implementation-audit` / `aind-design-audit`。

## 与共享模块的协作边界

- **机器面**：经**入口读面**（`check --json`）与机器域 skill（只读转述其 `check` 结论）协作，[禁止] 直连集群 / 机器执行写动作。
- **机械动作**（装文件 / 删退役 / 刷指针）归 `aind` CLI；**机器写动作**归机器域 skill。
- 共享块见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。
