# Proposal：指纹排除面收敛（活跃 change 工件与迭代 C 表）

## Why

代码指纹是「证据是否对应当前被测代码」的唯一判据，其排除面当前为 5 段（`skills/_shared/worktree_merge_check.py:312`）：

```python
FINGERPRINT_EXCLUDES = ("test-reports", "governance", "archive", "docs", "articles")
```

三项实证说明排除面不足、且规范与实现已经分叉：

- **活跃 change 工件仍在指纹树内**：`openspec/changes/<活跃>/tasks.md` 每勾一项即改指纹。myagent 2026-11-18 实测（`conform-test-entry-contract`）：20:59 取证 `fda9c70` → 勾任务与写报告 → `0e63375` → 21:48 才重取完成，代码零变更纯重验约 49 分钟（用户转述，机制已核）。本仓同型代价见 F-93 探明：每轮准出多一轮全量重取证。
- **迭代 C 表仍在指纹树内**：`dev-notes/feature/<迭代>/lifecycle.json` 是生命周期 C 清单，随迭代目录入库（durable，`skills/_shared/references/lifecycle-object-contract.md:123`），每次 C 表对齐都会改指纹。2026.11.16-governance-trust 实测两次漂移（`8c05c320` → `9b79500d` → `037d5b02`）与两轮重取证（`dev-notes/feature/2026.11.16-governance-trust/test-reports/qualify-report.md:56`、`:86`）。
- **规范-实现分叉**：`norms/AGENTS-test.md:139` 明文「被测与一致性对象如 `skills/` / `docs/` / `norms/` 保持计入」，而实现自 F-27 起排除 `docs` / `articles`（`skills/_shared/worktree_merge_check.py:312`），并被 `skills/_shared/tests/test_worktree_merge_check.py:639` 冻结成断言。同一排除面两权威各说各话，下游对拍会出现二次漂移。

## What Changes

- **排除面增两段**：`changes`（`openspec/changes/<活跃>/` 全部工件整体退出指纹树）与 `lifecycle.json`（迭代 C 表）。路径段匹配语义保持不变（`skills/_shared/worktree_merge_check.py:342`）。
- **规范向实现对齐**：`norms/AGENTS-test.md` §3.2 的代码指纹段改口径——被测与一致性对象收敛为产品本体（`skills/` / `norms/` / `cli/` / `deploy/`），`docs/` / `articles/` 是交付内容、不计入。
- **三件套不回退**：`requirements.md` / `design.md` / `test-plan.md` 继续计入（`faf43de` 裁决）。因此排除面**不按文件名**排 `proposal.md` / `design.md` / `tasks.md`，只按 `changes` 段排整个 change 目录——按文件名排会误伤迭代三件套的 `design.md`。
- 引擎注释块同步改写（四类语义：证据目录 / 治理报告 / 归档与活跃 change / 交付文档与 C 表），单测断言与新增用例同轮落地。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9）。

### Modified Capabilities

- 无（改判据与实现，不新增持久能力条目）。

## Impact

| 面 | 落点 |
|---|---|
| 共享引擎 | `skills/_shared/worktree_merge_check.py`（`FINGERPRINT_EXCLUDES` 与上方注释块） |
| 守卫测试 | `skills/_shared/tests/test_worktree_merge_check.py`（`:639` 断言 + 新增四态用例） |
| 判据正文 | `norms/AGENTS-test.md` §3.2 代码指纹段（`:139`） |
| 准出标准 | `skills/and-feature-qualify/references/verify-standards.md`（排除面口径引用处改指针） |
| 下游 | 经 `and update` 继承 `skills/_shared` 的项目：既有证据按新算法判 `stale`，下一轮准出重取（无契约破坏） |
