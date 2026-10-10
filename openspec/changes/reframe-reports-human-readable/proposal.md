# Proposal

## Why

三件套与 `and-qualify` 产出的报告既是**人读产物**，又是 **skill 间交接接口**（`and-discard` 以治理报告为候选来源；`and-admit` 门禁以测试报告的 `失败：<数字>` 为输入）。当前模板面向"完整"而非"可扫读"：真实治理报告出现 **495 字符/行**的表格（10 个会话 id 挤在一格），主表行键是 change/分支、**会话被压成「活跃/闲置」一个 bit**，长绝对路径与不可读的 `ses_…` id 反复出现。结果是：人能复盘的对象只有分支，**找不到会话、定位不了对象**。

已在探索中确认方向：**窄总览 + 会话锚 + 短把手 + 结论先行**，同时**不解构**报告作为交接接口的能力。

## What Changes

- 三份报告模板重构为"**双面**"结构：
  - **人读层**（可自由重排）：要点（结论先行）→ 总览（**会话为锚**）→ 残区（无会话对象）→ 图例。
  - **契约层**（冻结/稳定）：机器字段与 skill 交接小节。
- 人读层具体：结论先行的「要点」节；总览行键改为**会话**（`ses_…` 与 title 成对）；worktree/路径改用**短把手**（如 `W1`）并在「图例」映射完整路径一次；长证据（会话 id 清单、完整路径）下沉明细，主表收窄。
- 契约层冻结：
  - `test-report` 的 `失败：<数字>` 与「未执行」标记**格式不变**（`worktree_merge_check.py` 解析）。
  - `governance-report` 的标题（`worktree 环境治理报告`）与「环境看管规范版本」行保留（`and-discard` 定位用）。
  - 把 `and-discard` 的候选来源从"读散文节名（保留/待合并/异常）"改为**读稳定小节 `## 候选对象（未合并）`**，使接口不再依赖展示。
- 同步三份 skill references 的结构指针；分发副本经 `and update` 刷新。
- **BREAKING**：治理/集成报告的**表结构与列名**变化——按旧列名人工阅读的习惯需更新；不涉及机器门禁字段。

## Capabilities

### New Capabilities

- （无）

### Modified Capabilities

- （无）

本次只改 skill 行为标准（`references/`）与共享报告模板；本项目 skill spec 为**指针式**，已在 spec 中声明「行为正文变更不同步 spec、不产生 spec delta」。故本 change 在 `.openspec.yaml` 置 `skip_specs: true`，不新建也不修改 spec。

## Impact

- **受影响产物**：
  - `skills/_shared/templates/governance-report.md`、`integration-report.md`、`test-report.md`（人读层重构 + 候选区稳定化）。
  - `skills/and-tidy/references/governance-standards.md` §八（报告要求）。
  - `skills/and-discard/references/discard-standards.md` §二/§三/§六（候选来源与报告体例）。
  - `skills/and-admit/references/integration-standards.md` §八（结构指针）。
  - 分发副本 `.opencode/skills/**`（经 `and update` 刷新）。
- **冻结（不得改动）**：`_shared/worktree_merge_check.py` 的 `失败：`/`未执行` 解析；`and-discard` 报告定位所依赖的标题/版本行。
- 无代码 / 接口 / 依赖变更；无部署 / 数据迁移。
