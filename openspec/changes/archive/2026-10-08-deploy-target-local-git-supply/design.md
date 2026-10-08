# Design

## Context

动机见 `proposal.md - Why`。补设计所需的现状与约束（已核对本仓与本机可读的 myagent `deploy/`）：

- **迭代层权威需求**：`dev-notes/requirements/deploy-target-local-git-supply/README.md`（本 design 引用而不复述；含目标形态、参照实现说明、迁移与回滚）。

- **现行规范来源**：`norms/AGENTS-deploy.md`（v1.0）由 change `define-deploy-standard`（2026-10-07）确立，模型 = 入口 `provision` 自举目标机工作树 + 入口从执行机经 ssh 驱动 + 消费方只传 `--env --seed`。其参照实现（myagent）在 `define-deploy-standard` 的 `tasks.md` 中**显式排除**，外仓 change 未建，故规范已立、实现未跟上。
- **已核实的入口事实**（myagent `deploy/deploy.sh`，外仓）：无 `provision` / `recycle` / 清单读面；`--seed` 只用于合成 ns；`REPO_DIR_ON_TARGET` 缺省 `/root/myagent`（`deploy.sh:357`）；`up` 在目标机 `cd ${REPO_DIR_ON_TARGET} && helm ...`（`deploy.sh:550`）；构建机 `BUILD_HOST` 缺省 = `HOST`（`deploy.sh:389`，即**构建在目标机**）；镜像 tag = `Chart.appVersion`（`deploy.sh:945`）。
- **收敛的期望流程**（本 change 的目标形态）：skill 用 `git worktree` 在目标机检出迭代分支 → 进入该 worktree 的 `deploy/` → 入口在**目标机本地**做分支部署。
- **约束**：`norms/**` 不随分发、靠项目 `AGENTS.md` 指针取；skill 行为正文在 `skills/<name>/references/`；`.opencode/skills/**` 为副本需同步；`openspec/specs` 只保留采用声明与指针（规范变更 `skip_specs`）。

## Goals / Non-Goals

**Goals：**

- 把 `norms/AGENTS-deploy.md` 改绑到「git 归 skill / runtime 归入口」模型，并瘦身为**只含契约面 + 不变量 + 三态**。
- 三件套（`and-qualify` / `and-admit` / `and-tidy`）的部署与回收口径统一到该模型。
- 连带面（`AGENTS.md` 描述 / glossary / 手册 / 愿景 / 共享红线 / 报告模板）口径一致。

**Non-Goals：**

- 不实现 myagent（外仓；仅写参照实现说明）。
- 不覆盖生产部署。
- 不改 CLI 分发面（`norms` 靠指针取，不新增拷贝）。
- 不引入 spec delta。
- 不修与部署无关的既有漂移（`archive` 报错口径矛盾、`recycle_scope` 悬空、`idle_days` 命名、报告文件名撞车等）——仅修与本次必改行同源的项。

## Decisions

### D1 换轴：git 归 skill，runtime 归入口

**决策**：把 skill↔入口 的划分轴从「本地域 / 目标域」（机器）换成「**git / runtime**」（操作类型）：目标机的 git（clone / fetch / worktree 建删 / 清单）归 skill；目标机的 runtime（build / up / ns / 镜像 tag / check）归入口。

**理由**：期望流程要求 skill 在目标机检出分支（git）并进入其 `deploy/` 执行（runtime），机器维度不再能表达分工。
**备选**：保留「本地域 / 目标域」→ 否决（skill 直驱目标机 git 后，"目标域" 不再是入口独占）。

### D2 入口在目标机本地执行（推翻 D14）

**决策**：入口 `deploy/deploy.sh` 在**目标机本地**、于迭代分支 worktree 内执行；由执行机经 ssh 驱动。

**理由**：`define-deploy-standard` D14 否决"目标机本地执行"的前提是"当时无 git 供给通道 → 只能退回 tarball（递归无解）"。`provision` 的 git 供给已解开该递归：入口版本 = 所部署分支，不再自举。
**备选**：保留入口从执行机 ssh 驱动（X 模型）→ 否决（与"进入 deploy 里面"的目标形态不符，且 `up` 会多一次 ssh 回目标机）。

### D3 skill 直驱目标机 git（并幂等确保 base clone）

**决策**：目标机 git 的写权归 skill：缺 base clone 则 `git clone --bare`，否则 `fetch`；`git worktree add/remove` 由 skill 执行。规范 §四「禁止消费方 clone / 初始化」、§六「禁止 skill 直接操作目标机 git」放宽为"git 允许、非 git 文件/容器仍禁止"。

**理由**：期望流程明确"skill 直驱 + 目标机 git 开放给 skill"；worktree 创建发生在"入口尚不存在"之时，只能由 skill 完成。
**备选**：入口 `provision` 建 worktree（Y2）→ 否决（用户选区为 Y1；且 Y2 需一个 base 副本承载入口，导入额外引导面）。

### D4 目标机目录约定升为共享契约

**决策**：`~/.andops/repos/<project>.git`（base clone，机器域）+ `~/.andops/worktrees/<project>/<seed>`（迭代分支 worktree，seed 域）；路径为 `seed` 纯函数。**skill 计算路径并 `cd` 进入；入口不读路径，用自身工作目录（`REPO_ROOT=pwd`）**。

**理由**：skill 建/删 worktree 必须能算出路径 → 路径不再是入口私有，而是 skill↔入口 共享契约（写进规范单一处）。
**备选**：路径仍"入口拥有、消费方禁止读取"（现行 §四）→ 否决（与 skill 建 worktree 自相矛盾）。

### D5 seed 语义与身份

**决策**：`seed` = 分支名（原样传）；`ns = <前缀>-<seed>` 与镜像 tag 由入口从 `seed` 派生（skill 不拼 ns）；**镜像身份绑 rev**。清单读面退场（skill 用 `git worktree list` 自得 worktree 清单）。

**理由**：保留规范的动机性失败点防护（"部署了哪个 ref 不可观测"、环境隔离）；清单读面在 skill 直驱 git 后冗余。
**备选**：保留清单读面 `--json` → 降级为可选项（不再 `[必须]`）。

### D6 入口动词终集：`build / up / check / smoke / recycle`

**决策**：`provision` 退场；入口保留构建/部署/就绪/冒烟/回收。`check --json`（含凭据缺失 reason）为就绪读面。

**理由**：供给已归 skill；入口只剩 runtime 动词。**备选**：保留 `provision` 作兼容壳 → 否决（无调用方）。

### D7 回收拆分与同生共死

**决策**：`seed` 三派生对象回收拆分——**目标机 worktree 归 skill**（`git worktree remove`）；**ns + 镜像 tag 归入口** `recycle --env <活跃环境> --seed <分支>`。三者仍"同生共死"（分支生命终点一起回收）；skill 侧的 worktree 删除不采用 `-D` / `--force`，git 拒绝即停。

**理由**：供给拆分决定回收拆分；同生共死的不变量保留以防孤儿。
**备选**：回收全归入口 → 否决（入口不碰 git）；回收全归 skill → 否决（ns/tag 属 runtime）。

### D8 破坏性动作归属

**决策**：目标机 **git** 破坏性动作（worktree 删除）由 **skill 自守**（复用 `safety-redlines.md`：禁 `-D` / `--force`、拒绝即停）；集群/runtime 破坏性动作仍由**入口自身门禁**（如 `--yes`）。规范 §七「破坏性动作归入口门禁」据此扩写。

**理由**：skill 取得 git 写权后，护栏须随归属走。

### D9 规范瘦身判据

**决策**：`norms/AGENTS-deploy.md` 只保留三类内容——**契约面**（入口路径 / 动词 / `check` 读面 / seed→ns+tag / rev）、**不变量**（先推后拉 / 同生共死 / 目录约定）、**就绪三态**。凡属"机制"（怎么 clone/worktree/自举）或"防御性禁令"（禁止无人打算做的事）一律删除或改写。版本 `1.0 → 2.0`（BREAKING）。

**理由**：v1.0 的价值密度低，根因是它绑旧模型；瘦身后每一条都对应"谁必须做什么才能不坏"。

### D10 连带面

**决策**：同步改 `AGENTS.md` §二 描述、`norms/AGENTS-glossary.md`（部署接口规范 / 目标机工作树 / seed 派生三对象 三条术语）、`docs/ops-skills-manual.md` §五、`docs/process-vision.md` 部署段、`skills/_shared/references/safety-redlines.md` §二、`skills/_shared/templates/governance-report.md`「环境回收」节；并新建 `dev-notes/requirements/<本迭代>/README.md` 记参照实现说明。

## Risks / Trade-offs

- **[skill 直驱目标机 git，护栏变薄]** → 复用 `safety-redlines.md` 红线并新增"目标机 git 破坏性归 skill 自守"；破坏性动作显式确认。
- **[路径约定成跨机共享契约，任一侧改动需同步]** → 目录约定只在规范一处维护，入口不复述、不读路径。
- **[多目标并行需 skill 逐个 ssh 驱动]** → 记入编排；接受（目标机数量小）。
- **[规范取不到（norms 不旅行）]** → 沿用既有 `AGENTS.md` 指针机制，属已知前提，不因此扩 CLI。
- **[myagent 未实现 → 闭环对 myagent 仍跑不通]** → 本 change 只写参照实现说明；闭环落地依赖 myagent 侧 change，与 `define-deploy-standard` 同一已知风险。

## Migration Plan

1. 重写 `norms/AGENTS-deploy.md`（1.0→2.0）→ 同步 `AGENTS.md` §二描述 / glossary / skill 手册 / 愿景 / 共享红线 / 报告模板 → 重写三件套 references 部署/回收段 → 新增迭代需求文档 → 副本同步、契约自检。
2. 外仓 myagent 侧另立 change 承接实现。
3. 回滚：纯文本改动，`git revert`；无数据迁移。

## Open Questions

- **镜像回收粒度**：`recycle` 是否清镜像 tag，还是在制品销毁层统一清（沿用 `define-deploy-standard` 延后项，不阻断本 change）。
