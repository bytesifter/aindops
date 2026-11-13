---
name: and-machine-manage
version: 0.7.1
description: "公共层机器域治理（仅 andops · 用户输入驱动 · AI-native）：对测试机执行【机器供给 / 修复 / 观测 / 执行】。供给 = 一组带前置条件（pre）与幂等的能力单元，由 AI 拓扑排序收敛到基线；观测（只读）以写地点全集为锚采关系图证据，判定域/owner/机制；执行以【机制闭集 + 不变量地板护栏】的结构化动作（fs/service/package/runtime/cluster/git）落地。判断交 AI（依 base-definition + safety-redlines）。应用制品（构建镜像预热 / 应用镜像）的生产与清理归入口（应用 runtime），不在本 skill。反触发：项目侧部署（走项目 deploy/deploy.sh）、目标机 git/worktree（走收口 / 看管三件套）、生产部署（不在范围）。"
metadata:
  requires:
    bins: [bash, ssh, git]
  distribute: false
---

# and-machine-manage 公共层机器域治理（仅本仓 · 用户输入驱动 · AI-native）

本 skill 是**机器域**（测试机的**机器供给 / 修复 / 观测 / 执行**）的唯一入口。它 **仅 andops 安装 / 使用**（`metadata.distribute: false`，不分发）；机器供给与写动作一律经本 skill、且**须用户输入驱动**。

**执行入口**：仅 **andops 仓库**内（`<声明面根>/skills/and-machine-manage/`）。
**操作对象**：`<声明面根>/machines/` 声明的机器（由显式 `--machine` 指定；缺省取机器声明面（判据 `./norms/AGENTS-deploy.md` §九）指针 `<声明面根>/machines/active`）。
**标准权威源**：`references/machine-standards.md`（skill 内部唯一权威，随 skill 分发）；意图与 `pre` 见 `references/machine-standards.md` §八。

## 形态（AI-native）

本 skill 不是「枚举工具 / 工作流」，而是——**能力单元 + 观测 + 执行 + 不变量地板，判断交 AI**：

- **能力单元**：供给 / 修复表达为带 `pre`（前置能力）与幂等语义的单元（`scripts/provision/capabilities.tsv`）；顺序由拓扑排序（**偏序**）得到，[禁止] 固化为线性 workflow。
- **观测**：只读，采**关系图证据**，判定「域 / owner / 建议机制 + 可逆性」。
- **执行**：**机制闭集**（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）+ 七道护栏（G7 = 环境级破坏机主闸门：确认单 + 回执两段式）。
- **判断**：AI 依 `base-definition.md`（价值序 / 不变量 / 委托边界）+ `safety-redlines.md` + 用户意图，逐对象裁决并留痕。

## 执行入口

仅 **andops 仓库**内（`<声明面根>/skills/and-machine-manage/`）；[禁止] 在非-andops 项目执行。机器供给 / 写动作 [必须] **用户输入驱动**（显式 `--machine` 或缺省取 `<声明面根>/machines/active`），[禁止] 自动触发。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `provision` | 流程 | 环境.机器 | prepare→execute→assess | 基线就绪 | 确认/G7 | declaration, safety |
| `repair` | 流程 | 环境.机器 | prepare→execute→assess | 基线恢复 | 确认 | declaration, safety |
| `observe` | 能力 | 环境.机器 | observe→assess | — | — | declaration, safety |
| `act` | 能力 | 环境.机器 | execute | — | — | declaration, safety |
| `retire` | 流程 | 环境.机器 | gate→destroy | 已退役 | G7 | declaration, safety |


## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `action` | `provision` / `repair` / `observe` / `act` / `retire` | 无（须显式） |
| `machine` | 目标机器名 | 无（缺省取 `<声明面根>/machines/active`） |

- `act` 另需：`--mech <机制> --op <操作> --target <对象> [--intent <文本>] [--arg <值>] [--yes] [--owner-confirm <码>]`。
- `provision` / `repair` 支持 `--plan`（只打印拓扑序）与 `--only <单元>[,…]`（选择型供给：选择集 = 指名单元 + `pre` 传递闭包，只能缩小计划；闭包含 `risk=env` 单元仍过机主闸门）；含环境级破坏单元（`risk=env`）时支持 `--owner-confirm <码>`（机主回执，G7 放行凭据）。
- 机器参数取自 `<声明面根>/machines/<machine>.env`；密钥取自 `<machine>.secrets.env.age`（在目标机解密）。
- **声明面开关**：`MONITOR`（监控栈）、`REGISTRY_UI` / `REGISTRY_UI_PORT`（本地 registry UI，人面向浏览器面）取自机器配置，缺省 `on` / `5001`；off = 该面**整体 no-op 且不播报地址**（语义见 `references/machine-standards.md` §三、§四.7）。**`OWNER_GATE`**（机主闸门，§五.2）：未声明 ≡ `on`（fail-safe），显式 `off` 才回退既有 G2 / G4；声明面是权威。
- 目标机可达性：本机需 `ssh`；目标机需 `~/.ssh` 密钥就位。

## 安全红线

- **仅 andops 使用**：本 skill [禁止] 在非-andops 项目执行；[禁止] 分发（`distribute: false`）。
- **显式驱动**：机器供给 / 写动作 [必须] 用户输入驱动；[禁止] 自动触发。
- **本仓闭环**：只读本仓 `<声明面根>/machines/`；[禁止] 读其他项目仓。
- **破坏性动作** [必须] 显式确认（如 `--yes`）。
- **环境级破坏**（集群重建 / 机器退役档）[必须] 经**机主闸门**：先出确认单（含租户证据）再凭回执两段式放行；[禁止] 未向人出示确认单前计算或猜测回执码（语义见 `references/machine-standards.md` §五.2）。

## 义务

- **供给 `provision` / 修复 `repair`**：按能力单元集与 `pre` 拓扑序收敛到机器基线（幂等）；末段跑只读就绪判定。
- **对外面四闭合**：任何对外可达端点 [必须] 四闭合（声明 / 构造 / 判定 / 播报）；人面向面（`REGISTRY_UI`，本地 registry UI）以**同源代理**构造、按**功能性**判定、**条件播报**（规则见 `references/machine-standards.md` §四.7）。
- **prepare↔configure 契约**：准备段失败 [必须] 使其能力单元 FAIL（[禁止] 静默降级），由 `单步失败即停` 阻断其后的 configure；配置段的破坏性动作 [必须] 在其稳定性校验之后（规则见 `references/machine-standards.md` §四.8）。
- **观测 `observe`（只读）**：以写地点全集为锚采关系图 → 域 / owner / 建议机制 + 可逆性 → 候选（机器域候选 + 非机器域只读清单，带 owner 标签）。
- **执行 `act`（写）**：结构化（机制, 操作, 目标）经七道护栏落地；破坏性须确认；环境级破坏须机主回执；留痕。
- 每个动作 [必须] 产出**机器可读结果**；每个写动作 [必须] 留痕（G6）。

## 停止纪律

- 目标机不可达 / 凭据缺失 → 停下报告（不臆断）。
- 破坏性动作未确认 → 停。
- 环境级破坏闸门 HOLD → 停（出确认单待机主回执，[禁止] 自算回执码续跑）。
- 未归类对象 → 停下报告，[禁止] 加宽通配符自动删。
- 标准未覆盖某对象 → 停下报告，[禁止] 自行臆断。

## 标准驱动

- 分工边界、能力面、不变量地板、观测/执行契约、判断循环 [必须] 运行时引用 `references/machine-standards.md`（skill 内部唯一权威）。
- 意图词汇与过程型意图的 `pre` [必须] 引用 `references/machine-standards.md` §八。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `scripts/machine.sh` | 唯一入口：`provision` / `repair` / `observe` / `act` / `retire` |
| `scripts/lib/common.sh` | 公共层：仓库根 / 机器配置 / 确认门禁 / **机主闸门（确认单 + 回执）** / 机器可读结果 / payload 前奏 |
| `scripts/lib/floor.lib.sh` | **不变量地板**：七护栏判定（纯函数、零写动作；G7 = 机主闸门） |
| `scripts/lib/floor-set.sh` | 保护集合机器自证推导（只读） |
| `scripts/lib/baseline.env` | 机器基线清单 + 制品下载助手（护栏锚） |
| `scripts/lib/netprep.lib.sh` / `ssh.sh` / `teardown.lib.sh` | DNS 自愈 / ssh 原语 / teardown 原语 |
| `scripts/observe/observe.sh` | **观测**（只读：关系图 → 域/owner/机制） |
| `scripts/act/act.sh` | **执行**（机制闭集 + 护栏 + 留痕） |
| `scripts/reclaim/retire.sh` | **回收档**：机器退役 / 软拆（环境级破坏，机主闸门 G7） |
| `scripts/checks/check.sh` | **只读**就绪判定（主机层 / 运行时层 / 集群层 / 监控层 / **人面向面**：`registry-ui` 功能性判定 / **测试 runner 镜像**可达） |
| `scripts/provision/provision.sh` + `capabilities.tsv` + `prepare-*` / `configure-*` | 供给 / 修复：能力单元与 payload（含 `configure-logging`、人面向面 `configure-registry-ui`） |
| `tests/` | 地板 / 观测只读 / 供给 DAG / **四闭合守卫**（`registry-ui-surface`）/ **契约守卫**（`prepare-configure-contract`）测试；路径一律**由自身位置推导**（由 `_shared/tests/check_skill_self_ref.py` 守护，见 `references/machine-standards.md` §四.9） |

用法：`bash scripts/machine.sh <provision|repair|observe|act|retire> [--machine <名>] [--yes] [--owner-confirm <码>] [--json]`

退出码：`0` 成功 · `1` 执行失败 / 未确认 · `3` 机主闸门 HOLD（零写流量） · `4` 宿主基线低于下限（零写流量；门禁对全量供给硬拦，对 `--only` 仅告警）。基线判据与三条出路见 `references/machine-standards.md` §4.15。

> 边界：机器面只装**机器作用域**参数；机器域**不生产、不选择性删除应用制品**（构建镜像预热 / 应用镜像归入口）。

## 反触发

- **项目侧部署**（供 seed / build / up / migrate / check）→ 项目 `deploy/deploy.sh`，不在本 skill。
- **目标机 git / worktree 的建删**→ 收口 / 看管三件套（`and-feature-qualify` / `and-feature-admit` / `and-env-tidy`），不在本 skill。
- **生产部署**（发布 / 审批 / 回滚 / 生产密钥 / 高可用）→ 不在本 skill 范围。

## 与共享模块协作边界

- 机器域的一切写 **只在本 skill**；项目侧只保留**只读机器检测**（`deploy/deploy.sh check` 的主机层判定）。
- 机器未就绪时，项目侧**只报告、不自愈**（人工前置，由本 skill 显式供给）。
- 运行时裁决依据为共享 `base-definition.md` / `safety-redlines.md`（[禁止] 本文件复述其正文）。
