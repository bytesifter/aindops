# Proposal

## Why

治理 skill 对 master worktree 采取纯自保护（classify 第一优先级 keep，不看 dirty），导致 master 工作区存在未提交代码时治理完全无视。而本项目工作流以「直接在 master 上提交」为常态（master 主干大量直接 commit，非全走 feature 合并），未提交残留既无治理兜底也无业务锚点归属，容易在 master 会话被回收后丢失或长期积压。

## What Changes

- **新增** master worktree 提交逻辑：master 工作区脏 且 项目级无 in-progress change 时，治理执行提交链（先落盘治理报告 → `git add -A` → commit 到 master → push origin master）。
- **change 锚点门控**：master 提交必须基于已终结的 change（commit message 引用该 change 主题）；无关联 change 锚点时不提交（治理不臆断写主干）。
- **放宽边界**：「SHALL NOT 修改 master worktree 工作区」改为提交链为该规则的唯一例外（提交仅针对 master 分支工作区，master worktree 目录本身仍自保护、永不清理）。
- **治理报告进版本库**：治理报告先落盘于 `.and-governance/reports/`，随后随 master 提交一并入库，报告成为版本化证据。

## Capabilities

### New Capabilities

<!-- 无：不引入新 capability，全部落在既有 and-worktree-governance 行为契约内 -->

### Modified Capabilities

- `and-worktree-governance`:
  - ADDED「master 工作区提交」需求（触发条件 / change 锚点门控 / 提交链 / 报告时序）
  - MODIFIED「master worktree 执行入口」需求（放宽"不修改 master 工作区"为提交链唯一例外）

## Impact

- `openspec/specs/and-worktree-governance/spec.md`：新增/修改需求（行为契约）
- `norms/AGENTS-worktree-governance.md`：§三 固化标准扩展 master 分支提交
- `skills/and-worktree-governance/SKILL.md`：Step 5 固化链增加 master 提交（M1-M3），Step 7 报告时序调整
- `skills/_shared/worktree_classify.py`：is_master 分支加入 dirty + in-progress 门控 + change 锚点判定
- `skills/_shared/references/classify-contract.md`：同步判定规则
- `skills/and-worktree-governance/references/report-template.md`：报告模板增加 master 提交小节
- `norms/agents-defaults.yaml`：无默认值变更（可迭代默认值无新增）
