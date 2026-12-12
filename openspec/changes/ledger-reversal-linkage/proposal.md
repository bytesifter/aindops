# Proposal

## Why

台账决策反转记录在关闭压缩时丢失（台账 F-206）：D-20 登记行曾明记「D-06 已拒绝，2026-11-18 成本侧裁决，本轮改判」，关闭压缩依据列时删除了该引用；现状 `dev-notes/backlog.md:29`（D-06 已拒绝，理由句「3.x 以 mode 级声明 + checker 消解命令面问题」已被交付事实证伪仍留行内）与 `dev-notes/backlog.md:33`（D-20 已交付，skill 一 mode 一 skill 拆包落地）零关联互相矛盾，只读台账者无法裁定「单 mode 化」决策现状。审计 C2（`norms/core/AGENTS-audit.md:104`，已验证 issues F-206）与 C9（`norms/core/AGENTS-audit.md:107`，blocked_by=F-206）两格被本条解锁。

## What Changes

- 契约：`norms/core/ledger-contract.md` 增「决策反转可追溯」条款——已拒绝行被后续交付改判时，双方依据列双向注记（拒绝行注记「改判：<编号> + <change>」、交付行注记「改判来源：<编号>」）；close / update 压缩与投影重建 [必须] 保全该注记。
- 引擎（`skills/_shared/scripts/ledger/ledger.py`，三处，不扩 EVENT_TYPES）：
  - `validate_event`：close / reject payload 依据键为空报 finding（append 时校验，存量事件流不受影响）；
  - `replay_ledger` 的 close / reject 分支加读侧保全：从 pop 出的开放行「证据（短指针）/去向」列抽台账编号 token（形如 `D-06` / `F-xx`）并入索引行依据列；
  - 终态注记通道：update 事件允许作用于已关闭行，payload 变更键限「依据（change / 理由）」/「关闭依据（change / commit）」。
- 测试：`skills/_shared/tests/test_workitem_ledger.py` 跟随现有形态为引擎三处各补用例。
- 存量修复（随本 change 收口，master 侧单写者）：以 `ledger.py append` update 事件为 D-06 / D-20 索引行补双向改判注记，不作为 feature 分支直改。
- checker：两本台账 checker（`check_issue_ledger.py` / `check_demand_backlog.py`）内嵌投影对拍自动跟随；「索引行依据含反转引用」硬断言经 design 裁量本期不加（记因见 design.md）。

## Capabilities

### New Capabilities

（无——本仓不设 specs（AGENTS.md §六.9），`.openspec.yaml` 已声明 `skip_specs: true`；本 change 为机制修复，无 spec 级行为面新增。）

### Modified Capabilities

（无。）

## Impact

- 规范：`norms/core/ledger-contract.md`（§三 生命周期增条款 + 元数据 bump）；状态闭集（:13）与唯一写入口（:24）均不动。
- 引擎：`skills/_shared/scripts/ledger/ledger.py`（`validate_event` :1563、`replay_ledger` close/reject 分支 :1989-1996、`append_event` 校验位）；EVENT_TYPES 闭集（:1454）不动。
- 测试：`skills/_shared/tests/test_workitem_ledger.py` 增补三组用例。
- 台账投影：`dev-notes/backlog.md` D-06 / D-20 索引行经 master 侧事件流注记后重渲染更新（[禁止] 直改投影，契约 :23-:24）。
- checker：两本台账 checker 内嵌投影对拍自动跟随，无代码改动。
- 审计面：C9 blocked_by=F-206 解锁路径打通（格状态复核归下轮 `aind-project-audit`，本 change 不直改 `AGENTS-audit.md`）。
