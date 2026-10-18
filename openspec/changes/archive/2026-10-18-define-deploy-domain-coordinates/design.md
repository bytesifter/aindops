# Design

## Context

见 `proposal.md` - Why。本 design 只记录落地方式与取舍。

约束：

- 两处 in-progress change 已占用 `skills/and-machine-manage/references/machine-standards.md` 与 `scripts/checks/check.sh`（`extend-machine-observability-and-cpu-cap`、`upgrade-buildkit-and-realign-gc-policy`），本 change 的同一文件改动需排在其后或 rebase。
- `and-machine-manage` 为**仅本仓** skill（`metadata.distribute:false`）；`and-env-ready` 可分发到下游项目。下游入口（myagent / mynewapi）不在本仓。
- `norms/AGENTS-deploy.md` 是规范正文，按 `./AGENTS.md` §六.9 走 `skip_specs`；本 change 只有 `and-machine-manage` 的 A4 需要 spec delta。
- `AGENTS-deploy.md` 现有引用 200+ 处，跨路由表、docs、skills、spec、归档 change 与 `.opencode/skills/` 副本。

## Goals / Non-Goals

**Goals:**

- 用一张共享坐标（D1–D5）消解「机器域 / 机器层 / 机器面 / 机器（输入）」的四义混用。
- 把 #1 / #2 / #3 三条缺陷各自归位到坐标的一维上，而不是三条孤立补丁。
- 改 `AGENTS-deploy.md` 的标题与条文，不改文件名。
- 保持 `check --json` 向后可读：新增键缺失时消费方降级为 SKIP，不误报绿。

**Non-Goals:**

- 不重命名 `AGENTS-deploy.md`，不新增独立 `AGENTS-layers.md`。
- 不实现 DNS / 网络监控，不把解析成功重新纳入判据。
- 不在本仓改下游入口代码；只写契约与承接清单。
- 不重排 `machine-standards.md` 既有 §4.11 / §4.12 编号。
- 不改 `and-env-ready` 的五面划分（只声明它是 D3 观测面，不是 D1 层级）。

## Decisions

### D0 坐标系落在现有权威文件，不新增规范文件

D1/D2/D5 落 `norms/AGENTS-deploy.md`；D4 落同文件 §九；D3 落 `skills/and-env-ready/references/readiness-standards.md` §二；`AGENTS-glossary.md` 只加指针词条。

- 备选：新增 `norms/AGENTS-domain.md`。
- 取舍：新文件会让 `machine-standards.md` 已有指针（§二 / §三）与 200+ 引用同时失效，收益只是名字更纯；且用户明确倾向不新增规范文件。机器 skill 已把 `AGENTS-deploy.md` §二 / §三 当分工权威，放这里属延续。

### D1 实体层级取五层

`AGENTS-deploy.md` §二 增一张表：

| 层 | 定义 | 典型对象 | 不属本层 |
|---|---|---|---|
| 主机 | 一台可被 git / ssh 驱动的开发测试机 | OS 基线、包、内核参数、磁盘、网络接口、机器级 `/etc` 配置 | 容器、namespace、项目配置 |
| 平台服务 | 多项目共享的机器级服务 | registry、k8s control plane、buildkitd、监控栈、本地解析服务、registry UI | 应用镜像、应用 namespace |
| 项目 | 一个 git 仓的部署配置与入口 | `deploy/deploy.sh`、`deploy/project.yaml`、`deploy/envs/` | 运行中的工作负载 |
| 环境 | 一个分支在目标机上的部署实例 | `ns`、镜像 tag、外部入口 host、选用的 `env` 文件 | 具体 pod / 进程 |
| 应用 | 环境内运行的工作负载 | pod / container / service / ingress、业务配置 | 机器与平台服务 |

- 备选：三层（主机 / 项目 / 应用）会把「平台服务」塞进主机，导致 registry / k8s / 解析服务没有独立写权域；四层（环境与应用合并）会让「环境身份（ns / tag / host）」与「运行态」混为一谈。
- 约束：本表只服务部署域，不声称适用于文档 / 配置项目。若未来外溢，再按 `AGENTS-layers.md` 拆分，触发条件写进风险节。

### D2 写权域不是层，是跨层的所有权

`AGENTS-deploy.md` §二 增一张表：

| 写权域 | owner | 可写（D1 层） | 只读 |
|---|---|---|---|
| 机器域 | `and-machine-manage` | 主机、平台服务 | 项目、环境、应用（只读观测） |
| 项目 git 域 | 项目侧 skill | 目标机 base clone、worktree | 主机、平台服务、应用 |
| 应用 runtime 域 | 入口 `deploy/deploy.sh` | 环境、应用 | 主机、平台服务 |

- 关键裁定：「机器域」是 **D2 写权域**，覆盖 D1 的主机层 + 平台服务层；它**不是**一个层。`machine-standards.md` §三 的「机器声明面」是 D4 的参数来源，不是 D1 的层。
- 备选：把「机器」当成第六层。否，因为它与主机 / 平台服务交叉，会制造两套并行分类。

### D3 观测面与实体层级正交

`readiness-standards.md` §二 增一句声明 + 一张映射：

| 面 | 观察入口 | 覆盖的 D1 层 |
|---|---|---|
| 配置 | 声明文件存在性 / 键集 | 主机、平台服务、项目、环境 |
| skill | manifest / 本地副本 | 项目 |
| 机器 | 入口 `check --json` + `and-machine-manage check` | 环境、应用、主机、平台服务 |
| 项目实现 | `deploy/deploy.sh` 可观测形态 | 项目 |
| 制品 | 镜像清单 | 平台服务（registry）、应用 |

- 结论：「机器面」是 D3 观测面，不等于「机器域」或「机器层」。同一个面可以跨多个层；同一个层可以被多个面观测。
- 副作用：`overall` / `reason` / `host` 属**入口就绪读面**的契约，不属任何 D1 层，故定义在 `AGENTS-deploy.md` §三。

### D4 参数来源按「换什么会变」分档

`AGENTS-deploy.md` §九 增一张表：

| 键类 | 声明面 | 消费者 | 例 |
|---|---|---|---|
| 机器事实 | `.opencode/machines/<machine>.env` | 机器域 skill；入口经运行时参数接收 | `HOST`、`BASE_DOMAIN`、`DNS_SERVERS`、`PROXY*`、`REGISTRY` |
| 项目身份 | `deploy/project.yaml` | 入口 | `namespace`、`ns` 前缀 |
| 环境相关 | `deploy/envs/<env>.env` | 入口 | 环境名相关配置 |
| 运行时 | CLI / env 参数 | 入口 | `--env`、`分支`、基域名 |
| 执行机个人 | `.opencode/exec-env.local.env`、`*.local.env` | 消费方 | `POSIX_SHELL` |

#1 的收口方式：

- `BASE_DOMAIN` / `HOST` 等**机器作用域键**只在机器声明面；入口需要时经**运行时参数**接收，[禁止] 写 `deploy/envs/`。
- §九 第二刀的「双方都出现 → 两侧各自定义」**限定为非机器作用域键**（如 `namespace` 在项目身份与入口合成逻辑中各自出现）；机器作用域键不再适用该例外。
- 备选：保留「双方各自定义」并加一致性校验。否，一致性校验会制造跨域耦合，且与「各自定义」自相矛盾。

### D5 保障边界按层写「界内交付物 / 界外结果」

`AGENTS-deploy.md` §一 增一张表：

| 目标 | 界内（实现交付物） | 界外（基础设施结果） |
|---|---|---|
| 主机 | 包安装、配置文件内容、服务已启用 | 公网可达、上游 DNS 可达、硬件故障 |
| 平台服务 | 服务配置、进程启动、端口监听 | 跨机网络、上游依赖可用性、容量 |
| 环境 | 配置就位、`ns` / tag / host 生成 | 客户机能否解析该域名、外部网络是否放行 |
| 应用 | 镜像在本地 registry、Pod 调度成功 | 业务外部依赖可达 |

#3 的落点：

- `AGENTS-deploy.md` §4.1：`*.<基域名>` 的**配置**由机器供给负责；解析结果不进入就绪面。
- `machine-standards.md` §4.10：判据改为「配置内容一致」，`getent` / `dig` 结果只作 advisory。
- `addressing.lib.sh`：`addressing_ready` 只比对配置内容（含 `*.<基域名>` → `HOST`）；`addressing_probe_resolves` 保留为 advisory，不参与退出码。

### D6 DNS 判据取 A（配置内容），不取 B（配置 + 服务 active）

- A：只判配置文件内容一致。
- B：配置 + 解析服务 active。
- 取 A 的理由：B 必须知道服务名（dnsmasq / systemd-resolved），与「只约束缝、不约束机制」冲突；且服务运行态属基础设施结果。
- 代价：服务启动失败时机器就绪仍可通过，只在 advisory 里显红。缓解：`check` 输出保留 advisory 行，人工可见；供给日志记录服务启动结果。

### D7 `check --json` 定义三个顶层键

`AGENTS-deploy.md` §三 把散文改为可判契约：

| 键 | 类型 | 出现条件 | 约束 |
|---|---|---|---|
| `overall` | string | 总是 | `pass` / `fail`；[必须] 与退出码一致（0 ↔ pass，非 0 ↔ fail） |
| `reason` | string | `overall=fail` 时 [必须] | 非空，说明首要原因（凭据缺失优先） |
| `host` | string | 启用外部入口时 [必须] | 该环境的 `<ns>.<基域名>`；未启用可省略 |

- JSON 顶层为**单个对象**；允许附加键（可扩展）。
- 消费方（`and-env-ready`）：缺 `overall` 即按「入口未产出就绪读面」SKIP，不猜、不判红。
- 备选：用 `status` / `message` 等更通用名。否，`and-env-ready` 已硬编码 `overall`，改名会无收益地改消费方。

### D8 术语清词与不改名

| 现词 | 新词 | 含义 |
|---|---|---|
| 机器层 | 机器声明面 | D4 参数来源（`.opencode/machines/`） |
| 机器域 | 保留 | D2 写权域（主机 + 平台服务） |
| 机器面 | 保留 | D3 观测面 |
| 机器（作输入） | 机器声明（selected machine） | D4 输入 |

- `AGENTS-deploy.md` 文件名不动；标题改为「开发/测试机部署域规范」；`deploy` 在 §一 明示为「部署域」，不是仅指 `deploy.sh`。
- 备选：改名 `AGENTS-deploy-domain.md`。否，200+ 引用与 `.opencode/skills/` 副本的改动成本远大于收益；文件名是路由键，标题才是内容描述。

## Risks / Trade-offs

- **坐标放进 deploy 规范可能被视为越界** → §一 明示「部署域」；D3 的正文仍留在 `readiness-standards.md`，deploy 规范只放指针，避免双权威。
- **D1 取五层是推荐值，用户尚未逐条确认** → 若后续改为三层 / 四层，只调整 D1 表与相关举例；D2–D5 与 spec delta 不受影响。
- **判据 A 让「服务未启动」也能通过机器就绪** → advisory 行保留；供给日志记录启动；后续如需收紧，只改 `addressing_ready` 的判据，不动规范边界。
- **两处 in-progress change 占用同一文件** → 本 change 的实现任务排在它们之后，或先 rebase；避免在 `machine-standards.md` 末尾追加导致编号冲突。
- **下游入口未及时产出新键** → 消费方降级为 SKIP（「入口未产出就绪读面」），不会误报绿；承接清单在 tasks 中列明。
- **术语清词漏掉副本** → tasks 用全仓 grep 校验 `机器层` 残留（`skills/`、`.opencode/skills/`、`docs/`、`openspec/`）。

## Migration Plan

1. 先改规范：`AGENTS-deploy.md`（标题 / §一 / §二 / §三 / §4.1 / §九）与 `AGENTS-glossary.md`。
2. 再改 skill 行为正文与脚本：`machine-standards.md`、`addressing.lib.sh`、`check.sh`、`addressing.test.sh`；`readiness-standards.md`、`and-env-ready` 的 `check.sh`。
3. 清词：`docs/`、`skills/and-feature-*`、`skills/and-env-tidy`、`.opencode/skills/` 副本。
4. spec delta 随 change 归档进入 `openspec/specs/and-machine-manage/spec.md`。
5. 下游承接（跨仓任务，不在本仓实现）：`myagent` / `mynewapi` 的 `check --json` 补三键——
   - `overall`：`pass` / `fail`，[必须] 与退出码一致；
   - `reason`：`overall=fail` 时 [必须] 非空，说明首要原因（凭据缺失优先）；
   - `host`：启用外部入口时 [必须] 为 `<ns>.<基域名>`。

   判定方式：入口 `check --json` 顶层对象含三键，且 `overall` 与退出码一致，即承接完成。
   未补前：消费方（`and-env-ready` M0）缺 `overall` 即 SKIP，不判红；补齐后按 pass / fail 判定。

回滚：规范与 skill 改动可按文件回退；`check --json` 契约是附加键，旧入口不需回退即可继续被 SKIP 消费。

## Open Questions

无。D1 层数与 D5 判据已在本 design 定为五层 / 判据 A；若后续改变，只影响规范表与 helper 判据，不影响 `and-machine-manage` 的 spec delta。
