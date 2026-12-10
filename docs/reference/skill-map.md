# 环资源清单（目标态）

## 1. 定位与读者

- **本文**：五环的**环资源清单（skill 层 + 机制层 + 判据层）**——skill 层目标清单与远期占位（§3 / §4）+ 三已建环机制层清单（§6）+ 判据层清单（§7），回答「哪一环、对什么对象、有哪些可调用 skill、机制层有哪些承载、判据面消费哪些规范与契约、还缺什么」。查表用，不叙事。
- **读者**：维护者、skill 作者、操作者。
- **不覆盖**：五环契约见 [loops.md](loops.md)；环的三部分结构定义见 [../architecture/system-model.md](../architecture/system-model.md) §3「环的三个部分」；skill 行为见各 `SKILL.md`；机制契约正文见 `../norms/` 与 `deploy/README.md`；本文不复制它们的正文。
- **口径**：只列**可调用 skill**（`skills/` 下有目录者）、**远期占位**（未实现、不建目录、不产生命令）、**机制承载**（入口 / 引擎 / 常驻文档 / 声明面）与**判据指针**（规范节 / 契约，只记「有 / 缺 + 指针」，缺口带台账锚或标「未登记」）。占位、机制缺口与判据指针都不是 skill，不出现在 `mode-matrix`，也不计入 skill 层计数。

## 2. 五环（闭环）

```text
                       价值链（闭环）

        +-------------+          +-------------+
        |   定义环    | -------> |   实现环    |
        |  （半建）    |          |  （已建）    |
        +------+------+          +------+------+
               ^                        |
       反馈/事故 |                        v
        +------+------+          +-------------+
        |   运营环    | <------- |   发布环    |
        | （未建）    |          | （未建）     |
        +-------------+          +-------------+

        +-----------------------------------------------------+
        |  环境环（并行外环：就绪 -> 供给 -> 盘点 -> 回收）     |
        +-----------------------------------------------------+
```

### 2.1 定义环

```text
        +--------------------------------------------------------+
        |                                                        |
        v                                                        |
   +---------+    +---------+    +---------+    +---------+     |
   |1 触发   |-->|2 采集    |-->|3 审计门  |-->|4 人拍板 |-----+
   |需求/问题|    |harvest   |    |upstream/ |    |接受/拒绝|     |
   |升级/审计|    |          |    |design/norm|   |/暂缓    |     |
   +---------+    +---------+    +---------+    +---------+     |
                                                    |           |
                                                    v           |
   +---------+    +---------+    +---------+    +---------+     |
   |7 交付   |<--|6 归档    |<--|5 复议点  |<--| (决定)  |     |
   |->实现环  |    |拒绝记理由 |    |暂缓写触发 |    |         |     |
   +---------+    +---------+    +---------+    +---------+     |
        |                                                        |
        +--------------------------------------------------------+
```

### 2.2 实现环

```text
        +--------------------------------------------------------+
        |                                                        |
        v                                                        |
   +---------+    +---------+    +---------+    +---------+     |
   |1 触发   |-->|2 立 change|-->|3 开发   |-->|4 准出    |-----+
   |定义接受 |    |propose  |    |apply    |    |qualify   |     |
   +---------+    +---------+    +---------+    +---------+     |
                                                    |           |
                                                    v           |
   +---------+    +---------+    +---------+    +---------+     |
   |7 回收   |<--|6 集成验证|<--|5 准入    |<--|判定     |     |
   |admit    |    |T2 三层   |    |admit    |    |assess   |     |
   +---------+    +---------+    +---------+    +---------+     |
        |                                                        |
        +--------------------------------------------------------+
```

- **中途放弃（abandon）**：从「3 开发」旁路到 `aind-feature-abandon`（change 目录删除 / 载体回收 / 关联会话交接），不经 4 准出与 5 准入；实现环 [禁止] 用该路径回收已合并载体（归 6 准入 / 环境环 discard）。

### 2.3 环境环（并行外环）

```text
        +--------------------------------------------------------+
        |                                                        |
        v                                                        |
   +---------+    +---------+    +---------+    +---------+     |
   |1 接入   |-->|2 就绪    |-->|3 供给    |-->|4 部署    |-----+
   |diagnose |    |fix/warm  |    |provision |    |deploy.sh |     |
   +---------+    +---------+    +---------+    +---------+     |
                                                    |           |
                                                    v           |
   +---------+    +---------+    +---------+    +---------+     |
   |8 本机   |<--|7 废弃    |<--|6 看管    |<--|5 盘点    |     |
   |localenv |    |discard   |    |tidy      |    |inventory |     |
   +---------+    +---------+    +---------+    +---------+     |
        |                                                        |
        +--------------------------------------------------------+
```

### 2.4 发布环 / 2.5 运营环

发布环 / 运营环为模板占位（不计入 28 skill 计数）。发布输入 = 实现环的已合并 master + 证据 + 候选制品；输出 = AINDops 已发布版本 / 回滚记录（发布能力未来可被其他产品借用发自己的版本）。运营输入 = 已发布版本 + 安装验证；观测对象 = AINDops 在所有安装处的使用行为（安装实例 / 使用行为 / 使用成本 / 使用事故 / 使用反馈）；输出 = 使用反馈回定义环。宿主产品自身的线上运营不在范围。

## 3. 环内 skill（目标态 29）

| 环 | 对象 | 能力 | skill |
|---|---|---|---|
| 定义 | 需求 / 问题 / 变更声明 | 采集 | `aind-requirement-harvest` |
| 定义 | 迭代文档 | 三件套起草 | `aind-iteration-draft` |
| 实现 | change / 迭代 / 分支 / 证据 | 准出 | `aind-feature-qualify` |
| 实现 | 同上 | 只读判定 | `aind-feature-assess` |
| 实现 | master / change | 准入 / 合并 / 归档 | `aind-feature-admit` |
| 实现 | change / 迭代 / 分支 | 撤销承接（在途废弃） | `aind-feature-abandon` |
| 环境 | 项目环境 | 诊断 | `aind-env-diagnose` |
| 环境 | 项目环境 | 修复 | `aind-env-fix` |
| 环境 | 项目环境 | 预热 | `aind-env-warm` |
| 环境 | 环境残留 | 看管执行 | `aind-env-tidy` |
| 环境 | 环境残留 | 只报 | `aind-env-inspect` |
| 环境 | 交付载体 | 废弃执行 | `aind-feature-discard` |
| 环境 | 交付载体 | 只报 | `aind-feature-inspect` |
| 环境 | 本机 | 清理 | `aind-localenv-clean` |
| 环境 | 本机 | 迁移 | `aind-localenv-migrate` |
| 环境 | worktree / 会话 / ns / 镜像 | 盘点 | `aind-worktree-audit` |
| 环境 | 基础设施·机器 | 供给 | `aind-machine-provision` |
| 环境 | 基础设施·机器 | 修复 | `aind-machine-repair` |
| 环境 | 基础设施·机器 | 观测 | `aind-machine-observe` |
| 环境 | 基础设施·机器 | 退役 | `aind-machine-retire` |
| 治理 | 台账 | 登记 | `aind-workitem-register` |
| 治理 | 台账 | 定级 | `aind-workitem-grade` |
| 治理 | 台账 | 关闭 | `aind-workitem-close` |
| 治理 | 台账 | 派发 | `aind-workitem-dispatch` |
| 全环 | 规范 | 审计 | `aind-norm-audit` |
| 全环 | 设计文档 | 审计 | `aind-design-audit` |
| 全环 | 实现 | 审计 | `aind-implementation-audit` |
| 全环 | change 上游 | 审计 | `aind-upstream-audit` |
| 全环 | 文章 | 校验 | `aind-article-validate` |

计数：定义 2 + 实现 4 + 环境 14 + 治理 4 + 全环 5 = **29**。

## 4. 远期占位（未实现 · 不可调用 · 不建目录）

| 环 | 能力 | 说明 |
|---|---|---|
| 发布 | release / approve / deploy / rollback | 版本与 tag、发布审批、发布部署、回滚；待发布环立项（能力可借给其他产品发版） |
| 运营 | monitor / incident / feedback | 使用观测、使用事故处置、使用反馈；待运营环立项（观测对象 = AINDops 在所有安装处的使用行为） |
| 实现 | 迭代 abandon（在途迭代主动放弃） | 生命周期缺意图路径：A 表 `consumed_by` 只有 merge、B 表无 abandon 动作；D-22 在册待立项（拟立 `add-iteration-abandon-skill`），机制面随其立项落地 |
| 环境 | 独立部署编排 skill | 不经收口链直接部署指定分支到测试环境，编排入口既有动词族（check / warm / build / up / smoke）；需求未登记，待 master 侧登记 |
| 环境 | registry / cluster / network / storage / monitor / runtime | 基础设施对象面拆分；当前由机器域四个 skill 覆盖，出现独立门 / owner 时再拆 |

## 5. 命名与计数口径

- skill 名 = `aind-<对象>-<动作>`，对象段单词、动作段 [必须] 为动词。
- 名称即命令名（宿主按目录生成），skill 层目标态 29 条，独立计数；机制层清单（§6）只记承载与缺口、另行计数，[禁止] 并入 29；占位**不产生命令、不建目录、不计数**。
- mode 长期保留：每个 skill 的 `SKILL.md` 保留恰好一行 mode，类型 / 环 / 线 / path / 终态 / 门 / 契约仍由 mode 声明。
- 旧名终检：`norms/core/retired-names.yaml` 登记退役名；活跃面 0 命中。

## 6. 机制层清单（三已建环）

环 = skill 部分 + 机制部分 + 判据部分（定义见 [system-model §3](../architecture/system-model.md)「环的三个部分」）。本节只记**机制部分**的承载与缺口：每行「有 / 缺 + 指针」，不复述契约正文；skill 部分见 §3，判据部分见 §7，skill 侧缺口见 §4 占位与 charter §七 缺行。

### 6.1 定义环

| 步骤 | 机制承载 | 状态 | 锚 / 指针 |
|---|---|---|---|
| 采集 | 采集报告容器 `dev-notes/analysis/` | [有] | `norms/core/AGENTS-docs.md` §1.8 |
| 审计门 | 规范 / skill 契约检查器（机器读面 + 人读面，双文件实现） | [有] | `skills/_shared/tests/check_norms.py` / `check_skill_contracts.py` |
| 拍板与处置 | 台账终态容器（已拒绝 / 暂缓 + 理由 + 复议触发点） | [有] | `dev-notes/backlog.md` 头部口径 |
| 台账事件化 | append-only 事件源 + 查询 / 派发面 | (缺) | D-27（在册，已立项 ledger-event-store） |
| 撤承接 | 已派发需求的反向动作（撤「三段承接」） | (缺) | 未登记（依赖台账事件面） |
| 评测 | 评测结论的证据形态与落点 | (缺) | 未登记 |

### 6.2 实现环

| 步骤 | 机制承载 | 状态 | 锚 / 指针 |
|---|---|---|---|
| 立 change | openspec 工作台（changes/ + schema 声明） | [有] | `openspec/config.yaml` |
| 开发 | worktree 分治与分支身份链 | [有] | `norms/flow/AGENTS-workbench.md` §六 |
| 门禁 | 合并门禁引擎（机械事实取数） | [有] | `skills/_shared/worktree_merge_check.py` |
| 集成验证 | 入口测试动词 + 运行实例表 lifecycle.json | [有] | `deploy/README.md`；`skills/_shared/references/lifecycle-object-contract.md` |
| 在途放弃（abandon） | 生命周期 B 表 abandon 动作、change 定义受控退出 | (缺) | D-22（在册待立项） |
| 主干撤回（revert） | revert 的门 / 授权形态 / 台账回写 | (缺) | 未登记 |

### 6.3 环境环

| 步骤 | 机制承载 | 状态 | 锚 / 指针 |
|---|---|---|---|
| 接入 / 就绪 | 五面诊断引擎 + 声明面（aindops.yaml / project.yaml / envs/ / machines/） | [有] | `deploy/README.md`；`aind-env-diagnose` references |
| 供给 | 机器域能力单元集 + 集群基线 | [有] | `aind-machine-provision` references |
| 部署 | 入口动词族（见 `norms/flow/AGENTS-deploy.md` §三：必备 7 / 可选 2；本 adapter 暴露 8，`prune` 判据待补、`warm` 未暴露） | [有] | `deploy/deploy.sh`；契约权威 `norms/flow/AGENTS-deploy.md` |
| 盘点 | 盘点引擎（worktree / 会话 / ns / 镜像投影） | [有] | `skills/_shared/worktree_inventory.py` |
| 盘点（范围过滤） | `--only` / `--item` / `--since` 与分片输出 | (缺) | D-24（在册，已立项 scope-aind-shard-inventory-output） |
| 看管 | 治理报告容器 + 宿主会话归档工具通道 | [有] | `dev-notes/governance/`；D-07 已交付 |
| 看管（触发） | 会话回收独立触发面 | (缺) | D-19（在册） |
| 废弃（回收动词） | 入口派生残留回收动词（ns / 镜像 tag） | [有] | `norms/flow/AGENTS-deploy.md` §三 |
| 废弃（意图入口） | 意图驱动的废弃入口（按对象点名废弃） | (缺) | 未登记（`charter` §七 / `loops` §4）；承接台账 D-22（`add-iteration-abandon-skill`，待立项） |
| 本机 | OS catalog 边界 + 应用状态回收适配器 | [有] | `aind-localenv-clean` references |

## 7. 判据层清单（三已建环）

判据部分是**指针面**：规范权威在 [`../../norms/`](../../norms/)，契约权威在 [`../../norms/core/`](../../norms/core/)（skill 侧为生成快照）；本节只记「本环消费哪些」，不复述正文，也不并入 §3 的 skill 计数。

| 环 | 规范指针（节） | 契约指针 |
|---|---|---|
| 定义 | [`AGENTS-writing`](../../norms/core/AGENTS-writing.md) / [`AGENTS-docs`](../../norms/core/AGENTS-docs.md) §1.8 / [`AGENTS-project`](../../norms/core/AGENTS-project.md) | 采集报告容器；审计报告体例；[`ledger-contract`](../../norms/core/ledger-contract.md) |
| 实现 | [`AGENTS-test`](../../norms/core/AGENTS-test.md) §1-§3 / [`AGENTS-docs`](../../norms/core/AGENTS-docs.md) §1.8 / [`AGENTS-workbench`](../../norms/flow/AGENTS-workbench.md) §六 / [`AGENTS-deploy`](../../norms/flow/AGENTS-deploy.md) | [`gate-rubric`](../../norms/core/gate-rubric.md) / [`closeout-orchestration`](../../norms/core/closeout-orchestration.md) / [`lifecycle-object-contract`](../../norms/core/lifecycle-object-contract.md) / [`evidence-contract`](../../norms/core/evidence-contract.md) / [`report-contract`](../../norms/core/report-contract.md) |
| 环境 | [`AGENTS-deploy`](../../norms/flow/AGENTS-deploy.md) §三 / §八 | [`declaration-contract`](../../norms/core/declaration-contract.md) / [`inventory-contract`](../../norms/core/inventory-contract.md) / [`reclaim-contract`](../../norms/core/reclaim-contract.md) / [`safety-redlines`](../../norms/core/safety-redlines.md) / [`lifecycle-object-contract`](../../norms/core/lifecycle-object-contract.md) |
| 治理 | [`AGENTS-priority`](../../norms/flow/AGENTS-priority.md) §七 | [`ledger-contract`](../../norms/core/ledger-contract.md) |
| 发布 / 运营 | 未建 | 未建 |

**最后更新**：2026-12-09
**版本**：1.3.0
