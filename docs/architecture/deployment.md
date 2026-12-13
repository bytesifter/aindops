# AINDops 部署架构

## 1. 定位与读者

- **本文**：AINDops 的**部署架构**——系统物理上如何分布、装配到哪些环境、跑在什么运行时上、漂移了怎么发现与处置。
- **读者**：接入目标项目的工程师与 AINDops 维护者。
- **不覆盖**：组合根 / 线语义见 `system-model.md` 与 `../../cli/README.md`；部署域规则正文见 `../../norms/flow/AGENTS-deploy.md`。

## 2. 分发拓扑

AINDops 是**仓库形态的工具**（不是运行时服务）：以 git 分发「规范 + skill + 安装器」。

```mermaid
flowchart LR
  subgraph Source["AINDops 源仓库（主 checkout）"]
    S["norms/ + skills/ + cli/"]
  end
  S -->|"aind init / aind update"| T
  subgraph Target["目标项目（主 checkout）"]
    P["AGENTS.md 指针"] --- T["<宿主装配面>/ 副本<br/>commands/ + skills/ + 声明面"]
  end
  T -.->|"副本随项目 git 提交"| G["git 远端"]
  G -.->|"clone 即得完整能力"| W["其他开发者与 linked worktree"]
```

- `../../<宿主装配面>/` 副本**随项目 git 走**：团队 clone 即得完整能力，无需各自执行安装。
- **linked worktree 不是安装目标**：其 `../../<宿主装配面>/` 由 git 检出提供；主工作树更新后由 git 传递到 worktree。
- 用户级安装登记表（`~/.aindops/installs.json`）不进任何项目 git，只服务 `aind update --all` 的批量遍历。

## 3. 环境清单

| 环境 | 说明 |
|------|------|
| 维护者开发机 | 源仓库主 checkout；node / npm（`npm link` 开发模式可用 `aind` 命令） |
| 目标项目机 | 任意项目主 checkout；`aind init` 后获得完整装配面（指针 / 命令 / 副本 / 声明面 / manifest） |
| 测试目标机 | 由 A 线（`aind-machine-provision`）供给：裸机 / 半装 → runtime + registry（含**人面向 UI**，声明 `REGISTRY_UI`）→ k8s → 监控 → buildkit 就绪 |

## 4. 环境环内部的三个子阶段

环境环内部有三个有先后依赖的子阶段，物理过程如下（语义分工见 [`system-model.md`](system-model.md) §3）：

```mermaid
flowchart LR
  A["A 机器初始化<br/>aind-machine-provision<br/>裸机 → 运行时 + registry UI + k8s + 监控 + buildkit"] --> B["B 项目接入<br/>aind CLI + aind-env-diagnose<br/>目标项目 → .opencode 装配 + 就绪"]
  B --> C["C 目标机代码供给<br/>norms/flow/AGENTS-deploy.md<br/>git 派生 worktree + 标准入口部署"]
```

| 阶段 | 从 | 到 | 归属（权威源） |
|------|----|----|----------------|
| 基础设施供给 | 裸机 / 半装 | runtime + registry（含**人面向 UI**，声明 `REGISTRY_UI`）→ k8s → 监控 → buildkit 就绪 | `aind-machine-provision`（基础设施，历史名“机器域”） |
| 项目接入 | 目标项目（空 `<宿主装配面>`） | 规范入口 + skill 副本 + 声明面就绪 | `aind` CLI + `aind-env-diagnose` |
| 目标机代码供给 | 已接入项目 + 已就绪基础设施 | 目标机上的 worktree + 部署实例 | 收口 / 看管 skill + 项目入口 `deploy/deploy.sh`（契约见 `../../norms/flow/AGENTS-deploy.md`） |

- 三段**单向依赖**：目标机代码供给依赖项目接入，项目接入依赖基础设施就绪；基础设施未就绪则项目接入无法验证环境、目标机无法部署。
- 三段是**环境环内部子阶段**，不是三条独立时间线，也不占价值链阶段。
- **目标机代码供给要点**：目标机代码以 git 分支派生 worktree 承载；部署走项目入口 `deploy/deploy.sh`，在**目标机本地执行**——git 归 skill、runtime 归入口，动词经 `--help` 识别、就绪读 `check --json`。`deploy.sh` 是 deploy 端口的参考 adapter，不是部署契约。

## 5. 发布环的物理提升

- AINDops 的候选制品来自实现环合并后的 master（CLI 包 / 装配面 / 镜像）；发布环审批后，由发布 adapter 完成发布与安装分发（`aind init` / `aind update` 面向安装处）。
- 目标产品借用发布能力时，其制品同样经发布 adapter 发布到其自己的生产环境——借的是能力，环属于 AINDops 生命周期。
- 当前发布能力未实现；发布审批、发布部署、回滚未建。
- `deploy.sh` 只覆盖开发 / 测试环境；生产发布不能复用测试入口当发布契约。

## 6. 运行时依赖

| 依赖 | 用于 | 版本约束 |
|------|------|----------|
| node + npm | `aind` CLI 的运行与构建（`tsc` 编译，`bin/and.js` 加载 `dist/`） | 未约束 |
| Python | `../../skills/_shared/` 判定引擎与 `check_*` 检查器 | 未约束 |
| pytest | `_shared/tests/` 单元测试与一致性检查 | 未约束 |
| git | 分发、worktree 派生、脏源检测（`git status --porcelain -- skills`） | 未约束 |

以上均为仓库现状可指认的依赖；最低版本尚未约束，需要时由维护者补约束（`agents-defaults.yaml` 是团队默认值的落点）。

## 7. 常见漂移与清理

- `../../<宿主装配面>/skills/` 副本与源不同步：用 `../../skills/_shared/tests/check_skill_copy_sync.py` 发现，`aind update` 修复。
- `manifest` 过期：部署清单与实际文件不一致时，`aind update` 按 manifest 做增量与反向清理。
- `aindops.yaml` 缺项：skill 按「未声明」处理，不臆断（声明面缝，见 `system-model.md` §4）。
- 维护者的扩展点与各面修改入口见 `../user-guide/maintainer.md`。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：system-model.md（系统模型）、../user-guide/maintainer.md（扩展点）、../../norms/flow/AGENTS-deploy.md（部署域规则正文）、../../cli/README.md（安装器权威正文）
