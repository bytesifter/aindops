---
name: and-doctor
version: 0.3.0
description: "AndOps 配置层自检与智能修复（执行入口=当前项目，可分发，AI 智能判定）：对 AndOps 在一个项目里的 .opencode 配置层做只读自检——工具面/漂移、指针面、声明面（active / env）、机器声明面、执行环境面——并智能修复配置（AI 生成 / 修正声明，经确认 · 幂等 · 复检为绿），产出就绪度报告，使其他 and-* skill 可用。当用户要求检查 / 修复 AndOps 在本项目的配置与就绪、或 and init/update 后上手时使用。反触发：部署环境诊断 / 引导（走 and-qualify / and-admit / and-tidy）、机器供给 / 修复 / 回收（走 and-machine）、机械安装 / 更新 / 回滚（走 and CLI）、deploy/* 实现（走项目自身）、文档体系 / 实现自洽审计（走 and-*-audit）、普通 git 操作。"
metadata:
  requires:
    bins: [bash, ssh, git]
---

# and-doctor AndOps 配置层自检与智能修复（执行入口=当前项目 · 可分发）

本 skill 是**配置层自理**（AndOps 在项目里的 `.opencode` 声明**自检**与**智能修复**）的唯一入口。它站**机械层之上**、只做**智能判定与修复**，使 `and init` / `and update` 之后的项目从"已安装"推进到"已配置、其他 and-* skill 可用"。

**执行入口**：**当前项目**（源仓库或下游项目均可，可分发）。
**操作对象**：当前项目的**配置层**落地——工具面 / 指针 / `.opencode` 声明面（`active` / `env` / `machines/` / `exec-env.local.env`）。
**标准权威源**：`references/doctor-standards.md`（skill 内部唯一权威，随 skill 分发）。

## 对象边界（三层，各自只有一个判者）

```
 层     对象                 诊断 / 修复
 配置   .opencode 声明        and-doctor（本 skill）——诊断 + 智能修复
 环境   本分支部署环境就绪      ops 三件套（and-qualify / and-admit / and-tidy）——诊断 + 引导（无修复）
 机器   机器底座（runtime/k8s） and-machine——诊断 + 修复
```

- **机械动作归 `and` CLI**：装文件 / 删退役 / 刷指针（固定、确定、幂等）。
- **机器写动作归 `and-machine`**：机器供给 / 修复 / 回收。
- **本 skill**：只判**配置层**——智能判定（适用性 / 自洽）与**智能修复**（改 `.opencode` 声明）。不审 `deploy/*` 实现、不判 **A 部署运行时就绪**、不碰机器；**B 执行环境**以**声明**归本 skill（[禁止] 判其运行态）。

## 目标（终态，AI 判定）

当前项目的**配置层**各面**自洽且可用**：工具面无漂移、指针有效、声明面已填（`active` / `env`）、机器声明面对应、执行环境面合法（缺失即回退 `bash`）；红项经**智能修复**后**复检为绿**（或正确交人工）。

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `profile` | 操作档：`apply`（自检 + 智能修复，经确认）/ `report-only`（只自检、只出报告） | `apply` |
| `json` | 输出机器可读就绪度报告 | `off` |

## 安全红线（永久 · 不随档位放宽）

- 自检**只读**；[禁止] 机器写动作（供给 / 修复 / 回收 → `and-machine`）。
- [禁止] 重复机械安装动作（拷贝 / 删除 skill、刷指针 → `and` CLI）。
- **修复白名单**（唯一可写面）：`.opencode/andops.yaml`、`.opencode/machines/<machine>.env`、`.opencode/exec-env.local.env`；[禁止] 写白名单外任何文件、[禁止] 覆盖项目已有值。
- [禁止] 直连集群 / 机器；[禁止] 审 `deploy/*` 实现；[禁止] 判 **A 部署运行时 / 环境就绪**（归 ops 三件套 / `and-machine`）；**B 执行环境**以**声明**归本 skill（[禁止] 判其运行态、[禁止] 动机器）。
- [禁止] 跨项目读其他项目仓的机器配置。
- 破坏性动作一律不做——交 `and-machine`（用户输入驱动）。

（共享块见 `../_shared/references/safety-redlines.md`；运行时基础定义见 `../_shared/references/base-definition.md`（含 §五 执行环境声明）。）

## 需要做的事（义务）

- **[义务] 只读自检阶梯 L0–L4**（配置层）：工具面/漂移、指针面、声明面（`active` / `env`）、机器声明面、执行环境面。逐面产出**绿 / 红 / 跳过 + 原因**。
- **[义务] 语义判定**：A 适用性（以声明 `env` 为准，[禁止] 存在性推断）、B 语义自洽（`active` ↔ `machines/<active>.env`、机器键自洽 / 作用域）。
- **[义务] 智能修复**：对红项，AI 读项目与机器 schema → **生成 / 修正**声明（白名单内 · 经确认 · 幂等）；**复检为绿**才算"配置完成"，仍红 → 停下交人。
- **[义务] 产出就绪度报告**（人读；`--json` 机器读面），含逐面状态、原因、整体结论与 `env` 声明。

## 停止（目标塌）

- 源仓库指针**不可达** → 记「源不可达，跳过源比对」；其余失败**记账 + 继续到出报告**。
- 复检仍红 / 语义存疑 → **停下交人**，[禁止] 假装完成、[禁止] 臆断。
- 标准未覆盖某对象 → 停、不臆断。

## 标准驱动

- 自检阶梯、语义判据（A/B）、**智能修复**（白名单 / 事实来源 / 复检）、边界红线、源可达性两级口径、幂等纪律 [必须] 运行时引用 `references/doctor-standards.md`（skill 内部唯一权威）。
- 机器域边界指针引用 `skills/and-machine/references/machine-standards.md`（复述即违规）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `scripts/checks/check.sh` | **只读**就绪判定（L0–L4 逐面 + `--json`） |

用法：`bash scripts/checks/check.sh [--repo <路径>] [--json]`
（**智能修复是 AI 行为**，见 `references/doctor-standards.md` §四；本 skill 无写脚本。）

## 反触发

- **部署环境**诊断 / 引导 / 驱动 → `and-qualify` / `and-admit` / `and-tidy`。
- **机器供给 / 修复 / 回收** → `and-machine`。
- **机械安装 / 更新 / 回滚**（装文件、删退役、刷指针）→ `and` CLI。
- **`deploy/*` 实现**（build / up / smoke / recycle 内容）→ 项目自身，本 skill 不审、不实现。
- **收口 / 集成 / 看管 / 废弃** → `and-qualify` / `and-admit` / `and-tidy` / `and-discard`。
- **文档体系 / 实现自洽审计** → `and-norm-audit` / `and-implementation-audit` / `and-design-system-audit`。
- 普通 git 操作 → 不触发本 skill。
