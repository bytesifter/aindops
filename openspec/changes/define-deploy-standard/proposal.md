# Proposal

## Why

目标机部署当前**没有接口标准**。现状是：入口假设目标机已存在一份 checkout（`REPO_DIR_ON_TARGET=/root/myagent`，固定），但**没有任何命令创建/更新它**——谁来"把分支的代码弄到目标机"无人负责。实测后果是**人用 tarball 把分支搬到测试机**（`myagent-src.tar.gz` / `myagent-branch.tgz` + 去 CRLF 脚本），并在 `/root` 堆出 26+ 个一次性脚本与临时目录；镜像 tag 固定 `ApplicationVersion`（`0.1.0`）+ `imagePullPolicy: IfNotPresent`，使"部署了哪个分支"不可观测。两台测试机（101/115）长出同一堆残骸，证明这是**系统缺失**而非个例。

同一根因暴露出**收口三件套与部署入口的边界没有封死**：只到"变更经入口"的口号，`worktree` 一词两义、集成测试归属悬空、`provision`/`recycle`/清单读面未被立为入口必须项、"先推后拉"时序不变量无单一归属。

而承载这些规则的 `skills/_shared/references/deploy-contract.md` **归属错位**：它放在"skill 之间共享契约"槽，但它约束的是"**项目如何实现 `deploy/`**"——是**跨项目规范**。因此，正确动作不是给某个项目加 change，而是**定义一套部署接口规范**（限开发/测试机），任何项目实现该接口即被收口三件套驱动；`myagent` 成为**参照实现**。

## What Changes

- **新增团队规范 `norms/AGENTS-deploy.md`**（开发/测试机部署接口规范 · 单一权威）：入口约定、必须动词与读面、git 级身份与 seed、目标机基线、skill↔入口边界、就绪三态。**只写义务/不变量（`[必须]`/`[禁止]`）+ 三态**，不写编号步骤，沿用既有规范风格。
- **规范范围显式限定**：仅适用于**开发 / 测试机器**的部署；生产部署（发布/审批/回滚/生产密钥）不在范围（归发布能力，另行定义）。
- **契约上提 + 分发靠指针**：删除 `skills/_shared/references/deploy-contract.md`，其正文上提为规范；skills 对它的引用改为团队规范引用（**不改 CLI**，靠项目 `AGENTS.md` 指针取规范）。
- **消费者措辞通用化**：规范内不点名 `and-admit`/`and-tidy`，用"收口 skill（生命终点）主回收 / 看管 skill 审计+兜底"等通用表述。
- **能力面立为必须**：`provision`（git 供给：装 git + 基础 clone/fetch + 按 seed 建工作树）、`recycle`（按 seed 回收：目标机工作树 + ns + 镜像）为入口 `[必须]` 动词；就绪读面 `check --json` 与**清单读面**（`--json` 枚举 seed 派生对象）为 `[必须]` 读面。
- **skill 行为修订**：and-qualify 改**先推分支后部署**并驱动 `provision`、测试经入口动词；and-admit 合并后回收 seed 三派生对象、集成验证驱动 deploy；and-tidy 审计目标机 seed 派生对象（消费清单读面）。
- **登记**：`AGENTS.md` §二 路由表加行；`norms/AGENTS-skill.md` §六 落点表加"项目接口规范"行；`norms/AGENTS-glossary.md` 加术语。
- **BREAKING**：入口 `REPO_DIR_ON_TARGET` 由"固定预置 checkout"改为"seed 派生路径"；镜像 tag 由静态 `ApplicationVersion` 改为 rev。

## Capabilities

### New Capabilities

无。本 change 为**团队规范新增 + 技能行为与共享边界**变更；规范正文落 `norms/`，skill 行为正文落 `skills/<name>/references/`，不产生 spec delta。

### Modified Capabilities

无 spec delta（`.openspec.yaml` 置 `skip_specs: true`）。依据本仓约定：skill 行为变更只维护在技能内部文件，`openspec/specs` 保留采用声明与指针（`and-qualify` spec 自身 Scenario「行为正文变更不同步 spec」即此约定）。

> 已发现的既有漂移（**不在本 change 修**）：`openspec/specs/and-qualify/spec.md` 的「部署驱动」仍为旧两态口径（"未声明则停下报告"），与现行标准矛盾；本 change 只记录。

## Impact

- **本仓（andops）**：
  - 新增规范：`norms/AGENTS-deploy.md`
  - 路由/落点/术语：`AGENTS.md`（§二）、`norms/AGENTS-skill.md`（§六）、`norms/AGENTS-glossary.md`
  - 删除：`skills/_shared/references/deploy-contract.md`（上提为规范）
  - skill：`skills/and-qualify/`、`skills/and-admit/`、`skills/and-tidy/`（`SKILL.md` + `references/*-standards.md`）、`skills/_shared/references/safety-redlines.md`（改指针）
  - 副本：`.opencode/skills/**`（`and update` 同步）
  - 文档/需求：`docs/ops-skills-manual.md`、`docs/process-vision.md`、`dev-notes/requirements/<新迭代>/README.md`
- **外仓（myagent）**：作为**参照实现**需按规范实现 `provision`/`recycle`/清单读面 + build/up/clean 的 seed 感知 + rev tag（本 change 只定义规范，不实现）。
- **运行时影响**：三 skill 的部署驱动、环境回收与治理审计；部署前提由"目标机已有 checkout"变为"入口供给 + 目标机可达 origin"。
- **迁移**：`.opencode/andops.yaml` 不变；存量环境 env 的 `REPO_DIR_ON_TARGET` 语义需重写（属参照实现侧）。
