# Proposal

## Why

W7 `define-skill-classification` 已实现完成（25/25），但 `and-feature-qualify` 的迭代三件套门禁阻断：

- 缺 `dev-notes/feature/2026.11.14-define-skill-classification/`；
- `iteration_binding` 判 W7 为孤儿 change；
- `requirements` / `design` / `test-plan` 全 missing；
- 无测试计划表态、无分层证据、无 `checks/shell-syntax.json`。

本 change 只补**迭代三件套**，不执行 qualify、不跑测试、不合并 / 推送。补完后 W7 可重跑 qualify。

## What Changes

- 新建 `dev-notes/feature/2026.11.14-define-skill-classification/`：
  - `README.md`：批次、change 清单、内容面、分支兼容注记；
  - `requirements.md`：R-1..R-4；
  - `design.md`：D1..D7；
  - `test-plan.md`：`test-stances`（unit needed；systest / e2e not_needed）+ 通过标准。
- **不**改 `skills/` / `norms/` / `docs/` / `cli/` 源码；**不**跑 `and-feature-qualify`；**不**生成测试证据。
- `README` 的 `**change 清单**` 同时声明 `define-skill-classification` 与 `add-skill-classification-iteration`：本 change 与 W7 在同一 worktree 被携带，二者都 complete 后 W7 才可重跑 qualify。
- 内容面取 `norm`（本轮交付是规范 / 契约；docs 是投影，checker 是执行面）；测试计划取 `unit needed`，`systest` / `e2e` 显式 `not_needed`（无运行时行为 / 无入口路径变更）。

## Capabilities

### New Capabilities

不适用：本仓 `openspec/` 不设 specs，本 change `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

不适用（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 迭代目录 | `dev-notes/feature/2026.11.14-define-skill-classification/README.md` |
| 需求 | `.../requirements.md`（R-1..R-4） |
| 设计 | `.../design.md`（D1..D7） |
| 测试计划 | `.../test-plan.md`（`test-stances` + 通过标准） |
| 代码 / 规范 / docs | **不改** |
| 测试 / 部署 / 推送 | **不做**（刻意排除 qualify） |
| 跨 change | W7 与 meta change 同分支；`README` 清单声明两者，避免孤儿 / 未声明 |

**风险**：`unit needed` 意味着 W7 重跑 qualify 时仍需 target 101 的 unit 证据与 `checks/shell-syntax.json`；本 change 不提前制造证据。`norm` 内容面在 qualify 时会要求 `and-norm-audit`；若评审要求 `mixed`，改 README 一行即可，但本 change 不以 `mixed` 为默认。
