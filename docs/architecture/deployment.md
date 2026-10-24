# AndOps 部署架构

## 1. 定位与读者

- **本文**：AndOps 的**部署架构**——系统物理上如何分布、装配到哪些环境、跑在什么运行时上、漂移了怎么发现与处置。
- **读者**：接入目标项目的工程师与 AndOps 维护者。
- **不覆盖**：组合根的装配动作细节见 `application.md` §3 与 `../../cli/README.md`；三条时间线的业务语义见 `business.md` §5；部署域规则正文见 `../../norms/AGENTS-deploy.md`。

## 2. 分发拓扑

AndOps 是**仓库形态的工具**（不是运行时服务）：以 git 分发「规范 + skill + 安装器」。

```mermaid
flowchart LR
  subgraph Source["AndOps 源仓库（主 checkout）"]
    S["norms/ + skills/ + cli/"]
  end
  S -->|"and init / and update"| T
  subgraph Target["目标项目（主 checkout）"]
    P["AGENTS.md 指针"] --- T[".opencode/ 副本<br/>commands/ + skills/ + 声明面"]
  end
  T -.->|"副本随项目 git 提交"| G["git 远端"]
  G -.->|"clone 即得完整能力"| W["其他开发者与 linked worktree"]
```

- `../../.opencode/` 副本**随项目 git 走**：团队 clone 即得完整能力，无需各自执行安装。
- **linked worktree 不是安装目标**：其 `../../.opencode/` 由 git 检出提供；主工作树更新后由 git 传递到 worktree。
- 用户级安装登记表（`~/.andops/installs.json`）不进任何项目 git，只服务 `and update --all` 的批量遍历。

## 3. 环境清单

| 环境 | 说明 |
|------|------|
| 维护者开发机 | 源仓库主 checkout；node / npm（`npm link` 开发模式可用 `and` 命令） |
| 目标项目机 | 任意项目主 checkout；`and init` 后获得完整装配面（指针 / 命令 / 副本 / 声明面 / manifest） |
| 测试目标机 | 由 A 线（`and-machine-manage`）供给：裸机 / 半装 → runtime + registry（含**人面向 UI**，声明 `REGISTRY_UI`）→ k8s → 监控 → buildkit 就绪 |

## 4. 三条时间线的部署过程

三条时间线有先后依赖，物理过程如下（语义分工见 `business.md` §5）：

```mermaid
flowchart LR
  A["A 机器初始化<br/>and-machine-manage<br/>裸机 → 运行时 + registry UI + k8s + 监控 + buildkit"] --> B["B 项目接入<br/>and CLI + and-env-ready<br/>目标项目 → .opencode 装配 + 就绪"]
  B --> C["C 目标机代码供给<br/>norms/AGENTS-deploy.md<br/>git 派生 worktree + 标准入口部署"]
```

| 线 | 从 | 到 | 归属（权威源） |
|----|----|----|----------------|
| A 机器初始化 | 裸机 / 半装 | runtime + registry（含**人面向 UI**，声明 `REGISTRY_UI`）→ k8s → 监控 → buildkit 就绪 | `and-machine-manage` |
| B 项目接入 | 目标项目（空 `.opencode`） | 规范入口 + skill 副本 + 声明面就绪 | `and` CLI + `and-env-ready` |
| C 目标机代码供给 | 已接入项目 + 已就绪机器 | 目标机上的 worktree + 部署实例 | 收口 / 看管 skill + 项目入口 `deploy/deploy.sh`（契约见 `../../norms/AGENTS-deploy.md`） |

- 三条线**单向依赖**：C 依赖 B 依赖 A；A 未就绪则 B 无法验证环境、C 无法部署。
- **C 线要点**：目标机代码以 git 分支派生 worktree 承载；部署走项目入口 `deploy/deploy.sh`，在**目标机本地执行**——git 归 skill、runtime 归入口，动词经 `--help` 识别、就绪读 `check --json`。

## 5. 运行时依赖

| 依赖 | 用于 | 版本约束 |
|------|------|----------|
| node + npm | `and` CLI 的运行与构建（`tsc` 编译，`bin/and.js` 加载 `dist/`） | 未约束 |
| Python | `../../skills/_shared/` 判定引擎与 `check_*` 检查器 | 未约束 |
| pytest | `_shared/tests/` 单元测试与一致性检查 | 未约束 |
| git | 分发、worktree 派生、脏源检测（`git status --porcelain -- skills`） | 未约束 |

以上均为仓库现状可指认的依赖；最低版本尚未约束，需要时由维护者补约束（`agents-defaults.yaml` 是团队默认值的落点）。

## 6. 常见漂移与清理

- `../../.opencode/skills/` 副本与源不同步：用 `../../skills/_shared/tests/check_skill_copy_sync.py` 发现，`and update` 修复。
- `manifest` 过期：部署清单与实际文件不一致时，`and update` 按 manifest 做增量与反向清理。
- `andops.yaml` 缺项：skill 按「未声明」处理，不臆断（声明面缝，见 `application.md` §4）。
- 维护者的扩展点与各面修改入口见 `application.md` §6。

**最后更新**：2026-10-24
**版本**：1.0
**相关文件**：application.md（组合根与扩展点）、business.md（三条时间线语义）、../../norms/AGENTS-deploy.md（部署域规则正文）、../../cli/README.md（安装器权威正文）
