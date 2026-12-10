---
name: aind-machine-provision
version: 0.9.1
description: "测试机基线供给（仅 aindops · 用户输入驱动）：按带前置条件（pre）与幂等语义的能力单元集，由 AI 拓扑排序收敛到机器基线（runtime / registry → k8s → 集群验证 → 监控 → buildkit → age），末段只读就绪判定；环境级破坏单元经机主闸门（G7 确认单 + 回执两段式）。含专用样本机的有界样本窗口（sample open/close/status：G7 + 租户证据 + 定时回退）。当用户要求供给 / 初始化测试机、把机器收敛到基线、或在机主声明的专用样本机上构造真机 stale 样本时使用。反触发：修复既有偏差（走 aind-machine-repair）、只读观测（走 aind-machine-observe）、退役回收（走 aind-machine-retire）、项目侧部署（走项目 deploy/deploy.sh）、目标机 git / worktree（走收口 / 看管三件套）、生产部署（不在范围）。"
metadata:
  requires:
    bins: [bash, ssh, git]
  distribute: false
---

# aind-machine-provision 机器供给（仅本仓 · 拓扑序收敛）

本 skill 是**机器域供给**的唯一入口：能力单元集 + `pre` 拓扑排序 → 基线收敛；判断交 AI（base-definition + safety-redlines）。

**仅本仓**：`metadata.distribute: false`——仅 aindops 安装 / 使用，不随 CLI 分发。
**引擎**：`scripts/machine.sh`（4 个机器域 skill 共用；本 skill 为承载者）。
**标准权威源**：`references/machine-standards.md`（机器域唯一权威；repair / observe / retire 亦引用它）。

## 执行入口

仅 **aindops 仓库**内（`<声明面根>/skills/aind-machine-provision/`）；[禁止] 在非-aindops 项目执行。
**操作对象**：`<声明面根>/machines/` 声明的机器（显式 `--machine`；缺省取 `<声明面根>/machines/active`）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `provision` | 流程 | 环境.机器 | prepare→execute→assess | 基线就绪 | 确认/G7 | declaration, safety |
| `sample` | 流程 | 环境.机器 | prepare→execute | 样本窗口有界关闭 | 入口 G7（机主确认单 + 回执） | safety, declaration |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `host`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **host 域口径（B 档）**：入口事实 [必须] 可指认（本机执行 / 仅 aindops 仓库），不强制固定 master；执行指纹随报告落 `entry_fingerprint`（裁决见 change `align-skill-entry-anchors` design D4，按 B 档落地）。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

**`sample` 入口（专用样本机窗口 · 过程型意图 `stale-sample-window`）**：

- `open`：只读 preflight（显式 `--machine` / `SAMPLE_MACHINE=on` / TTL 有界 / `OWNER_GATE=on` / 租户证据扣 `--sample-ns` / `systemd-run` 可用 / `ensure-k8s` + `ensure-kubelet-autostart` 满足）→ G7 首触 HOLD（`rc=3`，确认单含机器 / 范围 / 后果 / 租户证据 / 回执码）→ 凭 `--owner-confirm` 二次停 kubelet、写窗口状态、安排 `systemd-run` 定时回退并留痕（G6）。
- `close`：幂等启回 kubelet + 清窗口状态与定时器 + 末段只读 `check`；已关闭窗口的重入为 no-op。
- `status`：只读窗口状态（未开窗 / 开窗字段），不写任何目标机对象。
- 样本窗口规则唯一权威：`references/machine-standards.md` §4.17 与 §八.2；消费方（夹具 / `recycle`）边界：`./norms/flow/AGENTS-deploy.md` §3.2。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `machine` | 可选 | 缺省取 `machines/active` | 文本 | skills/aind-machine-provision/scripts/provision/provision.sh --machine | 取声明默认 |
| `plan` | 可选 | 关 | 布尔 | skills/aind-machine-provision/scripts/provision/provision.sh --plan | 取声明默认 |
| `only` | 可选 | 全部单元 | 枚举(见标准驱动) | skills/aind-machine-provision/scripts/provision/provision.sh --only | 取声明默认 |
| `owner-confirm` | 可选 | 无 | 布尔 | skills/aind-machine-provision/scripts/provision/provision.sh --owner-confirm | 取声明默认 |

- `machine`：目标机器名
- `plan`：只打印拓扑序，不执行
- `only`：选择型供给：指名单元 + `pre` 传递闭包（只能缩小计划）
- `owner-confirm`：机主回执（G7 放行凭据；含 `risk=env` 单元时必需）
- `sample` 入口专有参数（`machine.sh sample <open|close|status>` 转发到 `scripts/sample/sample.sh`）：`--sample-ns`（open 必填；租户证据扣除项）、`--ttl`（open 必填，≤ 声明 `SAMPLE_WINDOW_TTL_SECONDS`）、`--owner-confirm`（G7 回执）；`--machine` 在 sample 下 [必须] 显式，[禁止] 缺省取 `machines/active`。

- 机器参数取自 `machines/<machine>.env`；密钥取自 `<machine>.secrets.env.age`（在目标机解密）。
- 声明面开关（`MONITOR` / `REGISTRY_UI` / `OWNER_GATE`）与样本机声明键（`SAMPLE_MACHINE` / `SAMPLE_WINDOW_TTL_SECONDS`）取自机器配置，[禁止] 在 skill 内硬编码。


## 安全红线（永久 · 不随档位放宽）

- **仅 aindops 使用**：[禁止] 在非-aindops 项目执行；[禁止] 分发。
- **显式驱动**：供给 / 写动作 [必须] 用户输入驱动；[禁止] 自动触发。
- **本仓闭环**：只读本仓 `<声明面根>/machines/`；[禁止] 读其他项目仓。
- **破坏性动作** [必须] 显式确认（`--yes`）。
- **环境级破坏** [必须] 经**机主闸门**：先出确认单（含租户证据）再凭回执两段式放行；[禁止] 未出示确认单前计算或猜测回执码（语义见 `references/machine-standards.md` §五.2）。
- **样本窗口**：仅 `SAMPLE_MACHINE=on` 的**专用样本机**；[禁止] 共享测试机 / 生产机；[禁止] 缺省取 `machines/active`；停 kubelet 仍过入口级 G7（确认单 + 回执），`--yes` 一段式不构成放行；[禁止] 申请红线豁免或新增机制闭集；无 `systemd-run` 定时回退时 [禁止] 开窗。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 义务

- **拓扑序收敛**：按能力单元集与 `pre` 拓扑序执行（幂等）；[禁止] 固化为线性 workflow。
- **末段只读就绪判定**：收敛后跑只读判定并产出机器可读结果。
- **对外面四闭合**：任何对外可达端点 [必须] 四闭合（声明 / 构造 / 判定 / 播报）；人面向面（`REGISTRY_UI`）以同源代理构造、功能性判定、条件播报（规则见 `references/machine-standards.md` §四.7）。
- **prepare↔configure 契约**：准备段失败 [必须] 使其能力单元 FAIL（[禁止] 静默降级）；配置段破坏性动作 [必须] 在其稳定性校验之后（§四.8）。
- **留痕**：每个写动作 [必须] 留痕（G6），产出机器可读结果。
- **样本窗口有界**：`sample open` [必须] 写窗口状态并安排定时回退；`sample close` [必须] 幂等启回 kubelet、清状态与定时器并跑末段只读 `check`；窗口未关 / 定时回退不可用 → 停（[禁止] 继续真机验收）。

## 停止（目标塌）

目标机不可达 / 凭据缺失 → 停；破坏性未确认 → 停；G7 HOLD → 停（出确认单待回执，[禁止] 自算回执码续跑）；未归类对象 / 标准未覆盖 → 停，[禁止] 加宽通配符自动处置；租户证据非空 / `systemd-run` 不可用 / 窗口未关 → 停（[禁止] 开窗或继续下轮验收）。

## 标准驱动

- 分工边界、能力面、不变量地板、四闭合、prepare↔configure、判断循环、G7 [必须] 运行时引用 `references/machine-standards.md`。
- 意图词汇与过程型意图的 `pre` [必须] 引用 `references/machine-standards.md` §八。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `scripts/machine.sh` | 机器域唯一入口（分派 provision / repair / observe / act / retire / sample；本 skill 用 `provision`） |
| `scripts/provision/**` | 能力单元、prepare / configure 脚本与拓扑 |
| `scripts/sample/sample.sh` | 专用样本机有界样本窗口（open / close / status；G7 + 状态 + 定时回退） |
| `scripts/act/act.sh` | 机制闭集执行（内部方法，由 provision / repair / retire 调用；不是 mode） |
| `scripts/checks/check.sh` | 只读就绪判定 |
| `scripts/lib/**` | 共享库（寻址 / 地板 / ssh / 版本比较等） |

## 反触发

- 既有偏差修复 → `aind-machine-repair`；只读观测 → `aind-machine-observe`；退役回收 → `aind-machine-retire`。
- 项目侧部署 → 项目 `deploy/deploy.sh`；目标机 git / worktree → 收口 / 看管三件套。
- 生产部署 → 不在范围；故障注入 / 混沌授权面 → 不在范围（样本窗口只服务 stale 真机验收，不扩为通用注入面）。

## 与共享模块的协作边界

- 机器域判断（拓扑序、单元选择、G7）由本 skill 依 `references/machine-standards.md` 完成；[禁止] 外包给历史报告。
- 引擎由 4 个机器域 skill 共用，本 skill 为承载者；repair / observe / retire 引用其 `scripts/` 与 `references/`。
