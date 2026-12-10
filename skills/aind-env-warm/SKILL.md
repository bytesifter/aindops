---
name: aind-env-warm
version: 0.1.3
description: "项目整备（执行入口=当前项目，可分发）：对诊断红项经**入口**驱动整备——制品预热 `warm`、就绪读面 `check`，并生成缺失的本机 / 项目声明（`machines/active`、`deploy/project.yaml`）。[禁止] 自行推镜像、[禁止] 动机器、[禁止] 改实现。当用户要求 aind init/update 后整备项目、预热制品、补齐缺失声明时使用。反触发：只读诊断（走 aind-env-diagnose）、配置修复（走 aind-env-fix）、机器供给 / 修复（走 aind-machine-provision / aind-machine-repair）、制品清理（走 aind-env-tidy）、机械安装 / 更新（走 aind CLI）。"
metadata:
  requires:
    bins: [bash, git]
---

# aind-env-warm 项目整备（执行入口=当前项目）

本 skill 是**整备**的唯一入口：红项经**入口**驱动（`warm` / `check`）+ 生成缺失声明。它不修配置值、不动机器、不推镜像。

**执行入口**：**当前项目**（源仓库或下游项目均可，可分发）。
**作用对象**：项目就绪红项的整备路径与缺失声明（本机 / 项目）。
**标准权威源**：`references/readiness-standards.md`（本 skill 只执行其整备段：§五「整备」）。

## 执行入口

**当前项目**（源仓库或下游项目均可，可分发）；[禁止] 在非当前项目执行。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `warm` | 能力 | 环境.项目 | execute | — | — | declaration, readiness |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `json` | 可选 | `off` | 布尔 | skills/_shared/scripts/env-ready/check.sh --json | 取声明默认 |

- `json`：输出机器可读结果


## 安全红线（永久 · 不随档位放宽）

- 红项 [必须] 经**入口**驱动（`warm` / `check`），[禁止] 自行推镜像 / 直接操作 registry。
- [禁止] **机器写**动作（供给 / 修复 / 回收 → 机器域 skill）；[禁止] 改 `deploy/*` 实现。
- 生成声明仅限白名单：`<声明面根>/machines/active`、`deploy/project.yaml`；[禁止] 覆盖已有值。
- 共享块见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 需要做的事（义务）

- **[义务] 取红项**：跑 `./skills/_shared/scripts/env-ready/check.sh`（或消费 `aind-env-diagnose` 当轮报告），取整备类红项（制品缺口 / 入口 warm / 缺失声明）。
- **[义务] 经入口整备**：入口暴露 `warm` 时先驱动预热，再跑 `check` 复看；入口未暴露 → 记原因、引导项目自身，[禁止] 自建替代实现。
- **[义务] 生成缺失声明**：`machines/active`（指向现存机器声明）、`deploy/project.yaml`（namespace 用 `derive-namespace.sh` 派生，[禁止] 用工作目录名）。
- **[义务] 报告**：记「整备了什么 / 入口动词 / 复检结果 / 未收敛项去向」（未收敛：项目自身 / 机器域 / 人工）。

## 停止（目标塌）

入口不可达 / 白名单外需改 / 需覆盖已有值 / 复检仍红 → 停、报告，不臆断。

## 标准驱动

- 整备路径（经入口 / 生成声明）与边界 [必须] 运行时引用 `references/readiness-standards.md`（skill 内部唯一权威）。
- 机器域边界指针引用 `./skills/aind-machine-provision/references/machine-standards.md`（复述即违规）。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/env-ready/check.sh` | **只读**取红项 / 整备后复检 |
| `./skills/_shared/scripts/env-ready/derive-namespace.sh` | **只读**：从 git remote 派生镜像命名空间（生成 `deploy/project.yaml` 用） |

## 反触发

- 只读诊断 → `aind-env-diagnose`；配置修复 → `aind-env-fix`。
- 机器供给 / 修复 / 回收 → `aind-machine-provision` / `aind-machine-repair` / `aind-machine-retire`。
- 制品清理 → `aind-env-tidy`（经入口 `prune` · 人工确认）。
- 机械安装 / 更新 / 回滚 → `aind` CLI。
- `deploy/*` 实现缺陷 → 项目自身。
- 收口 / 集成 / 看管 / 废弃 → `aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`。

## 与共享模块的协作边界

- 取红项与复检经 `./skills/_shared/scripts/env-ready/check.sh`（只读）；整备一律经**入口**动词，[禁止] 自建替代实现。
- 生成声明与边界正文见 `references/readiness-standards.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。
