# 迭代测试计划：converge-session-lifecycle

- 分支：feature/converge-session-lifecycle
- 批次：2026.12.05

## 覆盖取舍

- 改动面（`git diff master...HEAD`）：六个 change 合计 50+ 文件；面分布以 `skills/`、`.dsh/skills/`、`norms/`（core 契约 + flow 标准）、`docs/reference/` 与 `openspec/` 为主。
- 程序面判定 `program`（`gate.paths` 含 `skills/` 与 `norms/`）；改动语义为契约 / 守卫 / 模板 / skill 义务为主，另含 2 个 pytest 文件与 2 个 PowerShell 测试文件（localenv 声明面）。
- 覆盖对应：R-1~R-3 → 契约行数断言 + `check_lifecycle_object_list` / `check_host_boundary_rows`；R-4 / R-6 / R-7 → `check_skill_contracts` / `check_norms` / 模板 schema 对拍 / `check_core_snapshot` / `check_skill_copy_sync`；R-5 → 两份 pytest；R-8~R-12（其余 5 个 change）→ 各 change 的契约 / 守卫断言 + 两份 PowerShell 测试（`config.test.ps1` 78/0、`docs-consistency` D5 组）。
- 分层取舍（**已确认：三层 needed**，人判 2026-12-06）：unit 是义务层（pytest + 7 个结构检查器，成本低、覆盖机械判据）；systest / e2e 从严保留（程序面 + 与先例 `norm-gate-hygiene` 同档；本仓零工作负载，证据经标准部署入口在目标测试环境取证，成本主要在环境就绪而非执行）。
- 未覆盖：子会话真实归档 / 删除行为（宿主通道 `N/A`；F-138 已裁「随父级联 / 父态投影」，真实通道行为仍不可测，不做假证据）；localenv `docs-consistency` 的 62 条既有漂移断言（非本轮引入，仅 D5 组纳入本轮判据，见实施发现）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "程序面判定 program（gate.paths 含 skills/ 与 norms/）；unit 为义务层——pytest（lifecycle 27 + boundary 3）与 7 个结构检查器按「0 新增红」口径可机械判定，成本低（人判，确认人=用户，2026-12-06）"
  - layer: systest
    stance: needed
    reason: "程序面从严、与先例 norm-gate-hygiene 同档；本仓零工作负载（deploy/ 空镜像清单），证据经标准部署入口在目标测试环境取证（人判，确认人=用户，2026-12-06）"
  - layer: e2e
    stance: needed
    reason: "与 systest 同源从严保留；整项目一份 e2e 义务，接受该层证据成本（人判，确认人=用户，2026-12-06）"
```

## 通过标准

- **unit**：`test --layer unit` 在目标测试环境执行；`python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py skills/_shared/tests/test_check_host_boundary_rows.py -q` 30 passed；7 个结构检查器按「0 新增红」口径判——`check_lifecycle_object_list` 仅存量 1 条（`recycle`）、`check_report_schema --type governance` 与改动前同值（8 条基线 F-177），其余 5 个（`check_host_boundary_rows` / `check_skill_contracts` / `check_skill_copy_sync` / `check_core_snapshot` / `check_norms`）rc=0；另 `config.test.ps1` 78/0。证据 `summary.json` 的 `code_fingerprint` 与本迭代代码树一致、`carrier` 与 `test_units` 声明一致。
- **systest**：`test --layer systest`；`test_units` 声明中负 systest 义务的单位（`aindops`）各一份 `summary.json`，`status=pass`、`code_fingerprint` 一致、无单位缺失（份数对账）。
- **e2e**：`test --layer e2e`；整项目一份 `summary.json`，`status=pass` 且指纹一致。
- **静态检查**：本轮未声明 `shell-syntax` 类检查、未改 shell 脚本，该面判 `not_applicable` 并记因；若准出时声明新增检查，则须 rc=0 且证据落 `test-reports/latest/checks/`。

**最后更新**：2026-12-06
**版本**：0.2
