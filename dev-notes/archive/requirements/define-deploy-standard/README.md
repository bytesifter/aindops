# 迭代需求：define-deploy-standard

> 本迭代把"目标机部署"从"各项目自定、靠人搬代码"收口为**一套开发/测试机部署接口规范**（`norms/AGENTS-deploy.md`），并把收口 / 看管 skill 与部署入口的边界收敛到单一权威；`myagent` 作为**参照实现**。
> 本文件是**迭代层需求文档（权威）**；openspec change `define-deploy-standard` 的 proposal / design 引用本文档（见 `norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。
> 最后更新：2026-10-07

## 一、概念对齐

- **部署接口规范 vs 共享契约**：前者约束"项目如何实现 `deploy/`"（跨项目 → `norms/`）；后者是 skill 之间共享的机制契约（`skills/_shared/references/`）。二者落点不同。
- **本地工作树 vs 目标机工作树**：前者是会话工作树（skill 本地域管）；后者是目标机上由入口供给的 git worktree（目标域管）。凡"工作树"必带限定语。
- **seed 三派生对象**：`seed` 同时派生**目标机工作树 / 命名空间 `ns` / 镜像 tag**，三者同生共死，随分支生命周期回收。

## 二、需求清单

| 编号 | 需求 | 归属 | 优先级 | 判据摘要 |
|------|------|------|--------|----------|
| R1 | 部署接口规范 | andops（`norms/`） | P0 | `norms/AGENTS-deploy.md` 含范围（仅开发/测试机）/ 入口约定 / 必须动词与读面 / git 级身份与 seed / 目标机基线 / 边界 / 三态；只写义务与不变量 + 三态 |
| R2 | 边界收敛单一权威 | andops | P0 | skill ↔ 入口边界（域划分 + 术语消歧 + 跨边不变量）只在规范一处；`safety-redlines` 仅指针 |
| R3 | 约定动词升为必须 | andops（规范） | P0 | `provision` / `recycle` + 就绪读面 `check --json` + 清单读面 `--json` 为入口 `[必须]` |
| R4 | 契约上提与分发 | andops | P0 | 删 `skills/_shared/references/deploy-contract.md`；引用改指规范；**不改 CLI**（靠 `AGENTS.md` 指针取规范）；登记路由 / 落点 / 术语 |
| R5 | 三件套行为修订 | andops（三 skill） | P0 | 先推后部署；驱动 `provision`；回收 seed 三派生对象；审计消费清单读面；测试经入口动词 |
| R6 | 参照实现 | myagent（外仓） | P1 | 按规范实现 `provision` / `recycle` / 清单读面；`build/up/clean` 的 seed 感知；**rev tag** |

## 三、需求详情

### R1 部署接口规范

**需求**：定义开发/测试机部署接口规范，明确实现 `deploy/` 的项目必须提供的能力面与边界。

**判据**：`norms/AGENTS-deploy.md` 存在，含 §一 范围（仅开发 / 测试机，不含生产）、§二 入口约定、§三 必须动词与读面、§四 git 级身份与 seed、§五 目标机基线、§六 边界、§七 三态、§八 清理归属；全文只含 `[必须]` / `[禁止]` 义务与不变量 + 三态，无编号流程步骤。

### R2 边界收敛单一权威

**需求**：把 skill ↔ 入口的边界（本地域 / 目标域划分、术语消歧、跨边"先推后拉"不变量）收敛到规范一处。

**判据**：边界正文仅在规范维护；`safety-redlines.md` §二 仅指针引用规范、不再复述强制正文。

### R3 约定动词升为必须

**判据**：规范 §三 将 `provision` / `recycle` 与两读面（就绪 `check --json`、清单 `--json`）标为入口 `[必须]`。

### R4 契约上提与分发

**判据**：`deploy-contract.md` 已删且全仓（`skills/`、`.opencode/skills/`）无残留引用；规范登记进 `AGENTS.md` §二、`norms/AGENTS-skill.md` §六、`norms/AGENTS-glossary.md`；副本同步脚本通过。

### R5 三件套行为修订

**判据**：`and-qualify` 改为先推后部署并驱动 `provision`；`and-admit` 合并后 `recycle` 回收三派生对象、集成验证驱动 `provision`；`and-tidy` 审计目标机三派生对象（消费清单读面）+ 兜底 `recycle`；测试经入口动词。

### R6 参照实现（myagent）

**需求**：`myagent/deploy/` 按规范实现接口，作为第一个合规实现，供其他项目参照。

**判据**：见 §四。

## 四、参照实现说明（myagent）

> 本 change 只定义规范与 skill 行为；以下属 `D:\code\myagent`（外仓）的实现范围，供其自身 change 承接。

- **`provision --env E --seed B`**：确保 `git`（缺则装）→ 确保基础 clone / fetch（`~/.andops/repos/<project>.git`，bare）→ `git worktree add` 到 `~/.andops/worktrees/<project>/<B>`；幂等。
- **`recycle --env E --seed B`**：回收该 seed 的目标机工作树 + ns + 镜像 tag；幂等（主 + 兜底可重入）。现 `clean` 仅回收 ns，需扩展 / 新增 `recycle`。
- **清单读面**：新增 `--json` 枚举"已供给 seed → { 目标机工作树, ns, 镜像 tag }"（现 `status` 是环境状态，不满足）。
- **seed 感知**：`build` / `up` / `down` / `reset` / `smoke` 现依赖固定 `REPO_DIR_ON_TARGET=/root/myagent`，需改为由 `seed` 派生的路径（现 `up` 强制 `cd ${REPO_DIR_ON_TARGET}`）。**BREAKING**：存量 env 的 `REPO_DIR_ON_TARGET` 语义需迁移。
- **rev tag**：`build-images.sh` 现镜像 tag = `Chart.appVersion`（`0.1.0`）+ `imagePullPolicy: IfNotPresent`，使"部署哪个 ref"不可观测；需改为 tag 绑定 rev，并贯通 `up` 的 helm set / chart image tag / `do_go` 的跳过判据。
- **目标机目录约定**：`~/.andops/repos/<project>.git` + `~/.andops/worktrees/<project>/<seed>`；路径为 `seed` 纯函数，`recycle --seed` 可定位。
- **基线**：目标机只需 `git` + `~/.ssh` 密钥；入口从持有项目仓的执行机驱动（经 ssh），自举（装 git / clone / 工作树）归入口。

## 五、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `define-deploy-standard` 的 `proposal.md` / `design.md` 引用本文档，不复述需求正文。
- 部署接口权威：`norms/AGENTS-deploy.md`。
