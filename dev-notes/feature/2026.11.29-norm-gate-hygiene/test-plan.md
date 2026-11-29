# 迭代测试计划：norm-gate-hygiene

- 分支：feature/norm-gate-hygiene
- 批次：2026.11.29

## 覆盖取舍

- 本轮改动面 = 仓库行尾策略声明（`.gitattributes`）、56 份 `SKILL.md` 版本锚与形态断言、引擎取根原语（`repo_root.py` + 两处调用方 + 分发面回归）、norms 迁移记录判据与清点改写；**零工作负载**（`openspec/config.yaml` context：deploy/ 空镜像清单、无应用入口）。
- R-1 / R-6 / R-7 由静态面覆盖（`git check-attr` / `git ls-files --eol` / 六检查器 / grep 计数）；R-2 / R-3 / R-4 / R-5 由 unit 层覆盖（契约套件 + `test_repo_root` + 分发面回归 + `_VERSION_RE` 五态用例）。
- 分层表态取**三层 needed**（人判，见下表）：与先例（`2026.11.23-session-lifecycle-boundary` 取 unit-only）口径不同，代价是准出需在目标测试环境产出 systest / e2e 证据；本仓无运行时对象，故该两层证据只能经标准部署入口在目标机上以「被测单位 = `andops` / `cli`」的口径取证。
- 覆盖对应：R-1 → 静态属性面；R-2 / R-3 → unit（断言与审计）；R-4 / R-5 → unit（`repo_root` 用例 + 两面 scheme 对拍）；R-6 / R-7 → 静态面（`check_norms` + 时点清零计数）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "test_units 声明 andops / cli 两单位，unit 为义务层；本轮改引擎取根与检查器断言，须过契约套件与单测（人判，确认人=用户，2026-11-29）"
  - layer: systest
    stance: needed
    reason: "人判（从严口径）：本批改动触及 skills/_shared 引擎（skills/_shared/repo_root.py 与两处调用方），按程序面从严保留该层义务；本项目零工作负载，该层证据须经标准部署入口在目标测试环境取证（确认人=用户，2026-11-29）"
  - layer: e2e
    stance: needed
    reason: "人判（从严口径）：与 systest 同源，按从严保留整项目一份 e2e 义务；本轮不改入口动词与部署链路，但接受该层证据义务（确认人=用户，2026-11-29）"
```

## 通过标准

- **unit**：`python -m pytest skills/_shared/tests/ -q` 全通过（含 `test_check_skill_contracts` / `test_repo_root` / `test_worktree_merge_check` / `test_declaration_root`），且六检查器（`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_docs` / `check_skill_contracts` / `check_skill_copy_sync`）均 rc=0；证据 `summary.json` 的 `code_fingerprint` 与本迭代代码树一致。
- **systest**：经标准部署入口在目标测试环境跑 systest 层，`andops` / `cli` 两单位各产出一份 `summary.json`，`status=pass`、`carrier` 与 `test_units` 声明一致、`code_fingerprint` 与本迭代代码树一致；无单位缺失（份数对账）。
- **e2e**：同入口跑 e2e 层，整项目一份 `summary.json`，`status=pass` 且指纹一致。

**最后更新**：2026-11-29
**版本**：0.1
