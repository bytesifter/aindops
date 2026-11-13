---
name: and-env-ready
version: 0.8.1
description: "AndOps 项目智能诊断与配置自理（执行入口=当前项目，可分发，AI 智能判定）：对当前项目做只读五面诊断——配置（声明面根 声明 / 机器声明面 machines/ / 项目层面 deploy/ 配置与 deploy/project.yaml）· skill（工具面 / 漂移）· 机器（环境就绪，经入口就绪读面 + 机器底座只读转述）· 项目实现（入口契约的可观测形态）· 制品（镜像清单齐备与命名）——并对配置问题做智能修复（缺补 / 错正，经确认 · 幂等 · 复检为绿），提供整备（经入口驱动制品预热 warm + 生成缺失声明）与就绪度报告，使其他 and-* skill 与项目入口可用。当用户要求检查 / 修复 AndOps 在本项目的配置与就绪、或 and init/update 后上手时使用。反触发：部署环境诊断 / 引导（走 and-feature-qualify / and-feature-admit / and-env-tidy）、机器供给 / 修复 / 回收（走 and-machine-manage）、机械安装 / 更新 / 回滚（走 and CLI）、实现缺陷修复（走项目自身）、制品清理（走 and-env-tidy）、文档体系 / 实现自洽审计（走 and-*-audit）、普通 git 操作。"
metadata:
  requires:
    bins: [bash, ssh, git]
---

# and-env-ready 项目智能诊断与配置自理（执行入口=当前项目 · 可分发）

本 skill 是**项目智能诊断器**的唯一入口：**诊断宽**（五面 · 只读）· **修复窄**（仅配置问题）· **整备**（经入口驱动 + 生成缺失声明）。它站**机械层之上**、只做**智能判定与整备**，使 `and init` / `and update` 之后的项目从"已安装"推进到"已配置、就绪、其他 and-* skill 与项目入口可用"。

**执行入口**：**当前项目**（源仓库或下游项目均可，可分发）。
**作用对象**：当前项目的**五个面**——配置 / skill / 机器 / 项目实现 / 制品。
**标准权威源**：`references/readiness-standards.md`（skill 内部唯一权威，随 skill 分发）。

## 执行入口

**当前项目**（源仓库或下游项目均可，可分发）。诊断在项目根执行；机器面经**入口就绪读面**（`check --json`）判定，须在**目标机 worktree 内**执行方可取得 JSON（执行机非目标机 → 位置态跳过，见停止）。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `diagnose` | 能力 | 环境.项目 | observe→assess | — | — | declaration, readiness |
| `fix` | 能力 | 环境.项目 | observe→prepare | — | — | declaration, readiness |
| `warm` | 能力 | 环境.项目 | execute | — | — | declaration, readiness |


## 作用对象（五面 · 诊断宽）

| 面 | 只读诊断内容 |
|----|--------------|
| 配置 | `声明面根`（`andops.yaml` / `exec-env.local.env` / manifest/副本）· 机器声明面 `machines/<m>.env` 与 `machines/active`（判据 `./norms/AGENTS-deploy.md` §九）· 项目层面 `deploy/envs/<env>.env` 与 `deploy/project.yaml` |
| skill | 工具面 / 副本一致性 / 版本漂移 |
| 机器 | 环境就绪（**只读**，经入口 `check --json` 就绪读面；未产出 JSON → 位置态跳过）· 机器底座（**只读转述** `and-machine-manage check`；仅 andops，下游 SKIP） |
| 项目实现 | 入口契约的**可观测形态**（判据 `./norms/AGENTS-deploy.md` §三；入口存在 / 标准动词具备 / 就绪读面形态） |
| 制品 | 镜像清单（Dockerfile `FROM` ∪ 部署清单 `image`）齐备性 / 命名合规 |

## 对象边界（每面只有一个判者）

```
  面       对象                          诊断 / 修复
  配置     声明面根 + 机器声明面 + 项目层面  and-env-ready（本 skill）——诊断 + 修复（仅配置问题）
  skill    工具面 / 副本 / 漂移           and-env-ready——诊断（修复 = 机械安装，归 and CLI）
  机器     机器底座（runtime/k8s/…）       and-machine-manage——诊断 + 修复；readiness 只读诊断环境就绪（经入口 `check --json`）+ 只读转述 `and-machine-manage check`（仅 andops）
  项目实现 deploy/* 实现（语义）           项目自身——readiness 只读诊断形态、[禁止] 改实现
  制品     应用制品（镜像）                入口——预热；readiness 判缺口 + 经入口驱动 warm；清理由 and-env-tidy
```

- **机械动作归 `and` CLI**：装文件 / 删退役 / 刷指针（固定、确定、幂等）。
- **机器写动作归 `and-machine-manage`**：机器供给 / 修复 / 回收。
- **本 skill**：**诊断宽**（五面，只读）+ **修复窄**（仅**配置问题**：缺补 / 错正，写声明）+ **整备**（经入口驱动 `warm` / 生成缺失声明）。**线画在性质，不在文件位置**——**配置问题**（缺键 / 错值 / 错位 / 不自洽）可修；**能力问题**（实现缺陷 / 运行态缺陷）只**报告 + 引导**，[禁止] 改实现 / [禁止] 动机器。

## 能力边界（诊断宽 · 修复窄 · 不修能力）

- **诊断**（只读）：五面皆可看；机器与项目实现**只读诊断其可观测形态**。
- **修复**（写）：仅**配置问题**（缺补 / 错正）；[禁止] 修**能力问题**（实现 / 运行态缺陷 —— 因不懂 `deploy/` 实现）。配置修复 [必须] 经确认 · 幂等 · 复检为绿 · [禁止] 覆盖项目已有值。
- **整备**：红项 [必须] 经**入口**驱动（制品预热 `warm`、就绪读面 `check`）；并生成缺失的**本机 / 项目声明**。

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `profile` | 操作档：`apply`（自检 + 智能修复，经确认）/ `report-only`（只自检、只出报告） | `apply` |
| `json` | 输出机器可读就绪度报告 | `off` |

## 安全红线（永久 · 不随档位放宽）

- 诊断**只读**；[禁止] **机器写**动作（供给 / 修复 / 回收 → `and-machine-manage`）。
- [禁止] **改实现**（`deploy/*` 脚本语义 → 项目自身）；[禁止] 重复机械安装动作（拷贝 / 删除 skill、刷指针 → `and` CLI）。
- **修复白名单**（唯一可写面）：`<声明面根>/andops.yaml`、`<声明面根>/machines/<machine>.env`、`<声明面根>/machines/active`、`<声明面根>/exec-env.local.env`、`deploy/project.yaml`、`deploy/envs/<env>.env`；[禁止] 写白名单外任何文件、[禁止] 覆盖项目已有值。
- **只读诊断**机器与项目实现（形态）；[禁止] 直连集群 / 机器执行**写**动作；[禁止] 判运行态（归 ops 三件套 / `and-machine-manage`）。
- [禁止] 跨项目读其他项目仓的机器配置；**制品清理**归 `and-env-tidy`（经入口 `prune` · 人工确认），本 skill **不清理**。
- 破坏性动作一律不做——交 `and-machine-manage` / 入口（用户输入驱动）。

（共享块见 `../_shared/references/safety-redlines.md`；运行时基础定义见 `../_shared/references/base-definition.md`（含 §五 执行环境声明）。）

## 需要做的事（义务）

- **[义务] 只读五面诊断**：配置 / skill / 机器 / 项目实现 / 制品。逐面产出**绿 / 红 / 跳过 + 原因**。机器面经**就绪读面**（入口 `check --json`）判**环境就绪**（含应用 / 镜像）；入口**未产出** JSON（执行机非目标机）→ **跳过（位置态）** + 引导「须在目标机 worktree 内执行」，[禁止] 记为未就绪红项、不自行动机器。机器面另 [必须] **只读转述**机器底座（`and-machine-manage check`；仅 andops，下游 SKIP），[禁止] 重新判定 / 动写。
- **[义务] 语义判定**：适用性（读声明 `env`，[禁止] 存在性推断）、自洽（`active` ↔ `machines/<active>.env`）、机器键 schema。
- **[义务] 智能修复（仅配置问题）**：对红项，AI 读项目与机器 schema → **生成 / 修正**声明（白名单内 · 经确认 · 幂等）；**复检为绿**才算"配置完成"，仍红 → 停下交人。能力问题只报告 + 引导。
- **[义务] 整备**：红项 [必须] 经**入口**驱动（`warm` / `check`），[禁止] 自行推镜像 / 动机器；缺失声明（`machines/active`、`deploy/project.yaml`）**生成**之。
- **[义务] 产出就绪度报告**（人读；`--json` 机器读面），含逐面状态、原因、整体结论与 `env` 声明、红项**下一步引导**（诊断 / 修复 / 人工）。

## 停止（目标塌）

- 源仓库指针**不可达** → 记「源不可达，跳过源比对」；其余失败**记账 + 继续到出报告**。
- 就绪面**位置态**（执行机非目标机，入口未产出 JSON）→ **跳过 + 引导**「须在目标机 worktree 内执行」，[禁止] 记为未就绪红项。
- 复检仍红 / 语义存疑 / 遇能力问题（无修复能力） → **报告 + 引导**，[禁止] 假装完成、[禁止] 臆断。
- 标准未覆盖某对象 → 停、不臆断。

## 标准驱动

- 五面诊断阶梯、语义判据（适用性 / 自洽 / 机器键 schema）、**智能修复**（白名单 / 事实来源 / 复检）、**整备**（经入口 / 生成声明）、边界红线、源可达性两级口径、幂等纪律 [必须] 运行时引用 `references/readiness-standards.md`（skill 内部唯一权威）。
- 机器域边界指针引用 `skills/and-machine-manage/references/machine-standards.md`（复述即违规）。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `scripts/checks/check.sh` | **只读**五面判定（配置 / skill / 机器 / 项目实现 / 制品 + `--json`） |
| `scripts/declaration/derive-namespace.sh` | **只读**：从 git remote 派生项目镜像命名空间（生成 `deploy/project.yaml` 用） |

用法：`bash scripts/checks/check.sh [--repo <路径>] [--json]`
（**智能修复 / 生成声明是 AI 行为**，见 `references/readiness-standards.md` §五；本 skill 无写脚本。）

## 反触发

- **部署环境**诊断 / 引导 / 驱动 → `and-feature-qualify` / `and-feature-admit` / `and-env-tidy`。
- **机器供给 / 修复 / 回收** → `and-machine-manage`（本 skill 只读**转述**其 `check` 结论，不动机器）。
- **机械安装 / 更新 / 回滚**（装文件、删退役、刷指针）→ `and` CLI。
- **`deploy/*` 实现缺陷**（build / up / smoke / recycle 内容）→ 项目自身，本 skill 只读诊断形态、不实现、不修。
- **制品清理**（应用制品 / 缓存）→ `and-env-tidy`（经入口 `prune` · 人工确认）。
- **收口 / 集成 / 看管 / 废弃** → `and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`。
- **文档体系 / 实现自洽审计** → `and-norm-audit` / `and-implementation-audit` / `and-design-audit`。
- 普通 git 操作 → 不触发本 skill。

## 与共享模块的协作边界

- **机器面**：经**入口读面**（`check --json`）与 `and-machine-manage`（只读转述其 `check` 结论）协作，[禁止] 直连集群 / 机器执行写动作。
- **机械动作**（装文件 / 删退役 / 刷指针）归 `and` CLI；**机器写动作**归 `and-machine-manage`。
- 共享块见 `../_shared/references/safety-redlines.md`；运行时基础定义见 `../_shared/references/base-definition.md`（含 §五 执行环境声明）。
