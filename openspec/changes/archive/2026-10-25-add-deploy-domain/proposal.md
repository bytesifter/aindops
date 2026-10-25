# Proposal

## Why

团队政策已拍板（规范侧由 `amend-norms-for-remote-execution` 落地）：执行机只跑 agent、一切测试执行远端、**先测试后构建**、测试路径零镜像构建。andops 自身因此卡死在中间态：本地工具链被禁止后，本仓单测失去合法载体——而 andops 没有 `deploy/` 标准入口，规范又不允许 skill 直接操作目标机的集群 / 容器（写权域：runtime 归入口）。同时，skill 收口流程（`and-feature-qualify` 与验证流水线契约）仍写着"unit 在当前 worktree 本地先跑"，与新政直接冲突。

## What Changes

- **新增 `deploy/` 构建部署域（退化但合规的入口）**：`deploy/deploy.sh` + `deploy/project.yaml`（+ `deploy/envs/`）。零工作负载项目形态：生产镜像清单为空；`up` 仅幂等建 ns；`test --layer unit` 在 ns 内以 Job 执行单测（共享 runner 镜像 + 挂载本分支 worktree，**零镜像构建**）；`check` / `smoke` / `recycle` 按空清单最小诚实实现。
- **测试阶段先于构建**：流水线偏序 `unit < build < up < systest < e2e` 保持不变，`unit` 的执行位置从"当前 worktree 本地、不等待目标机"改为"目标机 ns 内 Job、先于 build"。
- **退役本地 unit**：`skills/and-feature-qualify/SKILL.md`、`references/verify-standards.md` 与共享权威 `skills/_shared/references/verification-pipeline.md` 中所有"unit 本地先跑 / 本地产出"口径改为"经入口 `test --layer unit` 在目标机执行"；三个测试步一律经入口动词执行。
- **机器域新增共享 runner 镜像供给**：`and-machine-manage` 供给枚举增加测试 runner 镜像（python 栈 / node 栈，含 pytest / vitest / bash / ssh 客户端），预热进本地 registry——测试基础设施平台件，**非**应用构建基础镜像（应用不从它 build，不触"机器域不生产应用制品"红线）。
- **声明面翻转**：`.opencode/andops.yaml` 的 `env` 由 `skip` 改 `auto`；`openspec/config.yaml` 的目录结构 context 增补 `deploy/`。
- 显式认账的属性变化：andops 的 unit 证据从此依赖目标机就绪（101 不可达 → `not_executed`），不再"永远可跑"；应用数 N=0，2N+1 义务下限只剩端到端，单元证据继续由测试计划声明驱动。

## Capabilities

### New Capabilities

- `deploy-domain`: andops 自身构建部署域的行为契约——零工作负载项目的入口动词语义（空清单 build / 仅建 ns 的 up / 空 check 面 / ns Job 单测 / recycle），先测试后构建的阶段顺序，unit 经共享 runner 镜像 + 挂载 worktree 执行的零镜像构建路径，ns 幂等生存期。

### Modified Capabilities

- `and-machine-manage`: 供给的范围枚举增加"共享测试 runner 镜像"（python / node 栈）预热进本地 registry，及对应就绪判定项；采用声明的范围枚举随之更新（该 spec 的行为正文仍指向 skill 内部文件）。

## Impact

- 新增：`deploy/deploy.sh`、`deploy/project.yaml`、`deploy/envs/`、（按需）`deploy/` 内测试编排脚本。
- 修改：`skills/and-feature-qualify/SKILL.md` 与 `references/verify-standards.md`、`skills/_shared/references/verification-pipeline.md`、`skills/and-machine-manage/`（供给 references + tests）、`.opencode/andops.yaml`、`openspec/config.yaml`。
- spec：新增 `openspec/specs/deploy-domain/`；`openspec/specs/and-machine-manage/spec.md` 供给枚举扩一项。
- 依赖：**前置** `amend-norms-for-remote-execution` 已合并（执行机基线与 §三 改写生效）。
- 行为面：`and-feature-qualify` / `and-feature-admit` 对 andops 的收口从此走标准入口路径；`and-env-ready` 的环境层诊断对 andops 从"skip"转为活跃。
