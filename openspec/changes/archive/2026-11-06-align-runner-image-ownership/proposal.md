# Proposal

## Why

**runner 镜像在规范层没有归属位置。** 同一对象在两层被分成两类，且结论互斥：

- 规范层：`norms/AGENTS-deploy.md` §十 的「机器半」枚举只有 runtime / k8s 组件 / CRI 沙箱 / 构建器，不含测试执行载体；「应用半」却明确收 `base 镜像`。§八 进一步把「应用制品（基础镜像 / 应用镜像）」的清理归入口。
- skill 私有标准：`machine-standards.md` §4.14 要求 runner 镜像属机器域平台件、[禁止] 定性为应用制品、随机器生命周期存续、[禁止] 进任何项目镜像清单。

两层对同一对象给出**相反的分类与回收口径**，违反根 `AGENTS.md` §六.7「同一主题的规则正文仅在唯一权威文件维护，权威文件之间不得就同一主题给出强度不一的重复规则」。

**为什么现在做**：`add-runner-go-image` 把 runner 从两栈扩到三栈，「基座即版本 / 非应用制品」的表述变强，而规范层仍无对应位置——矛盾面随镜像数扩大。下一个平台件（java / bun runner）出现时，会再争一次同样的归属。

**第二个缺口**：入口对机器域资产的运行时依赖未在规范层登记。`deploy/deploy.sh` 的就绪门槛要求本地 registry 里存在 runner 镜像、缺失时提示「经 and-machine-manage 的 ensure-runner-images 供给」，但 §二.2 只约束「跨域[禁止]传写指令」与「机器域可输出只读观测」，没有这条「入口消费机器域平台件」的依赖本身。

## What Changes

- `norms/AGENTS-deploy.md` §十：机器半枚举补入「测试执行载体（runner）镜像」，与既有 runtime / k8s 组件 / CRI 沙箱 / 构建器并列。
- `norms/AGENTS-deploy.md` §八：清理归属补一句「平台件（runner 镜像等）不属应用制品清理口径」，并以指针指向 `machine-standards.md` §4.14（`norms → skills` 的「产物规则指针」合法形式）。
- `norms/AGENTS-deploy.md` §二.2：登记跨域**资产依赖**——入口的测试 Job 依赖机器域已供给的平台件（只读消费；仍[禁止]跨域传递写指令）。
- `norms/AGENTS-glossary.md`：新增三个词条——**平台件**、**应用 base 镜像**、**测试执行载体（runner）**，把「base」一词的双归属歧义在术语层定死。
- 归属口径取**附着式**：runner = **平台服务层的平台件**，归机器供给 skill；**不**改动 §2.1 五层实体模型（不新增子层）。

## Capabilities

### New Capabilities

（无。`skip_specs: true`：本仓 `openspec/` 为变更工作台、不设 specs，见根 `AGENTS.md` §六.9；本次变更的行为面全部落在 `norms/` 正文，由规范体系检查器与 `and-norm-audit` 守护。）

### Modified Capabilities

（无。同上。）

## 非目标

- **不改** `carrier` 声明面语义（`local` / `in-image` / `shared-runner` 的栈维度缺口）。该缺口需先决策「栈由源码树推断 / 由 env 声明 / carrier 加维度」，本 change 不预设结论。
- **不改** `deploy/deploy.sh` 的四处两栈枚举（注入 / 就绪门槛 / 回填 / `job_image_for`），归入口另一案。
- **不改** `machine-standards.md` §4.14（规则正文已在 skill 侧就位），本 change 只补规范层的归属与指针。
- **不做** 制品「二分改三分」的结构变更；等第二个非服务平台件真实出现再评估。

## Impact

- 规范：`norms/AGENTS-deploy.md`（§二.2 / §八 / §十）、`norms/AGENTS-glossary.md`（三词条）。
- 检查器：`skills/_shared/tests/check_norms.py`（引用目标与锚可达、元数据齐全）与 `and-norm-audit` 需在改动后复跑。
- 代码 / 部署：无影响。`skills/`、`deploy/`、`norms/agents-defaults.yaml` 的现有取值均不变。
- 消费方：项目侧部署文档与 `deploy/README.md` 若复述 runner 归属，需按新指针校正（改动面在实现阶段确认）。
