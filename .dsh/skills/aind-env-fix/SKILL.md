---
name: aind-env-fix
version: 0.1.3
description: "项目配置智能修复（执行入口=当前项目，可分发）：先跑只读五面诊断取红项，只对**配置问题**（缺补 / 错正 / 错位 / 不自洽）在白名单内生成或修正声明（经确认 · 幂等 · 复检为绿）；能力问题只报告与引导，[禁止] 改实现、[禁止] 动机器。当用户要求修复 AINDops 在本项目的配置缺失或错误时使用。反触发：只读诊断（走 aind-env-diagnose）、制品预热与缺失声明生成（走 aind-env-warm）、机器供给 / 修复（走 aind-machine-provision / aind-machine-repair）、机械安装 / 更新（走 aind CLI）、部署缺陷（走项目自身）。"
metadata:
  requires:
    bins: [bash, git]
---

# aind-env-fix 配置智能修复（执行入口=当前项目）

本 skill 是**配置问题修复**的唯一入口：诊断宽（复用只读诊断）+ 修复窄（仅配置问题），复检为绿才算完成。它不修能力、不动机器、不做整备预热。

**执行入口**：**当前项目**（源仓库或下游项目均可，可分发）。
**作用对象**：配置五面中的**配置面**（声明面根 / 机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）/ 项目层面）与红项引导。
**标准权威源**：`references/readiness-standards.md`（本 skill 只执行其修复段：§四 / §五）。

## 执行入口

**当前项目**（源仓库或下游项目均可，可分发）；[禁止] 在非当前项目执行。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `fix` | 能力 | 环境.项目 | observe→prepare | — | — | declaration, readiness |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `json` | 可选 | `off` | 布尔 | skills/_shared/scripts/env-ready/check.sh --json | 取声明默认 |

- `json`：输出机器可读结果


## 安全红线（永久 · 不随档位放宽）

- **修复白名单**（唯一可写面）：`<声明面根>/aindops.yaml`、`<声明面根>/machines/<machine>.env`、`<声明面根>/machines/active`、`<声明面根>/exec-env.local.env`、`deploy/project.yaml`、`deploy/envs/<env>.env`；[禁止] 写白名单外任何文件、[禁止] 覆盖项目已有值。
- 修复 [必须] **经确认 · 幂等 · 复检为绿**；仍红 → 停下交人，[禁止] 假装完成。
- [禁止] **修能力问题**（`deploy/*` 实现 / 运行态缺陷）；[禁止] **机器写**动作（→ 机器域 skill）；[禁止] 重复机械安装（→ `aind` CLI）。
- 共享块见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 需要做的事（义务）

- **[义务] 先诊断**：跑 `./skills/_shared/scripts/env-ready/check.sh`（或消费 `aind-env-diagnose` 的当轮报告），取配置面红项；非配置类红项只报告 + 引导。
- **[义务] 生成 / 修正声明**：AI 读项目与机器 schema → 在白名单内补齐缺键 / 修正错值 / 对齐自洽（`machines/active` ↔ `machines/<active>.env`）；生成 `deploy/project.yaml` 的 namespace 用 `derive-namespace.sh` 派生，[禁止] 用工作目录名。
- **[义务] 复检**：修复后重跑 `check.sh`；配置面全绿才算完成，仍红 → 停、报告并交人。
- **[义务] 报告**：记「修了什么 / 依据 / 复检结果 / 未修项去向」（未修项：`aind-env-warm` / 机器域 / 项目自身 / 人工）。

## 停止（目标塌）

白名单外需改 / 需覆盖已有值 / 复检仍红 / 语义存疑 / 遇能力问题 → 停、报告，不臆断。

## 标准驱动

- 修复白名单、事实来源、幂等与复检纪律 [必须] 运行时引用 `references/readiness-standards.md`（skill 内部唯一权威）。
- 机器域边界指针引用 `./skills/aind-machine-provision/references/machine-standards.md`（复述即违规）。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/env-ready/check.sh` | **只读**诊断取红项 / 修复后复检 |
| `./skills/_shared/scripts/env-ready/derive-namespace.sh` | **只读**：从 git remote 派生镜像命名空间（生成 `deploy/project.yaml` 用） |

（**智能修复是 AI 行为**，见 `references/readiness-standards.md` §五；本 skill 无写脚本。）

## 反触发

- 只读诊断 → `aind-env-diagnose`。
- 制品预热 / 生成缺失声明 → `aind-env-warm`。
- 机器供给 / 修复 / 回收 → `aind-machine-provision` / `aind-machine-repair` / `aind-machine-retire`。
- 机械安装 / 更新 / 回滚 → `aind` CLI。
- `deploy/*` 实现缺陷 → 项目自身。
- 制品清理 → `aind-env-tidy`。
- 收口 / 集成 / 看管 / 废弃 → `aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`。

## 与共享模块的协作边界

- 诊断取红项与复检经 `./skills/_shared/scripts/env-ready/check.sh`（只读）；机器面只读转述机器域 skill 的 `check` 结论，[禁止] 直连机器。
- 白名单与幂等纪律正文见 `references/readiness-standards.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。
