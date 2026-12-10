---
name: aind-machine-repair
version: 0.8.4
description: "测试机基线修复（仅 aindops · 用户输入驱动）：对既有偏差按同一能力单元集与 `pre` 拓扑序重新规划供给（幂等），收敛回基线并末段只读判定；破坏性动作显式确认，环境级破坏经机主闸门。当用户要求修复测试机偏差、把机器拉回基线时使用。反触发：首次供给 / 初始化（走 aind-machine-provision）、只读观测（走 aind-machine-observe）、退役回收（走 aind-machine-retire）、项目侧部署（走项目 deploy/deploy.sh）、目标机 git / worktree（走收口 / 看管三件套）。"
metadata:
  requires:
    bins: [bash, ssh, git]
  distribute: false
---

# aind-machine-repair 机器修复（仅本仓 · 幂等重规划）

本 skill 是**机器域修复**的唯一入口：对既有偏差，按与供给同一套能力单元与 `pre` 拓扑序重新规划并收敛（幂等）。

**仅本仓**：`metadata.distribute: false`——仅 aindops 安装 / 使用。
**引擎**：`./skills/aind-machine-provision/scripts/machine.sh`（机器域共用引擎，承载者为 `aind-machine-provision`）。
**标准权威源**：`./skills/aind-machine-provision/references/machine-standards.md`（机器域唯一权威）。

## 执行入口

仅 **aindops 仓库**内；[禁止] 在非-aindops 项目执行。
**操作对象**：`<声明面根>/machines/` 声明的机器（显式 `--machine`；缺省取 `machines/active`）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `repair` | 流程 | 环境.机器 | prepare→execute→assess | 基线恢复 | 确认 | declaration, safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `host`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **host 域口径（B 档）**：入口事实 [必须] 可指认（本机执行 / 仅 aindops 仓库），不强制固定 master；执行指纹随报告落 `entry_fingerprint`（裁决见 change `align-skill-entry-anchors` design D4，按 B 档落地）。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `machine` | 可选 | 缺省取 `machines/active` | 文本 | skills/aind-machine-provision/scripts/provision/provision.sh --machine | 取声明默认 |
| `plan` | 可选 | 关 | 布尔 | skills/aind-machine-provision/scripts/provision/provision.sh --plan | 取声明默认 |
| `only` | 可选 | 全部单元 | 枚举(见标准驱动) | skills/aind-machine-provision/scripts/provision/provision.sh --only | 取声明默认 |

- `machine`：目标机器名
- `plan`：只打印拓扑序，不执行
- `only`：选择型修复：指名单元 + `pre` 传递闭包（只能缩小计划）

- 机器参数取自 `machines/<machine>.env`；密钥在目标机解密。
- 声明面开关（`MONITOR` / `REGISTRY_UI` / `OWNER_GATE`）取自机器配置，[禁止] 硬编码。


## 安全红线（永久 · 不随档位放宽）

- **仅 aindops 使用**：[禁止] 在非-aindops 项目执行；[禁止] 分发。
- **显式驱动**：[禁止] 自动触发；破坏性动作 [必须] 显式确认（`--yes`）。
- **本仓闭环**：只读本仓 `machines/`；[禁止] 读其他项目仓。
- **环境级破坏** [必须] 经机主闸门（G7 确认单 + 回执两段式）；[禁止] 自算回执码。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 义务

- **同集重规划**：按同一能力单元集与 `pre` 拓扑序收敛（幂等）；[禁止] 另造修复专用流程或跳单元。
- **末段只读判定**：收敛后跑只读判定，确认「基线恢复」并产出机器可读结果。
- **四闭合 / prepare↔configure**：与供给同口径（规则见 `./skills/aind-machine-provision/references/machine-standards.md` §四.7 / §四.8）。
- **留痕**：每个写动作 [必须] 留痕（G6）。

## 停止（目标塌）

目标机不可达 / 凭据缺失 → 停；破坏性未确认 → 停；G7 HOLD → 停；未归类对象 / 标准未覆盖 → 停。

## 标准驱动

- 修复判据、能力面、四闭合、prepare↔configure、G7 [必须] 运行时引用 `./skills/aind-machine-provision/references/machine-standards.md`。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/aind-machine-provision/scripts/machine.sh` | 机器域唯一入口（本 skill 用 `repair`） |

## 反触发

- 首次供给 / 初始化 → `aind-machine-provision`；只读观测 → `aind-machine-observe`；退役回收 → `aind-machine-retire`。
- 项目侧部署 → 项目 `deploy/deploy.sh`；目标机 git / worktree → 收口 / 看管三件套。
- 生产部署 → 不在范围。

## 与共享模块的协作边界

- 机器域判断（拓扑序、单元选择、G7）由本 skill 依机器域标准完成；[禁止] 外包给历史报告。
- 引擎与标准由 `aind-machine-provision` 承载，本 skill 只引用、不复制。
