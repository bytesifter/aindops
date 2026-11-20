# 迭代：batch-dispatch-and-ledger-close（台账批次派发与关闭归口）

## 范围

- 单个 change `batch-dispatch-and-ledger-close`，覆盖台账派发批次化、在途从承接派生、承接三段严格化、台账参与降为准出 / 准入的非必选项、关闭归口到 admit。
- 改动面：共享引擎（`skills/_shared/scripts/ledger/ledger.py`）、两本台账 checker、派发 / 关闭 / 准入 / 准出四个 skill 的标准面、判据正文（`norms/AGENTS-priority.md`、`norms/agents-defaults.yaml`、`norms/AGENTS-docs.md`）。

## 说明

- 本迭代工作树由 `git worktree add` 直接建立，未经 `and-workitem-dispatch`（dispatch 非强制通道）——这本身是本 change 要修订的行为之一（台账参与不是门禁必选项）。
- 台账侧唯一的本次相关写入在 master 完成：F-96 承接三段回填（`786d0290`）。
- 证据寻址默认落本目录 `test-reports/`。

**批次**：2026.11.20
**change 清单**：batch-dispatch-and-ledger-close
**内容面**：mixed
**分支**：feature/batch-dispatch-and-ledger-close

**最后更新**：2026-11-20
**版本**：0.1
