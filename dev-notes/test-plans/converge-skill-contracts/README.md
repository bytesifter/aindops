# 测试计划 —— converge-skill-contracts

> 对象：`norms/retired-names.yaml`、`skills/_shared/tests/check_skill_contracts.py`、6 份 skill spec、根 `AGENTS.md` / `norms/` / `docs/` 旧名。
> 分支/入口：`feature/converge-skill-contracts`（本 worktree）；`.opencode/` 副本由 `and update` 同步。
> 环境：本仓（`env: skip`，无部署域、无目标机）。

## 一、范围与分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| **单元层** | guard 五面 / 旧名 / allow / 指针式 / 占位跳过；article-validate 既有用例；规范一致性 | `pytest skills/_shared/tests`、`pytest skills/and-article-validate/tests`、`check_norms.py .` |
| **系统内层（integration）** | change 校验、活面旧名扫描、副本同步、manifest faces | `openspec validate --strict`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`and update` |
| **端到端（e2e）** | 不适用（`env: skip`，无运行时 / 目标机） | — |

## 二、用例（对应 tasks）

- 单元：`test_check_skill_contracts.py` 六类 fixture（clean / 旧名命中 / allow 豁免 / 非指针 spec / 五面不一致 / 占位跳过）；`and-article-validate/tests` 26 例；`_shared/tests` 既有用例。
- 系统内：`openspec validate converge-skill-contracts --strict`；guard 五面 / 旧名 / 指针式；`check_skill_copy_sync.py`；`and update --no-register`。
- 端到端：不适用。

## 三、判定与证据落点

- 证据落点：`dev-notes/test-reports/converge-skill-contracts/`。
- 通过标准：单元 / 系统内 0 失败；guard 五面 0、指针式 0、旧名 4（3 份待归档 spec，归档后归零）；副本同步 0；`openspec validate --strict` 通过。
- 端到端：`not_executed`（`env: skip`）。

## 四、说明

- `and update` 在源仓库跳过 `AGENTS.md`，`agentsMdSha256` 按设计保持 `null`；副本一致性以 `check_skill_copy_sync.py` 为准。
- 归档后 [必须] 复跑 `check_skill_contracts.py`，确认 4 行旧名随 delta 消失、指针式检查全绿。

**最后更新**：2026-10-20 ｜ **版本**：1.0
