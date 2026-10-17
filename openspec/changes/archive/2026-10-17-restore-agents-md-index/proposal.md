# Proposal

## Why

根 `AGENTS.md` 在提交 `ca18e43`（提交信息 `temp`）被整体替换为**目标项目指针式**文档（6 行自指），丢失 §一 语言规则、§二 规范路由表、§三 项目根角色、§四 使用方式、§五 冲突处理、§六 体系元规则。

其中 §二 是「各规范文件归属层与加载条件的**唯一权威源**」。它一旦缺失，触发层规范（如 `norms/AGENTS-openspec.md`）不再进入加载清单——规范正文写了也读不到。后果已被机器判定：规范一致性检查器 `check_norms.py` 报 **28 errors**（§二 缺位 1 条 + 章节锚失联 26 条 + 元数据缺失 1 条）。又因该检查器以 pytest 薄封装接入收口套件（`test_check_norms.py`），**本仓当前过不了自己的单元闸门**（`1 failed, 46 passed`），其他 change 一并无法收口。

本 change 是该批规范体系改动的**解锁前置**。

## What Changes

- **恢复** `AGENTS.md` 至 `ca18e43^` 全文（§一~§六，含 §六 的检查器声明行），不做内容重写、不提炼精简。
- **核对** 恢复后 §二 声明的层成员与当前 `norms/` 实际文件集一致（12 个 `AGENTS-*.md`；`agents-defaults.yaml` 不入该表）。
- **核对** 文件末元数据（`最后更新` / `版本`）存在且格式合规。
- **实测验收**：`check_norms.py` errors 28 → **0**；`pytest skills/_shared/tests` 由红转绿；`openspec validate --all` 绿。
- **非目标**（各自另开 change，不在本 change 内处理）：`norms/AGENTS-openspec.md` §六 的手段枚举越界与收敛；`openspec/config.yaml` `context` 的失效指针（`AGENTS-worktree-governance.md` 已删除）；`norms/AGENTS-glossary.md` 第 32 行的语义错锚；`norms/AGENTS-openspec.md` §一 引用的未定义「修宪程序」。

## Capabilities

### New Capabilities

_无。_

### Modified Capabilities

_无。_ 本变更为**规范内容变更**（根 `AGENTS.md` 恢复），按 `AGENTS.md` §六.9 走 `skip_specs`（`.openspec.yaml` 已声明 `skip_specs: true`），不建行为 spec，也不修改既有 skill 行为契约。受影响文件仅为根 `AGENTS.md`。

## Impact

- **文件**：仅根 `AGENTS.md`。无代码、无脚本、无 skill 行为、无 `deploy/`、无项目配置变更。
- **风险与对策**：恢复的是 `ca18e43^` 的全文（末次更新 2026-10-08），而 `norms/` 在此之后仍有改动，理论上存在"恢复后反而引入新的锚失联"。已在临时树（`git archive ca18e43^ AGENTS.md norms skills docs`）复跑检查器验证：**errors=0**，故该风险已排除。
- **依赖**：无前置。反向依赖：本 change 合并前，其他 change 的收口单元层为红。
