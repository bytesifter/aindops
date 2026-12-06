# 迭代测试计划：converge-session-lifecycle

- 分支：feature/converge-session-lifecycle
- 批次：2026.12.05

## 覆盖取舍

- 改动面（`git diff master...HEAD`）：28 文件 / +954 −90；面分布 = `skills/` 10、`.dsh/skills/` 10、`norms/` 4、`openspec/` 4。
- 程序面判定 `program`（`gate.paths` 含 `skills/` 与 `norms/`）；改动语义为契约 / 守卫 / 模板 / skill 义务，零运行时行为变更，但新增 2 个 pytest 文件（`test_check_lifecycle_object_list.py` 扩 4 例、`test_check_host_boundary_rows.py` 新 3 例）属程序面单测。
- 覆盖对应：R-1 / R-2 / R-3 → 契约行数断言 + `check_lifecycle_object_list`（结构面）；R-4 / R-6 → `check_skill_contracts` / `check_norms` / 模板 schema 对拍；R-5 → 两份 pytest + `check_host_boundary_rows`；R-7 → `check_core_snapshot` + `check_skill_copy_sync`。
- 分层取舍（建议，待人确认）：unit 是义务层（pytest + 7 个结构 checker，成本低、恰好覆盖本轮机械判据）；systest / e2e 建议从严保留（程序面 + 与先例 `norm-gate-hygiene` 同档；本仓零工作负载，证据经标准部署入口在目标测试环境取证，查阅成本主要在环境就绪而非执行）。
- 未覆盖：子会话真实归档 / 删除行为（宿主通道 `N/A`，补齐归 F-138）——本轮无该行为，不做假证据；其余 5 个 change 未 propose，其需求面待落地后追加。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: <待确认>
    reason: "<待确认；建议 needed：程序面义务层，本轮新增 4 + 3 例 pytest 与 7 个结构检查器均可机械判定，成本低>"
  - layer: systest
    stance: <待确认>
    reason: "<待确认；建议 needed：程序面从严、与 norm-gate-hygiene 同档；本仓零工作负载，证据经标准部署入口在目标测试环境取证>"
  - layer: e2e
    stance: <待确认>
    reason: "<待确认；建议 needed：与 systest 同源从严保留，整项目一份 e2e 义务；若人判仅 unit，需在理由里写明收窄依据>"
```

## 通过标准

- **unit**：`test --layer unit` 在目标测试环境执行；`python -m pytest skills/_shared/tests -q` 全通过（本轮基线 28 passed = lifecycle 25 + boundary 3）；7 个结构检查器按「0 新增红」口径判——`check_lifecycle_object_list` 仅存量 1 条（`recycle`）、`check_report_schema --type governance` 与改动前同值（8 条基线），其余 5 个 rc=0。证据 `summary.json` 的 `code_fingerprint` 与本迭代代码树一致、`carrier` 与 `test_units` 声明一致。
- **systest**：`test --layer systest`；`test_units` 声明中负 systest 义务的单位（`aindops`）各一份 `summary.json`，`status=pass`、`code_fingerprint` 一致、无单位缺失（份数对账）。
- **e2e**：`test --layer e2e`；整项目一份 `summary.json`，`status=pass` 且指纹一致。
- **静态检查**：本轮未声明 `shell-syntax` 类检查、未改 shell 脚本，该面判 `not_applicable` 并记因；若准出时声明新增检查，则须 rc=0 且证据落 `test-reports/latest/checks/`。

**最后更新**：2026-12-06
**版本**：0.1
