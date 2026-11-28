# 迭代三件套起草报告（align-declaration-surface）

- 迭代：`dev-notes/feature/2026.11.27-align-declaration-surface/`（页脚 `**批次**` 2026.11.27 / `**change 清单**` 3 条）
- 落点：本报告按迭代隔离命名（`<YYYYMMDD>-iteration-draft-<feat_dir>`），依据 F-165 的修法；原固定路径 `20261127-iteration-draft/report.md` 归 `deploy-entry-family` 所有（master 已发布）

## 入口指纹

- branch：`feature/align-declaration-surface`；worktree：`D:\code\andops\.agents\worktrees\align-declaration-surface`
- host：DSH Web GUI；session：N/A（宿主不支持会话映射，判据 base-definition §七）

## 草案来源

- change 工件：`openspec/changes/align-docs-layout-declaration/`、`purge-legacy-iteration-identity/`、`normalize-utf8-bom-guard/` 的 proposal / design / tasks
- diff 范围：`master...HEAD`（本轮改动面：`norms/agents-defaults.yaml`、`norms/core/AGENTS-docs.md`、`norms/core/AGENTS-glossary.md`、`norms/flow/AGENTS-test-flow.md`、`openspec/config.yaml`、`skills/_shared/tests/`、`skills/and-feature-qualify/references/verify-standards.md`）
- 迭代页脚：`**批次**` 2026.11.27 / `**change 清单**` 三条 / `**内容面**` mixed

## 产出

| 文件 | 状态 | 说明 |
|------|------|------|
| `requirements.md` | 新出 | R-1..R-5 由三条 change 的需求与验收判据派生 |
| `design.md` | 新出 | D1..D7 取三条 change 的 design 决策 |
| `test-plan.md` | 新出 | 覆盖取舍已定；**分层表态三段待人确认**（未预填，判据 draft-standards §四） |

## 需要人确认的三行

1. `unit`：声明面 `test_units` 给 `andops` 与 `cli` 均声明 unit → 建议 `needed`
2. `systest`：声明面给 `andops` 声明 systest → 建议 `needed`
3. `e2e`：本轮零 `deploy/` 改动 → 建议 `not_needed`，理由需人判确认（是否接受「部署域动词面未变更」作为豁免依据）

## 未覆盖项

- 未生成证据（按边界不跑测试，证据由 `and-feature-qualify` 产出）
- 未写 `lifecycle.json`（qualify 阶段义务，非本 skill）

**最后更新**：2026-11-27
**版本**：0.1
