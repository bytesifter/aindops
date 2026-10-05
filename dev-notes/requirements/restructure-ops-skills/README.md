# 迭代需求：restructure-ops-skills

> 本迭代把运维类 skill 从「单 skill 职责过载」重构为「三个职责单一、执行上下文明确的 skill」，补齐「开发后验证」空白，并接起「验证证据生产 → 消费」闭环。
> 本文件是**迭代层需求文档（权威）**；openspec change `restructure-ops-skills` 的 proposal / design 引用本文档（见 `norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。
> ⚠️ 修订：本迭代**部分需求已被后续迭代修订**——`converge-ops-skill-contracts`（集群操作契约 / 验证三态 / change 完整性门禁 / 保留阈值）与 `harden-ops-skill-flow`（见 `dev-notes/requirements/harden-ops-skill-flow/README.md`）。**R7（固化归属决策表）未被修订**，仍为 skill 引用的权威；涉及部署驱动（R8）、验证闭环（R2/R9）的口径以后续迭代为准。
> 最后更新：2026-10-04

## 一、概念对齐

- **游离 worktree**：git `detached == true`（HEAD 游离、无 checkout 分支）；opencode 新建 worktree 的初始态。**须按会话归属再分**：当前会话正在其中开发的（初始态）归 `and-verify`；其他会话 / 无会话的（残留）归 `and-local-governance`。
- **feature worktree**：checkout 在 `feature/<change>`，绑定 change、有开发会话、有代码修改。
- **and-verify 的执行现场**：当前会话所在 worktree（非 master）——`feature/<change>` 分支或游离态均可；游离态由 and-verify 固化第一步落 `feature/<change>` 分支再验证。
- **执行入口 vs 操作对象**：执行入口 = 当前会话所在 worktree 的分支（决定 skill 能否启动）；操作对象 = `git -C <目录>` 定向的目标（决定 skill 作用于谁）。两者正交。
- 命名警示：代码里的「活跃」指**会话活跃**（闲置时间维度），与 worktree「有无代码修改」不是同一维度；文档统一用「游离态 / feature 态」。

## 二、需求清单

| 编号 | 需求 | 归属 skill | 优先级 | 判据摘要 |
|------|------|-----------|--------|----------|
| R1 | 三个 skill 职责划分 | 全部 | P0 | 三个 skill 各自的执行入口与职责边界明确 |
| R2 | feature 侧验证闭环 | and-verify | P0 | feature worktree 内完成「固化 → 同步主干 → 冲突解决 → 部署 → 测试 → 报告 → 推送」 |
| R3 | master 侧集成收口 | and-integrate | P0 | 「合并门禁 → feature→master 合并 → 归档 → 固化 master（M 链）」 |
| R4 | master 侧环境看管 | and-local-governance | P0 | 「盘点 → 门禁 → 判定 → 游离态固化 → 清理/回收（仅干净对象）→ 报告」 |
| R5 | 执行入口门禁镜像 | 全部 | P1 | and-verify 拒绝 master；两治理 skill 拒绝非 master |
| R6 | 冲突解决业务逻辑判定 | and-verify | P1 | 无业务冲突自动解决、有业务冲突停下交人工 |
| R7 | 固化归属按 worktree 状态分 | ①②③ | P1 | 游离→③；feature→and-verify；master→and-integrate(M 链) |
| R8 | 部署引导实现 | and-verify | P2 | 驱动项目声明的部署入口；无声明则停下报告 |
| R9 | 测试证据生产/消费闭环 | and-verify / and-integrate | P1 | 报告落 `dev-notes/test-reports/`，门禁按「计划承诺 → 报告兑现」消费 |
| R10 | 能力可不唯一（设计原则） | 全部 | P2 | skill 按场景编排，共享底层能力与 `_shared/` 判定逻辑 |

## 三、需求详情

### R1 三个 skill 职责划分

**需求**：把运维能力拆为三个职责单一、执行入口明确的 skill——`and-verify`（feature 侧）、`and-integrate`（master 侧集成）、`and-local-governance`（master 侧环境看管）。

**判据**：三 skill 各自的执行入口与操作对象唯一且明确（见 R5）；任一 skill 不执行属于其他 skill 职责的动作。

### R2 feature 侧验证闭环（and-verify）

**需求**：`and-verify` 在**当前会话所在 worktree（非 master）**内完成「固化（游离态先落 `feature/<change>` 分支，再提交本次代码修改）→ 同步主干（merge master）→ 冲突解决 → 部署目标环境 → 分层测试 → 生成测试报告 → 推送分支」。隐含前提：当前 worktree 有代码修改。

**判据**：
- 流程顺序为「先合并 master、再验证」（master 为可信基线）。
- 验证通过后产出测试报告与已推送的 feature 分支。
- 报告按分层产出，可作为 master 侧合并门禁输入。

### R3 master 侧集成收口（and-integrate）

**需求**：`and-integrate` 在 master worktree 内完成「合并门禁判定 → feature→master 合并 → 变更归档 → 固化 master（M 链收口提交）」。它是唯一写主干的 skill。

**判据**：
- 合并门禁消费 `and-verify` 产出的测试报告与测试计划（R9 闭环）。
- 门禁未过不合并，未过原因记入报告。
- 归档在合并进 master 后执行；M 链在项目无 in-progress change 时才收口提交 master。

### R4 master 侧环境看管（and-local-governance）

**需求**：`and-local-governance` 在 master worktree 内完成「盘点四类对象 → 门禁 → 处置判定 → 游离态固化（落分支保工作）→ 清理/回收（仅干净对象）→ 报告」。

**判据**：
- 清理/回收仅针对「已合并 + 干净」的对象。
- 游离态脏对象 → 固化（落 `feature/<change>` 分支）。
- feature 态脏对象 → 不碰（归 `and-verify`），保留、报告。
- 治理报告落 `dev-notes/governance/`。

### R5 执行入口门禁镜像

**需求**：`and-verify` 拒绝在 master worktree 执行；`and-integrate` / `and-local-governance` 拒绝在非 master worktree 执行。执行入口与操作对象分离（D3）。

**判据**（执行入口 / 操作对象）：
- `and-verify`：入口 = 当前会话所在 worktree（非 master；`feature/<change>` 或游离态）；操作对象 = 当前 worktree（游离态固化第一步落分支）。
- `and-integrate`：入口 = master；操作对象 = feature 分支、master、change。
- `and-local-governance`：入口 = master；操作对象 = 全量 worktree/分支/会话（含游离）。

### R6 冲突解决业务逻辑判定

（同前）无业务冲突的机械冲突尝试自动解决；有业务冲突的语义冲突停下、给建议、交人工。

### R7 固化归属按「worktree 状态 × 会话归属」分（单一权威决策表）

**需求**：固化（能力不唯一）按「worktree 分支状态 × 会话归属」分属三个 skill。下表是本规则**唯一权威**，其余文档（design / SKILL.md / spec）只指针引用、不复述：

| worktree 分支状态 | 会话归属 | 固化/验证归属 | 说明 |
|------------------|---------|--------------|------|
| `master` | 当前会话 | `and-integrate` | M 链收口提交 |
| `feature/<change>` | 当前会话 | `and-verify` | 提交本次 feature worktree 改动 |
| 游离（`detached`，无 checkout 分支） | **当前会话** | `and-verify` | 固化第一步落 `feature/<change>` 分支，再提交/验证 |
| 游离（`detached`） | 其他会话 / 无会话 | `and-local-governance` | 残留兜底：落分支保工作 |
| `feature/<change>` | 其他会话 | 保留（`and-local-governance` 报告） | 待其持有者 `and-verify` |

**判据**：判据变量是「**是否当前会话所在的 worktree**」（可直接观测），而非「是否游离」——游离只是 opencode 新建 worktree 的初始态，不代表无人认领。三处固化在「对哪个对象、什么时机」上不同，底层动作（落分支 / 提交 / 合并 / 推送）约定统一（见 R10）。

### R8 部署引导实现

（同前）`and-verify` 部署时驱动项目声明的部署入口；无声明则停下报告。

### R9 测试证据生产/消费闭环

（同前）`and-verify` 生产测试报告，`and-integrate` 门禁按「计划承诺 → 报告兑现」消费。

### R10 能力可不唯一（设计原则）

**需求**：skill 允许共享底层能力（提交 / 合并 / 部署 / 盘点），不追求「每个能力唯一归属」；共享判定逻辑集中 `_shared/`。

**判据**：公共判定（双信号模型等）在 `_shared/` 单一来源维护，各 skill references 以指针引用、无正文复制；固化（R7）是「能力不唯一」的典型例。

## 四、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `openspec/changes/restructure-ops-skills/` 的 `proposal.md`、`design.md` 引用本文档，不复述需求正文。
