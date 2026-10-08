# Proposal

## Why

机器域能力（一台测试机的运行时 / registry / k8s / 监控 / buildkit / 制品 / 修复 / 回收）目前**内嵌在 `myagent/deploy/`（项目私有）**，并且存在第二份并行实现 `ops-tools/k8s`。但它服务的对象不是"某个应用的某个版本"，而是**被多项目共享的一台测试机**——它是**公共层**能力，不该绑定任何单个项目。

与此同时，现有回收能力只覆盖两层——**本地域**（worktree / 分支 / 会话，`and-tidy`/`and-admit`）与**分支派生对象**（目标机工作树 / ns / 镜像 tag，`recycle`）——而**整机级回收没有归属**。`101` 已积累多轮残留：13 个孤儿 PVC 宿主目录、无主 ns / 孤儿镜像、docker/apt / 旧监控 / 缓存等机器层沉积。分支级回收对"无主"残留无能为力。

因此需要一个**公共层专属**的机器域 skill：把"机器供给 / 修复 / 回收"从项目私有提为共享能力，且回收**显式、由用户输入驱动**。

## What Changes

- **新增 skill `and-machine`（暂定名，见 Open Questions）**：公共层机器域能力——
  - **供给**：运行时 + registry → k8s 集群 → 集群验证 → 监控 → buildkit → age → 基础镜像 seed。
  - **修复**：制品归位补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。
  - **回收**（显式，用户输入驱动）：集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / **孤儿回收**（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。
- **该 skill 仅 andops 安装 / 使用**：其他项目即使装了也不能用；判定 = `SKILL.md` frontmatter **`metadata.distribute: false`**，`and init` / `and update` 据此**跳过**分发。
- **机器配置**落**本项目的** `.opencode/machines/<machine>.env`（非密）+ `<machine>.secrets.env.age`（age）；`deploy/envs/` 保留为**业务配置**。`.opencode/machines/` 作为**标准声明面**（所有项目都有），由 CLI（`and init` / `and update`）交付（见 design D5/D13）。
- **机器域标准**放该 skill 的 `references/`（按 `AGENTS-skill.md §六` 落点）。
- **项目侧职责收敛**：项目侧保留**机器检测（只读）**、去掉机器**写**能力——属**各项目侧**的调整，**不在本 change**。
- **规范补刀（`AGENTS-deploy.md` v2.0 → v2.1）**：把【环境初始化】从入口 runtime 划出、**归本 skill**——改 `§二 分工` + `§六 基线` + `skills/_shared/references/safety-redlines.md §二`（依据：v2.0 的 design 未把环境初始化列入 runtime，属顺笔带过）。

## Capabilities

### New Capabilities

- `and-machine`: 公共层机器域能力的采用声明与指针——机器供给 / 修复 / 回收三类行为，含"仅 andops 使用"约束、显式回收（用户输入驱动）与孤儿回收口径（"无主"）。

### Modified Capabilities

- `andops-cli`: 现有 `and init` / `and update` 要求对**全部** `and-*` skill 生成 command 并拷贝到目标项目 `.opencode/`。本 change 新增"skill 可分两类——可分发（默认）与 **仅本仓（不分发）**"，并约束"仅 andops 安装 / 使用"。

## Impact

- **新增**：`skills/and-machine/`（`SKILL.md` + `references/machine-standards.md` + 机器脚本）、`openspec/specs/and-machine/spec.md`。
- **CLI**：`cli/`（`SKILL.md` frontmatter 的「仅本仓」判定 + `.opencode/machines/` 声明面 init/update/清单）、`openspec/specs/andops-cli/spec.md`。
- **规范**：`norms/AGENTS-deploy.md`（v2.0→v2.1：§二 分工 + §六 基线 补机器供给归属）、`norms/AGENTS-skill.md`（如涉及）、`norms/AGENTS-glossary.md`、`skills/_shared/references/safety-redlines.md §二`；`.opencode/`（安装面）。
- **声明面**：本项目 `.opencode/machines/<machine>.env`（非密）+ `.secrets.env.age`；`.opencode/andops.yaml` 指针。
- **外仓 `myagent`**：其调整（去机器写 / envs 拆分）**不在本 change**（另仓另 change）。
- **101（首个执行环境）**：执行一次修复 + 清理，产出证据，作为本 change 验收。
- **非目标**：不改 `myagent/deploy`（外仓）；不设计生产部署；不做多机编排；**不处置 `ops-tools/k8s`**（`and-machine` 独立实现、仅参考它）。
