---
name: aind-machine-retire
version: 0.8.4
description: "测试机退役 / 软拆（仅 aindops · 环境级破坏）：经机主闸门两段式（确认单 + 回执）放行后，按档位重置集群与控制面下电，回收机器域对象并留痕；破坏性动作显式确认。当用户要求退役测试机、重置集群、软拆机器时使用。反触发：供给 / 初始化（走 aind-machine-provision）、修复（走 aind-machine-repair）、只读观测（走 aind-machine-observe）、项目对象回收（走 aind-env-tidy / aind-feature-discard）、生产部署（不在范围）。"
metadata:
  requires:
    bins: [bash, ssh, git]
  distribute: false
---

# aind-machine-retire 机器退役（仅本仓 · G7 两段式）

本 skill 是**机器域退役**的唯一入口：环境级破坏动作，[必须] 经机主闸门（G7）两段式放行后执行；留痕并产出机器可读结果。

**仅本仓**：`metadata.distribute: false`——仅 aindops 安装 / 使用。
**引擎**：`./skills/aind-machine-provision/scripts/machine.sh`（机器域共用引擎；本 skill 走 `reclaim`，须显式 `--tier`）。
**标准权威源**：`./skills/aind-machine-provision/references/machine-standards.md`（G7 语义见 §五.2）。

## 执行入口

仅 **aindops 仓库**内；[禁止] 在非-aindops 项目执行。
**操作对象**：`<声明面根>/machines/` 声明的机器（显式 `--machine`；缺省取 `machines/active`）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `retire` | 流程 | 环境.机器 | gate→destroy | 已退役 | G7 | declaration, safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `host`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **host 域口径（B 档）**：入口事实 [必须] 可指认（本机执行 / 仅 aindops 仓库），不强制固定 master；执行指纹随报告落 `entry_fingerprint`（裁决见 change `align-skill-entry-anchors` design D4，按 B 档落地）。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `machine` | 可选 | 缺省取 `machines/active` | 文本 | skills/aind-machine-provision/scripts/reclaim/retire.sh --machine | 取声明默认 |
| `tier` | 可选 | 无 | 文本 | skills/aind-machine-provision/scripts/reclaim/retire.sh --machine | 取声明默认 |
| `yes` | 可选 | 关 | 文本 | skills/aind-machine-provision/scripts/reclaim/retire.sh --machine | 取声明默认 |
| `owner-confirm` | 可选 | 无 | 布尔 | skills/aind-machine-provision/scripts/reclaim/retire.sh --machine | 取声明默认 |
| `cache` | 可选 | 关 | 文本 | skills/aind-machine-provision/scripts/reclaim/retire.sh --machine | 取声明默认 |

- `machine`：目标机器名
- `tier`：回收档位（[必须] 显式）
- `yes`：跳过交互确认（破坏性动作必需）
- `owner-confirm`：机主回执（G7 放行凭据）
- `cache`：制品销毁（purge）：只清二进制制品缓存


## 安全红线（永久 · 不随档位放宽）

- **仅 aindops 使用**：[禁止] 在非-aindops 项目执行；[禁止] 分发。
- **显式驱动**：[禁止] 自动触发；[必须] 显式 `--machine` 与 `--tier`。
- **环境级破坏** [必须] 经**机主闸门**：先出确认单（含租户证据）再凭回执两段式放行；[禁止] 未出示确认单前计算或猜测回执码。
- **破坏性动作** [必须] 显式确认（`--yes`）。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 义务

- **G7 两段式**：出确认单 → 等机主回执 → 放行；[禁止] 自算回执码续跑。
- **按档位回收**：集群重置 / 控制面下电 / 软拆按 `--tier` 执行；[禁止] 越档处置。
- **留痕**：每个破坏性动作 [必须] 留痕（G6），产出机器可读结果；未收敛项记原因并交人。
- **制品边界**：应用制品（构建镜像 / 应用镜像）的生产与清理归入口；本 skill 只做 `--cache` 二进制制品缓存销毁。

## 停止（目标塌）

目标机不可达 / 凭据缺失 → 停；`--tier` 缺失 → 停；G7 HOLD → 停；破坏性未确认 → 停；标准未覆盖 → 停。

## 标准驱动

- 回收档位、G7 语义、不变量地板 [必须] 运行时引用 `./skills/aind-machine-provision/references/machine-standards.md`。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/aind-machine-provision/scripts/machine.sh` | 机器域唯一入口（本 skill 用 `reclaim`，经 `scripts/reclaim/retire.sh`） |

## 反触发

- 供给 / 初始化 → `aind-machine-provision`；修复 → `aind-machine-repair`；只读观测 → `aind-machine-observe`。
- 项目对象回收 → `aind-env-tidy` / `aind-feature-discard`。
- 生产部署 → 不在范围。

## 与共享模块的协作边界

- 退役判断（档位、G7、单元）由本 skill 依机器域标准完成；[禁止] 外包给历史报告。
- 引擎与标准由 `aind-machine-provision` 承载，本 skill 只引用、不复制。
