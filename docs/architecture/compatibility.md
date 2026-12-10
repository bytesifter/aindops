# 扩展与兼容

## 1. 定位与读者

- **本文**：AINDops 的**扩展与兼容性规划**——哪些能力要抽象成稳定端口，哪些只是当前实现，未来如何替换而不改活动环与对象契约。
- **读者**：AINDops 维护者、skill 作者、需要接入新部署方式 / 新宿主 / 新基础设施的人。
- **不覆盖**：具体 adapter 的操作步骤见 `deploy/README.md` / `skills/aind-machine-provision/` / 宿主安装文档；系统模型见 [`system-model.md`](system-model.md)；五环见 [`../reference/loops.md`](../reference/loops.md)。

## 2. 为什么需要架构扩展层

> 术语分野：本文件的「架构扩展层」指 Port / Adapter / Declaration / Conformance（部署 / 宿主 / 基础设施的可替换实现）；规范体系的「项目层」指项目特例与项目自己的声明，见 `../../AGENTS.md` §二。两处同名不加区分会互相污染。

`deploy/deploy.sh` 是**一种部署实现**，不是部署契约。它当前承担入口动词、环境声明、就绪读面与证据产出；未来可能出现 Compose、Helm、Terraform、云 CI、Serverless 等等实现。如果把这些具体实现写进活动环或对象契约，换一种实现就要改模型。

架构扩展层的目标：**把“做什么”与“怎么做”分开**。

- Port：稳定的接口契约（动词、输入、输出、证据、能力、失败态）。
- Adapter：具体实现（`deploy.sh`、`.opencode`、`aind-machine-provision` 等）。
- Declaration：项目声明用哪个 adapter、哪些能力可用。
- Conformance：adapter 必须通过端口契约测试，否则“兼容”只是宣称。

## 3. 三个当前端口

### 3.1 deploy 端口

| 要素 | 契约 |
|---|---|
| 动词 | 见 `./norms/flow/AGENTS-deploy.md` §三（必备 7 / 可选 2）；本 adapter 暴露 8，例外：`prune` 已暴露 · 判据待补、`warm` 未暴露（回滚按 adapter 能力声明） |
| 输入 | `deploy/project.yaml`、`deploy/envs/<env>.env`、声明面根 |
| 输出 | 就绪状态、部署实例、外部入口 host、证据 |
| 证据 | 命令输出、`summary.json` / 报告、镜像与版本指纹 |
| 能力声明 | `build`、`deploy`、`smoke`、`recycle`、`rollback` 是否支持 |
| 失败态 | 未声明、未就绪、部分成功、回滚失败、未执行（`not_applicable` / `blocked`） |

当前 adapter：`deploy/deploy.sh`（参考 adapter）。下一候选：Compose / Helm / Terraform / 云 CI / Serverless。

### 3.2 host 端口

| 要素 | 契约 |
|---|---|
| 动词 | `init` / `update` / `list` / `forget`；skill 发现与调用 |
| 输入 | 源仓、目标项目、声明面、宿主类型 |
| 输出 | `AGENTS.md` 指针、skill 副本、命令面、manifest |
| 证据 | manifest / installs.json / sync check |
| 能力声明 | 是否有命令面、是否支持 skill 副本、是否支持更新与漂移检测 |
| 失败态 | 已有入口、源仓脏、副本冲突、宿主不支持命令面 |

当前 adapter：`.opencode`（命令面 + 技能副本）/ `.dsh`（仅技能副本，无命令面）。**原生加载宿主**（Claude Code / Codex / 其他实现 Agent Skills 标准的宿主）不需要 adapter——原生加载 `SKILL.md` 即得能力；`aind init` 对这类宿主只装规范指针 + 声明面，不复制 skill、不建命令面。adapter 只为「需要命令面 / 副本」的宿主存在。

### 3.3 infra 端口

| 要素 | 契约 |
|---|---|
| 动词 | 供给 / 修复 / 观测 / 执行 / 退役 |
| 输入 | 机器声明、能力单元、前置条件、用户意图 |
| 输出 | 基线就绪、机器可读结果、观测报告、回执 |
| 证据 | 机器结果、就绪判定、执行留痕、G7 回执 |
| 能力声明 | `fs` / `service` / `package` / `runtime` / `cluster` / `git` 等机制支持 |
| 失败态 | 不可达、凭据缺失、未确认、闸门 HOLD、未归类对象 |

当前 adapter：`aind-machine-provision`（历史名“机器域”，仅 aindops）。下一候选：裸机 / VM / k8s / 云。

“机器”仍是基础设施下的一个对象；“infra”是域 / 端口名，不是新增层级。环境环的两个子层见 [`system-model.md`](system-model.md) §5。

## 4. 兼容矩阵

| 维度 | 当前实现 | 稳定契约（Port） | 下一个候选 | 现在做？ |
|---|---|---|---|---|
| 部署 / 运行时 | `deploy.sh` | 入口动词 + 就绪状态 + 证据 | Compose / Helm / Terraform / 云 CI | **抽象** |
| 宿主 | `.opencode` / `.dsh` | skill / command manifest + 安装 / 更新 / 调用 | 原生加载 `SKILL.md`（Claude Code / Codex）；其他 adapter | **抽象**（已裁定：原生宿主不造 adapter） |
| 基础设施 | k8s + runtime | 能力单元 + 前置条件 + 证据 | 裸机 / VM / 云 | **抽象** |
| SCM / CI | git | worktree / branch / merge / push + 证据 | GitHub / GitLab / Gitea | 观察 |
| 测试 | pytest / node | 分层 + `summary.json` + 指纹 | Playwright / k6 | 观察 |
| 制品 | 容器镜像 | candidate → released + 回滚 | 二进制 / 静态 / 包 | 观察 |
| OS / Shell | Windows / Linux | 入口动词 | macOS | 观察 |
| 项目类型 | 程序 / 文档 / 配置 | 声明 + adapter | monorepo / 多语言 | 观察 |
| 模型 / 工具 | 宿主所有 | 工具声明（MCP 等） | provider 切换 | **不拥有** |
| 版本 | core + project | manifest + `aind update` | 版本线分离（产品 / 端口 / skill 契约）+ 弃用窗 | 现在做 |

“抽象”= 本 change 的模型与文档要写端口契约；“观察”= 保持契约稳定，暂不建 adapter 层；“不拥有”= 归宿主，AINDops 只声明工具需求。

**宿主边界展开**：「模型 / 工具」行的治理语义面（哪些对象哪些动作的机械执行让渡宿主通道、裁决层如何坚守、事实权威在谁）唯一权威 = `skills/_shared/references/host-boundary.md`（随包契约，行集由 `check_host_boundary_rows.py` 守卫）。触达区行名：local-worktree · feature-branch · session · child-session（预留）· scheduled-trigger（设施）· subagent-orchestration（设施）。宿主能力槽位（能不能做）权威 = `inventory-contract.md` 能力登记表。

## 5. 能力协商

- adapter [必须] 声明自己支持哪些能力；skill 先查能力，再调用。
- 不支持的能力 [必须] 记 `not_applicable` 或 `blocked`，并给出原因；[禁止] 静默降级或假装成功。
- 部分支持 [必须] 拆分能力声明；例如 deploy adapter 支持 `build` 不支持 `rollback`，发布环必须知道回滚能力缺失。
- 能力声明是 adapter manifest 的一部分，随版本冻结。

## 6. 一致性测试

- 每个端口 [必须] 有一致性测试集：动词存在、输入可解析、输出可判定、证据可消费、失败态可复现。
- deploy 端口测试至少覆盖：`check` 就绪三态、`build` 产物、`up` 幂等、`recycle` 四态、未声明 / 未就绪 / 部分成功。
- host 端口测试至少覆盖：安装、更新、漂移、卸载、无命令面宿主。
- infra 端口测试至少覆盖：能力单元拓扑、前置缺失、闸门 HOLD、未归类对象。
- 没有一致性测试的 adapter 只能标“实验”，不能标“兼容”。

## 7. 版本策略

**四条版本线**（各管一件事，互不冒充）：

| 版本线 | 载体 | 语义 | 现行 |
|---|---|---|---|
| 产品 | git tag `<主>.<次>.<补>` + `docs/**` 页脚 | 主 = 产品代际；次 = 代际内发布；补 = 修复（规则 `norms/core/AGENTS-project.md` §5.3） | `1.3.0`（发布事件待打） |
| 端口 | port 契约版本（`deploy/v1` / `host/v1` / `infra/v1`） | 契约兼容性：破坏 +1，新增能力走 minor | `v1` |
| skill 契约 | `skills/<name>/SKILL.md` frontmatter `version` | 行为契约变更；分发副本一致性由守卫守 | 各 skill |
| CLI | `cli/package.json` 的 `version` | 分发器自身 | `0.2.0` |

- Adapter manifest [必须] 带 `port_version` 与 `adapter_version`。
- 破坏性变更走 major（端口线）；新增能力走 minor；弃用 [必须] 给弃用窗与替代路径。
- 旧 adapter 在新 port 下不能静默运行：不匹配时 [必须] 显式阻断，并给迁移提示。
- 产品版本与兼容性分离：破坏性变更 [必须] 由端口 / skill 契约版本表达，[禁止] 用产品 tag 主号代替（`norms/core/AGENTS-project.md` §5.3）。
- 版本线按产品归属：`产品` 线 = AINDops 自身的产品版本（本仓 tag 线）；其他产品借用 AINDops 能力时持各自独立的产品版本线，互不冒充。
- **规范层模型 3.x 迁移（BREAKING）**：层名改为 `core` / `flow` / `team` / `project`（`business` 与「默认值层」退役）；`norms/business/`、`norms/defaults/` 不再复制进项目，团队层改单源指针送达；项目特例落 `<项目>/norms/project/`；`--force-norms` 与 `.andops-norms.json` 退役。旧项目由 `aind update` 一次性迁移（未改动副本删除、已改动副本移入 `norms/project/`），迁移口径见 `cli/README.md`「团队层规范：单源指针」。

**历史 tag 映射**（旧名已删，历史文本按本表解析）：

| 旧名 | 现行名 | 内容 |
|---|---|---|
| `v1.0` | `1.0.0` | 初始发布（2026-10-27，1.x 文档早期） |
| `v1.1` | `1.1.0` | 1.x 代收尾（2026-11-13，1.x 文档末态） |
| `v2.0` | `1.2.0` | 2.x 代收尾（2026-11-17，2.x 文档末态） |

## 8. 扩展边界

- 不做通用插件运行时，不做动态代码加载；adapter 是脚本 / 入口 / 声明。
- 不把具体实现写进活动环与对象契约；`system-model` 只写端口与归属环。
- 不拥有模型 / 工具协议；AINDops 声明工具需求，provider 归宿主。
- 只抽象有第二实现迹象的端口；其余保持契约稳定，避免过度设计。

## 9. 端口归属环

| Port | 归属环 | 说明 |
|---|---|---|
| `host` | 定义环 + 全环 | skill / command 分发与调用 |
| `deploy` | 环境环 + 发布环 | 开发 / 测试部署 vs 生产发布 |
| `infra` | 环境环 | 基础设施供给 / 观测 / 执行 |
| `scm` / `test` | 实现环 | 分支 / 合并 / 测试（观察项） |
| `artifact` | 发布环 | 候选 → 发布（观察项） |
| `model` / `tool` | 宿主所有 | AINDops 不拥有 |

**最后更新**：2026-12-10
**版本**：1.3.0
**相关文件**：[system-model.md](system-model.md)（系统模型）、[deployment.md](deployment.md)（物理拓扑与参考 adapter）、[../reference/loops.md](../reference/loops.md)（五环详情）
