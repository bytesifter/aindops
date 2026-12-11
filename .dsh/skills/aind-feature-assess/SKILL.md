---
name: aind-feature-assess
version: 0.1.3
description: "准入准出判定器（能力，只读出结论）：消费迭代 / 分支 / 证据 / 审计报告，调用 worktree_merge_check.py 取机械事实，按 gate-rubric 做语义判据，输出 findings + recommended_disposition；[禁止] 放行 / 阻断 / 合并 / 归档。供 aind-feature-qualify 与 aind-feature-admit 共用，消除两份重复的准入准出语义判断。当需要「这个分支现在能不能过门禁」的可复核判定时使用。反触发：feature 准出编排（走 aind-feature-qualify）、master 准入合并归档（走 aind-feature-admit）、项目审计（走 aind-project-audit）。"
metadata:
  requires:
    bins: [git, python]
---

# aind-feature-assess 准入准出判定器（能力 · 只读 · 出建议不出放行）

本 skill 是 **准入 / 准出判定的唯一能力**：把「分支 / 迭代 / 证据 / 审计」的机械事实与语义判据合成 `findings + recommended_disposition`。它**不做 gate**：放行 / 阻断仍归 `aind-feature-qualify` / `aind-feature-admit` 的流程。

**标准权威源**：`references/assessment-standards.md`（skill 内部唯一权威）；判据正文 `./skills/_shared/references/gate-rubric.md`。
**共享引擎**：`./skills/_shared/worktree_merge_check.py`。
> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 目标（终态，AI 判定）

产出一份可复核的评估结论：`findings[]`（每条带 gate / status / source / reason）+ `recommended_disposition`（allow / block / needs_human）；[禁止] 出现 `allowed`。

## 执行入口

任意包含 AINDops 仓库的 worktree（只读）；[禁止] 在无 git 仓库 / 无迭代目录的环境推断。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `assess` | 能力 | 交付 | observe→assess | — | — | evidence, verification |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `dir` | 可选 | 当前目录 | 文本 | skills/aind-feature-assess/scripts/assess.py --dir | 取声明默认 |
| `ref` | 可选 | `HEAD` | 文本 | skills/aind-feature-assess/scripts/assess.py --ref | 取声明默认 |
| `base` | 可选 | `master` | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `iteration` | 可选 | 按分支解析 | 文本 | skills/aind-feature-assess/scripts/assess.py --iteration | 取声明默认 |
| `profile` | 可选 | `delivery` | 枚举(见标准驱动) | skills/aind-feature-assess/scripts/assess.py --profile | 取声明默认 |
| `semantic` | 可选 | 空 | 布尔 | skills/aind-feature-assess/scripts/assess.py --semantic | 取声明默认 |

- `dir`：仓库 / worktree 目录
- `ref`：待判 ref
- `base`：比较基
- `iteration`：迭代目录名
- `profile`：档位
- `semantic`：语义 findings JSON（AI 产出）


## 安全红线（永久）

- **只读**：不 commit / push / merge / archive / 删除；[禁止] 写主干结构。
- **不做 gate**：只出 `recommended_disposition`；[禁止] 输出 `allowed`、[禁止] 阻断流程。
- 机械面 [禁止] 重写引擎判据；只调用 `worktree_merge_check.py`。
- 语义 findings [必须] 带来源（文件 + 行 / 报告路径）；无来源视为 `unknown`。

## 义务

- **[义务]** 调 `scripts/assess.py` 取机械 findings（引擎字段映射）。
- **[义务]** 按 `gate-rubric.md` §三 做语义判据：triad_chain / evidence_shape / task_judgment / content_face / waiver。
- **[义务]** 合并 findings，按 §五 计算 `recommended_disposition`：任一 fail → block；任一 unknown / needs_human → needs_human；全 pass → allow。
- **[义务]** 输出报告片段：findings 表 + disposition + 来源；[禁止] 另造报告文件。
- **[义务]** 结论随调用方报告提交；评估器自身不提交。

## 停止（目标塌）

引擎不可执行 / 输入不可读 / 迭代解析失败 / git 仓库不可用 → 停，报告原因；语义不确定 → `unknown` / `needs_human`，不猜。

## 标准驱动

- 机械映射、语义判据、findings schema、disposition、边界 [必须] 运行时引用 `references/assessment-standards.md` 与 `./skills/_shared/references/gate-rubric.md`。
- 测试证据判据遵循 `./norms/flow/AGENTS-test-flow.md` §1.2；迭代三件套判据遵循 `./norms/core/AGENTS-docs.md` §1.8。

## 反触发

- feature 准出编排 / 固化 / 推送 → `aind-feature-qualify`，不在本 skill。
- master 准入 / 合并 / 归档 / 收口 → `aind-feature-admit`，不在本 skill。
- 内容面审计 → aind-project-audit；本 skill 只消费审计报告，不替代审计。
- 普通 git 操作不触发。

## 与共享模块的协作边界

- 机械判定经 `./skills/_shared/worktree_merge_check.py`（只读）。
- 本 skill 负责评估与报告片段；不负责放行、合并、归档、清理。

