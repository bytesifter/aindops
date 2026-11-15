# Proposal

## Why

W6 `add-requirement-harvest` 已从 `feature/closeout-refactor` 移到独立 worktree / 分支 `feature/add-requirement-harvest`。但独立后：

- 新 worktree 的 `dev-notes/feature/` 只有 W7 的 `2026.11.14-define-skill-classification/`，没有 W6 的迭代目录；
- W6 `tasks.md` 仍写「与 W1-W5 同迭代 `2026.11.14-closeout-refactor/`」，该迭代在旧 worktree，不在 W6 分支；
- 因此 W6 走到 `and-feature-qualify` 会判「无迭代 / 孤儿 change」。

本 change 是**迭代脚手架**：只创建 W6 的迭代四件套（README + requirements + design + test-plan），并把 W6 的迭代引用改到自己的迭代。它不实现 W6 skill，不改 `and-requirement-harvest` 的 proposal / design / tasks 其余内容。

## What Changes

- 新增 `dev-notes/feature/2026.11.15-add-requirement-harvest/`：
  - `README.md`：批次 / 分支 / change 清单 / 内容面；
  - `requirements.md`：W6 的需求 R-1..R-5；
  - `design.md`：capability、五轮方法、报告落点、只读、W7 对齐、D-06 边界；
  - `test-plan.md`：`test-stances`；unit / systest / e2e 表态与静态通过标准。
- 改 W6 `tasks.md` 第 44 行：旧 `2026.11.14-closeout-refactor` → `2026.11.15-add-requirement-harvest`。
- 迭代 `change 清单` 同时列 `add-requirement-harvest` 与 `add-requirement-harvest-iteration`（本脚手架 change 自身也列入，避免孤儿 / 未声明）。
- 无代码、无 skill 实现、无 docs 正文改动。

## Capabilities

### New Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

不适用（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 迭代 | `dev-notes/feature/2026.11.15-add-requirement-harvest/` 四件套 |
| W6 | `openspec/changes/add-requirement-harvest/tasks.md` 的迭代引用（只改第 44 行） |
| 代码 | 无 |
| skill | 无；`and-requirement-harvest` 的实现归 W6 |
| 台账 | 无；D-06 仍归 W6 / master 侧 |

**依赖**：W6 已在新 worktree、基于 master（含 W7）；本 change 只补迭代文档，不阻塞 W6 的 A+B+C+D 内容调整。**风险**：迭代 `change 清单` 少列本脚手架 change 会再次成为孤儿；README 必须同时列两个 change。
