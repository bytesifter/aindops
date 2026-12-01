# 迭代测试计划：relocate-workbench-norm

- 分支：feature/relocate-workbench-norm
- 批次：2026.12.01

## 覆盖取舍

- 改动面（`git diff master...HEAD`）：48 文件 / +404 −178；面分布 = `skills/` 12、`.dsh/skills` 12、`norms/` 10、`openspec/` 8、`cli/` 2、`docs/` 2、`AGENTS.md` 1、`articles/` 1。
- 程序面判定 `program`（`gate.paths` 含 `skills/` `norms/` `cli/` `AGENTS.md`）；改动语义为文案、注释与指针字符串，零行为变更。
- 分层义务按用户 2026-12-01 表态取三层 `needed`；与先例 `norm-gate-hygiene` 同档（程序面从严）。
- 覆盖对应：R-1 / R-2 / R-3 → 静态面（grep + 三个结构检查器）；R-4 → 六检查器 + 静态检查；R-5 / R-6 → 文章机械规则 + 人工语义复核。
- 本仓零工作负载（`deploy/` 空镜像清单）：systest / e2e 的被测单位与整项目证据经标准部署入口在目标测试环境取证。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "程序面判定 program（gate.paths 含 skills/ / norms/ / cli/ / AGENTS.md）；unit 为义务层，跑 test --layer unit 并过 skills/_shared/tests 与六检查器（人判，确认人=用户，2026-12-01）"
  - layer: systest
    stance: needed
    reason: "从严口径：本轮触及 skills/_shared 引擎与 cli 源的指针字符串，与 norm-gate-hygiene 先例同档；本仓零工作负载，证据经标准部署入口在目标测试环境取证（人判，确认人=用户，2026-12-01）"
  - layer: e2e
    stance: needed
    reason: "与 systest 同源从严保留；整项目一份 e2e 义务，接受该层证据成本（人判，确认人=用户，2026-12-01）"
```

## 通过标准

- **unit**：`test --layer unit` 在目标测试环境执行；`python -m pytest skills/_shared/tests -q` 全通过，六检查器（`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_skill_copy_sync` / `check_skill_contracts` / `check_docs`）rc=0；证据 `summary.json` 的 `code_fingerprint` 与本迭代代码树一致、`carrier` 与 `test_units` 声明一致。
- **systest**：`test --layer systest`；`andops` / `cli` 两单位各一份 `summary.json`，`status=pass`、`code_fingerprint` 一致、无单位缺失（份数对账）。
- **e2e**：`test --layer e2e`；整项目一份 `summary.json`，`status=pass` 且指纹一致。
- **静态检查**：声明的 `shell-syntax` 检查 rc=0，证据落 `test-reports/latest/checks/shell-syntax.json` 并与当前树指纹同口径。

**最后更新**：2026-12-01
**版本**：0.1
