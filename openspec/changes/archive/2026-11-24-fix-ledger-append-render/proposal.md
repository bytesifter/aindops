# Proposal

## Why

F-140 登记的「append 不渲染投影」主体缺陷已被 change `ledger-write-chain` 抢先修复（`commit_event`，`ledger.py:714`：先 `render_to_files` 再事件 + 两投影一次 add + commit）；本迭代派发 6 条 append 后 `precommit` 全绿为修复生效实证，原行号证据（`cmd_append` :1263-1281）已随重构消失。但验证过程中**新踩到一个规范-实现漂移**：`validate_event`（`ledger.py:634`）强制 dispatch 事件 payload 必含「编号」键，而 `ledger-standards.md` §十 payload 要点只列 `状态 / 去向 / change`——按标准构造的事件会被引擎拒绝（本轮首次 append 即被拒）。本 change 重定为：补齐 §十 口径 + 验证 ledger-write-chain 覆盖面后关闭 F-140。

## What Changes

- `ledger-standards.md` §十 事件映射表 payload 要点补「编号」键（与 `validate_event` 必填校验一致）；同表补一行「payload 必含编号键（引擎校验）」注记。
- F-140 台账行验证性关闭：以「ledger-write-chain 已覆盖原缺陷 + 本 change 补 §十 漂移」为关闭依据。
- 不改 `ledger.py` 实现（写链与 schema 校验均已在位且实测通过）。

## Capabilities

### New Capabilities

（无——标准文档口径对齐 + 台账关闭，`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9）

## Impact

- `skills/and-workitem-register/references/ledger-standards.md` §十（payload 要点表）
- 台账承接：F-140（验证性关闭）
- 验证面：`ledger.py append` 幂等重放 / `precommit` 复跑

## change 清单（本批迭代 2026.11.23-ledger-reliability-norm-surface）

- `align-norm-surface-with-ledger-projection`（承接 F-134 / F-135 / F-136）
- `converge-ledger-close-owner-wording`（承接 F-114）
- `dedupe-ledger-participation-restatement`（承接 F-116）
- `fix-ledger-append-render`（本 change，承接 F-140，scope 重定见 Why）
- 承接三段：`2026.11.23-ledger-reliability-norm-surface/ledger-reliability-norm-surface/feature/ledger-reliability-norm-surface`
