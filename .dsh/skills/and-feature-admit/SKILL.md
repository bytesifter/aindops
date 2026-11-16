---
name: and-feature-admit
version: 0.6.4
description: "master 侧准入收口（执行入口=master worktree，唯一合并 / 归档 / 收口主干结构的 skill）：对已准出、已推送的 feature 分支执行准入闭环——合并门禁判定（消费迭代三件套（技术方案阶段产出）与迭代分层证据（and-feature-qualify 产出），计划表态 + G3）、feature→master 合并（--no-ff）、变更归档、master 收口提交与发布（仅本次产物）、master 集成验证（部署 master + 完整测试）。当需要把已准出分支并入主干并归档 change 时使用。反触发：feature 侧准出（走 and-feature-qualify）、环境看管与游离态固化 + 会话回收（走 and-env-tidy）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# and-feature-admit 准入收口（执行入口=master worktree · 门禁 → 合并 → 归档 → 收口提交与发布 → 集成验证）

本 skill 是 master 侧**准入收口**的唯一入口，也是**唯一合并 / 归档 / 收口主干结构**的 skill（**证据类产物**由各产出 skill 各自提交推送，见 `../_shared/references/base-definition.md` §二）：对已准出、已推送的 feature 分支执行「合并门禁 → feature→master 合并 → 归档 → 收口提交与发布 → master 集成验证」闭环。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = feature 分支（合并）、master（收口提交）、change（归档）。

**标准权威源**：`references/integration-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`../_shared/worktree_merge_check.py`、`../_shared/worktree_inventory.py`、`../_shared/worktree_gate.py`、`../_shared/worktree_classify.py`。

## 目标（终态，AI 判定）

master 已含该 feature；其 change 已归档（spec 并入主 spec）；已在目标测试环境完成集成验证；产出集成收口报告；本地产物已提交、（领先则）已发布。

## 执行入口

**master worktree**。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `admit` | 流程 | 交付 | gate→execute→destroy | master 已集成 | merge gate | evidence, verification, reclaim |


## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `profile` | 验收档：`delivery` / `unit-only` | `delivery` |
| `only` | 只处理指定 change / 分支 | 全部待合并对象 |

- 当前机器取机器声明面（判据 `./norms/AGENTS-deploy.md` §九）`<声明面根>/machines/active`；部署环境另取（项目 `deploy/envs/`；机器与环境是不同输入）；其余参数默认来源：**本次输入 > skill 默认**。
- `unit-only` 只放宽「证据强度」（见 `references/integration-standards.md`），[禁止] 放宽安全红线。

## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；主干**结构**变更（合并 / 归档 / 收口结构提交）只有本 skill 可写；证据类产物由各产出 skill 各自提交推送。
- 目标机写入按操作类型分属：**git 归 skill**（base clone / fetch / worktree 建删）、**runtime 归入口 `deploy/deploy.sh`**（`build` / `up` / `check` / `test` / `smoke` / `recycle` / 可选 `warm`，见 `./norms/AGENTS-deploy.md`）；[禁止] 直连 `kubectl` / `helm` / 集群 API；[禁止] skill 操作目标机**非 git 文件 / 容器**。
- 不可逆动作（push master / 合并）失败即停；[禁止] `--force`。
- 语义冲突 [禁止] 自动决定解法；收口提交范围见 `references/integration-standards.md` §六。

（共享块见 `../_shared/references/safety-redlines.md`；运行时基础定义见 `../_shared/references/base-definition.md`。）

## 需要做的事（义务）

- **[门禁]** 执行入口 = master worktree。
- **[门禁]** 每个待合并对象通过合并门禁（计划表态 + G3 测试完整性；无计划即阻断，纯文档豁免成立时 G3 判 `not_applicable`）；未过 → 记「未合并（原因）」，不合并。
- **[门禁]** **迭代 ↔ change 双向一致**（判据 `./norms/AGENTS-openspec.md` §六「迭代与 change 的关系」）：待合并对象携带的 change 集（口径：三点 diff ∪ 工作树未提交 / 未跟踪，`_shared/worktree_branch_changes.py` 单一权威）[必须] 被被触碰迭代的 `**change 清单**` 声明（否则「孤儿 change」），清单成员 [必须] 都在携带集内（否则「声明了没做」）——记「未合并（原因）」，不合并；一条分支可承载多个 change（无基数限制）。机械判定由 `../_shared/worktree_merge_check.py` 的 `iteration_binding` 判定块承担（`judge()` 输出 `iteration_binding` 字段，违规原因透出顶层 reasons）。
- **[门禁]** 迭代三件套齐备且上下对齐（存在与对齐判据见 `./norms/AGENTS-docs.md` §1.8「迭代三件套齐备与对齐」）：机械面由 `../_shared/worktree_merge_check.py` 的 `docs_triad` 判定（按分支解析迭代目录；任一 missing / unfilled / structure / template-broken / inter-ref broken 即记「未合并（原因）」，不合并；纯文档豁免成立——页脚声明 `**形态**：纯文档` 且机械复核本轮 diff ⊆ 白名单通过，判据 `./norms/AGENTS-docs.md` §1.8「纯文档迭代豁免」——则 `docs_triad` 全 `exempt`，三件套义务整体豁免）；语义面（R 项 → 技术决策 → needed 层链覆盖）由 AI 在**准入时刻重判**并留痕（结论写入集成收口报告）——防准出后删文档的窗口。
- **[义务]** feature→master 合并（`--no-ff`，只本地）；冲突：机械自动解 / 语义停下交人。
- **[义务]** 合并后 [必须] 删除**本次的远端分支**（`git push origin --delete feature/<迭代>`），并把尖端 SHA 记入收口报告——远端删除不可回滚，SHA 是唯一还原线索；存量远端分支不在本步处理（走分支台账 + `and-feature-discard` 授权回收）。
- **[义务]** 合并后回收获分支 **生命周期临时对象**（对象类型与动作唯一权威 = `../_shared/references/lifecycle-object-contract.md` §二 / §三；判据与四态账投影 = `../_shared/references/reclaim-contract.md`）：**目标机工作树**经 ssh 直驱目标机 git `git worktree remove`、**ns + 镜像 tag** 经标准入口 `recycle --env <active> --branch <分支>`（幂等）、**测试过程产物（Job / pod / 一次性域）**由入口持有期（`ttlSecondsAfterFinished`）+ `test --collect` 收证即清 + 域随 `ns` 连带 GC，并删除该 feature 的**本地工作树（载体无关：`git worktree remove` 或宿主受控入口）+ 分支**。**会话**由本 skill 端到端收口：`archive_session` 直驱（传 `wait_cleanup_ms`，有界等待宿主 checkout 清理）→ 复核 `archivedSessionIds` → 归档返回的 `cleanup` 四态如实入报告（只陈述状态，不当作工作树已删的证据）。工具拒绝（会话仍有运行中回合 / 子代理 / 后台任务 / 定时提醒）记「宿主拒绝」；当前会话无该工具记「通道不可用」并回退宿主 UI 交人（保留 `blocked-host`），[禁止] 交给 `and-env-tidy`。本地工作树删除前置：所属会话已归档或不存在才可删。删除前置判据与终态核查的唯一权威见 `../_shared/references/safety-redlines.md` §三，本 SKILL 不复述；未收敛项记原因并入报告「异常」，[必须] 交 `and-feature-discard` **兜底**（乙档 / 丙档）。
- **[义务]** **长动作一律异步**：`build` / `up` / `warm` 与分钟级 `test` 用 `--async` 取句柄 + `wait --job` 轮询（burst 可多轮），wait 终态后 [必须] 经 `test --collect --job <句柄>` 收证再推进（Job Failed 也要收证，失败现场证据价值最高）；判定只读 `summary.json`，[禁止] 以 wait 的 rc 作测试结论；并按 `./norms/AGENTS-deploy.md` 的长动作义务转述存活与阶段。
- **[义务]** **内容面审计路由**：按迭代页脚 `**内容面**` 在准入时刻调对应审计 skill（`article`→`and-article-validate`、`norm`→`and-norm-audit`、`design`→`and-design-audit`、`mixed` 逐个），结论写入集成收口报告「内容面审计」小节。
- **[义务]** 归档资格【合并后复判】+ 归档。
- **[义务]** 收口提交与发布（提交范围 / 超范围停下 / 发布判据见 `references/integration-standards.md` §六，不复述）。
- **[义务][非门禁]** 经标准入口对 master 做集成验证：按 `../_shared/references/verification-pipeline.md` 的偏序执行（unit 先在 master worktree 本地跑；环境步再 **ensure-ready**、**供给**——skill 直驱目标机 git：base clone → `git worktree add <master worktree>` → `cd <worktree>/deploy`——并驱动入口，入口暴露 `warm` 时先驱动预热，再 `build` / `up` / `test --layer`）；档位 `delivery` 三层全跑 / `unit-only` 仅 unit → 出 `summary.json` 证据与报告；未就绪处置见 `./norms/AGENTS-deploy.md` §七（提示 + 环境层证据记 `not_executed`，不阻断收口）。

## 停止（目标塌）

非 master / 语义冲突交人 / git 写失败（merge / push / commit）/ 合并形态异常（`worktree_merge_form` 判 `bypassed` / `invalid` / 退出 2）。其余失败记账 + 继续。

## 标准驱动

- 门禁判据（计划表态 / G3）、合并、归档、收口提交与发布、master 集成验证、报告 [必须] 运行时引用 `references/integration-standards.md`（skill 内部唯一权威）。
- 归档钩子遵循 `./norms/AGENTS-openspec.md` §三；测试证据遵循 `./norms/AGENTS-test.md` §三。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 反触发

- feature 侧准出 / 固化 / 推送 → `and-feature-qualify`，不在本 skill 范围。
- 环境看管 / 游离态固化 / 清理回收 / 会话回收 → `and-env-tidy`，不在本 skill 范围。
- 普通 git 操作（改文件、rebase 等）不涉及准入收口 → 不触发本 skill。

## 与共享模块的协作边界

- 门禁判定经 `../_shared/worktree_merge_check.py`（只读确定性判定）+ AI 层语义判定。
- 执行入口门禁经 `../_shared/worktree_gate.py` G1 判定（只读，`inventory → gate`）。
- 盘点经 `../_shared/worktree_inventory.py` / `worktree_classify.py`（只读）。
- 本 skill 负责编排、合并、归档、收口提交与发布、报告。
