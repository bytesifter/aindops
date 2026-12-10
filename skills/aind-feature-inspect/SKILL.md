---
name: aind-feature-inspect
version: 0.1.3
description: "未合并迭代对象的只读勘察（执行入口=master worktree，硬顺序在 aind-env-tidy 之后）：读最近一份治理报告 / 分支台账的候选小节，逐个对象归纳主要内容、删除会丢什么、是否已被 master 取代，产出可挑选的废弃候选表与丢失清单；只读——不询问、不授权、不删除。当用户要求先看清「哪些未合并对象可废弃、删了会丢什么」时使用。反触发：受控删除与远端删除（走 aind-feature-discard）、环境盘点与看管（走 aind-env-tidy）、迭代退出主干（走 aind-feature-qualify / aind-feature-admit）。"
metadata:
  requires:
    bins: [git, python, opencode, openspec]
---

# aind-feature-inspect 废弃候选勘察（只读 · 执行入口=master）

本 skill 是**受控废弃的只读前半**：把治理报告 / 分支台账里的候选对象逐个摊开——主要内容、丢失清单、是否已被 master 取代——产出人可挑选的候选表。它**不询问授权、不删除任何东西**；删除归 `aind-feature-discard`。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = 候选清单中的**未合并**对象与**已合并派生残留**（只读，`git -C <目录>` 定向）。

**标准权威源**：`references/inspection-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`./skills/_shared/`（inventory / gate / classify，均只读判定）。

## 目标（终态，AI 判定）

一份候选勘察报告：每个候选对象带「主要内容 / 丢失清单 / 是否已被 master 取代 / 建议」，供人挑选；**无任何写动作**。

## 执行入口

**master worktree**；且 [必须] 存在本轮输入之一：分支台账（C 类孤儿，带尖端 SHA）或 `aind-env-tidy` 治理报告（硬顺序，见 `references/inspection-standards.md` §二）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `inspect` | 能力 | 环境 | observe→assess | — | — | report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `报告` | 可选 | 自动定位（见 `references/inspection-standards.md` §二） | 路径 | 不适用（无引擎消费面） | 取声明默认 |

- `报告`：候选来源（分支台账 C 类孤儿 + `aind-env-tidy` 报告作现场补充；均应带尖端 SHA）


## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；[禁止] 自主发现并删除——候选 [必须] 来自治理报告或分支台账。
- **只读**：[禁止] 任何 git 写动作（`branch -d` / `-D` / `worktree remove` / `--force` / `push --delete`）、[禁止] 会话删除、[禁止] 入口回收动词。
- [禁止] 替人做授权判断；只出候选表与丢失清单。
- 共享安全地板（不可逆动作 / 删除判据）见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）。

## 需要做的事（义务）

- **[门禁]** 执行入口按 `./skills/_shared/references/safety-redlines.md` §一 全 skill 权威表执行（锚点域 `governance`）；本 skill 的输入门槛：[必须] 存在本轮输入之一——`aind-env-tidy` 治理报告 / `aind-feature-admit` 收口报告的未收敛项 / 分支台账（三者皆无 → 停、提示先跑 `aind-env-tidy` 或出分支台账）。
- **[义务]** 读报告候选（六稳定小节的取法与优先级以 `references/inspection-standards.md` §二 / §三 为唯一权威；报告 = 菜单，非通行证）。
- **[义务]** 逐个归纳：**主要内容** + **删除会丢什么**（丢失清单）+ 是否已被 master 取代 + 建议（可弃 / 保留 / 需人工确认）。
- **[义务]** 丢失清单 [必须] 逐件带 `path | blob | proof`（可还原 = `blob-reachable`；不可还原 = `unreachable`）。
- **[义务]** 报告落盘（总览先落、结果补落），运行末提交并推送（见 `references/inspection-standards.md` §六）。

## 停止（目标塌）

非 master / 无治理报告与分支台账 / 单个对象复验不可读 / git 只读失败 / 调用者中断。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

- 本 skill 专属（候选来源与报告定位、报告=菜单口径、对象清单与丢失清单、报告要求）[必须] 运行时引用 `references/inspection-standards.md`（skill 内部唯一权威）。
- 文档层分工见 `./skills/_shared/references/closeout-orchestration.md` §四。
- 生命周期契约 [必须] 运行时引用 `./skills/_shared/references/lifecycle-object-contract.md`（A/B/C 唯一权威）：本 skill 只读 C 实例表。

## 反触发

- 受控删除 / 远端删除 / 逐对象授权 → `aind-feature-discard`，不在本 skill 范围。
- 环境盘点 / 看管 / 会话回收 → `aind-env-tidy`。
- 迭代退出主干 → `aind-feature-qualify` / `aind-feature-admit`。
- 普通 git 操作不涉及废弃勘察 → 不触发本 skill。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；盘点经 `./skills/_shared/`（只读），本 skill 负责归纳与报告。
- 契约文档：`./skills/_shared/references/`（inventory / gate / classify）。
