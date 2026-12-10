---
name: aind-feature-abandon
version: 0.1.1
description: "在途迭代的主动废弃（执行入口=master worktree，意图驱动，逐对象授权）：对确已无价值的在途迭代（change / worktree / 分支 / 会话）执行受控放弃——人指定对象 → 丢件清单 + dry_run 预览 → 逐对象授权 → 删除 change 目录 / 回收本地与远端迭代载体 / 归档会话 → 出废弃报告并交出「承接行处置单」。当用户要求放弃一个在途迭代、撤销承接、中止不再继续的 change 并清理其迭代载体时使用。反触发：已合并迭代载体的 git 回收与派生残留（走 aind-feature-discard 乙 / 丙档）、feature 侧准出与固化（走 aind-feature-qualify）、master 准入合并与归档（走 aind-feature-admit）、环境看管与候选清单（走 aind-env-tidy）、台账关闭（走 aind-workitem-close）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# aind-feature-abandon 在途迭代主动废弃（执行入口=master · 意图驱动 · 逐对象授权）

本 skill 是**在途迭代主动废弃的唯一入口**：由人指名放弃一个仍在开发 / 待合并的迭代，把它的 change 目录、worktree、分支、会话按对象清点、预览、授权后受控删除，并留下可复核的废弃报告。

它是 `aind-feature-discard` 的**意图驱动对照面**：discard 是候选驱动（候选 [必须] 来自治理报告 / 分支台账，硬顺序在 `aind-env-tidy` 之后）；abandon 不需要先跑盘点，但**授权与丢件清单纪律更严**（逐对象、禁批量）。生命周期动作 `abandon`、阶段 owner 与放弃边见 `./skills/_shared/references/lifecycle-object-contract.md` §三 / §五 / §六.9。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = 人指定的**未合并且在途**对象（change / 本地 worktree / 本地与远端 feature 分支），`git -C <目录>` 定向。**关联会话不在本 skill 操作面**（归档归 `aind-env-tidy`、实删归 `aind-feature-discard`），只作为交接项入报告。已合并迭代载体与派生残留不在本 skill 范围。

**标准权威源**：`references/abandon-standards.md`（skill 内部唯一权威）。
**共享引擎**：`./skills/_shared/`（gate / merge_check / inventory，均只读判定）。

## 目标（终态，AI 判定）

人指定的在途迭代已在**丢件清单预览 + 逐对象授权**下受控废弃：change 目录删除、迭代载体回收、会话归档、废弃报告落盘、「承接行处置单」交出；**master 与已合并迭代载体零触碰**，台账由治理线单写者关闭。

## 执行入口

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `abandon` | 流程 | 交付 | observe→assess→execute | 在途迭代已废弃 | 确认+丢件清单 | report, safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./skills/_shared/references/base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `objects` | 可选 | 空（须点名） | 文本 | 不适用（无引擎消费面） | 停止并报原因 |
| `dry_run` | 可选 | 关（只出清单） | 布尔 | 不适用（无引擎消费面） | 取声明默认 |

- `objects`：要放弃的迭代对象（change 名 / worktree 目录 / 本地或远端分支名；可多项）。
- `dry_run`：为真时只出丢件清单与删除计划，不执行任何删除。

## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；[禁止] 合并、归档、准出（归 `aind-feature-admit` / `aind-feature-qualify`）。
- **只碰未合并且在途**：已合并迭代载体归 `aind-feature-admit` 主回收、`aind-feature-discard` 乙 / 丙档；[禁止] 以 abandon 绕过合并门禁或删除已入主干的提交。
- **丢件清单先于删除 + 逐对象授权**：[禁止] 批量授权、[禁止] 未展示丢失内容即删除、[禁止] `rm -rf` 一把梭（change 目录删除 [必须] 先落丢件清单）。
- **[禁止] 写台账**：承接行关闭归 `aind-workitem-close`（治理线单写者），本 skill 只交处置单。
- **[禁止] 碰会话**：归档归 `aind-env-tidy`、实删归 `aind-feature-discard`；本 skill 只把关联会话列为交接项。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）。

## 需要做的事（义务）

- **[门禁]** 入口与对象门槛按 `./skills/_shared/references/closeout-orchestration.md` §一 的通用面执行；三件套 / 迭代绑定项不适用本 skill（废弃不判交付完整性）。
- **[义务]** **对象清点（只读）**：从台账 `承接:` 行反查该迭代的在途对象清单（change / 本地 worktree / 本地与远端 feature 分支 / 会话），逐对象核身份（`lifecycle-object-contract.md` A 表 `identity_kind`）；归属与机械判据指针 `./skills/_shared/references/reclaim-contract.md` §二。
- **[义务]** **丢件清单**：逐对象列「删除后不可还原」内容——未提交改动 / 未推送提交 / 未入库 blob / 未归档会话内容；`dry_run` 预览 [必须] 与清单同源（[禁止] 预览与执行两套口径）。
- **[义务]** **逐对象授权 + 执行**：经人确认后按对象逐个执行——change 目录删除（不是 archive）、`git worktree remove`（[禁止] `--force`）、未合并分支 `-D`（经授权）、远端 `push --delete`（单独确认）、会话经宿主归档 / 删除通道（前置见契约 §三）。
- **[义务]** **废弃报告**：落 `dev-notes/analysis/<YYYYMMDD>-feature-abandon-<feat_dir>/report.md`，含对象清单 / 丢件清单 / 授权记录 / 执行结果 / 未完成项；报告结构与字段判据 `references/abandon-standards.md` §六。
- **[义务]** **关联会话交接**：列出该迭代的关联会话（含子会话）作为交接项，交 `aind-env-tidy` 归档 / `aind-feature-discard` 实删；[禁止] 本 skill 直接归档或删除。
- **[义务]** **承接行处置单**：逐条给「编号 + 承接三段 + 建议终态」，交 `aind-workitem-close`；[禁止] 自行改台账。
- **[义务]** 运行末以**显式路径**提交并推送本轮废弃报告（`git add <报告路径>` → commit → push；[禁止] `git add -A`）。

## 停止（目标塌）

执行入口非 master → 停；对象不在台账承接面 / 无法核身份 → 停并报原因；对象已合并进 master → 停（归 admit / discard）；单对象 git 拒绝 → 该对象停、继续其他对象；人未授权 → 停（不猜）。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。
- 本 skill 专属（对象清点 / 授权形态 / 丢件清单 / 与 discard / admit 边界 / 报告要求）[必须] 运行时引用 `references/abandon-standards.md`。
- 生命周期对象 / 动作 / 阶段 owner [必须] 运行时引用 `./skills/_shared/references/lifecycle-object-contract.md`（A / B / C 唯一权威）：本 skill 承担 `abandon` 阶段 `abandon` 动作；[禁止] 接管 merge / archive / reclaim。
- 台账单写者与关闭交接面指针 `./skills/aind-workitem-close/SKILL.md`；报告契约 `./skills/_shared/references/report-contract.md`。

## 反触发

- 已合并迭代载体的 git 回收 / 派生残留（ns / 镜像 tag）→ `aind-feature-discard`（乙 / 丙档），不在本 skill 范围。
- feature 侧准出、固化、推送 → `aind-feature-qualify`；master 准入、合并、归档 → `aind-feature-admit`。
- 环境看管、游离态固化、会话闲置回收 → `aind-env-tidy`。
- 台账登记 / 定级 / 关闭 → `aind-workitem-*`（本 skill 只出处置单）。
- 普通 git 操作（改文件、rebase 等）不涉及放弃迭代 → 不触发本 skill。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；本 skill 的盘点 / 门禁 / 判定全部经 `./skills/_shared/` 模块执行（只读），本 skill 负责编排、丢件清单与写操作执行。
- 契约文档：`./skills/_shared/references/`（lifecycle-object / reclaim / report / safety）；宿主能力判据（sessions / worktrees）[必须] 指针引用 `./skills/_shared/references/inventory-contract.md` 的能力登记表。
- 与 `aind-feature-discard` 的边界：discard 候选 [必须] 来自治理报告 / 分支台账（候选驱动）；本 skill 由人指名（意图驱动）且逐对象授权；两 skill [禁止] 互相接单。
