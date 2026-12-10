# Tasks

## 1. runs 留存口径（F-183）

- [x] 1.1 复测：`python skills/_shared/scripts/volume_report.py .` → runs 11,323,740 字节 / 1,648 件，预算 12,582,912，`over=false`（2026-12-10，git-head 基线）
- [x] 1.2 实现：`agents-defaults.yaml` `volume.runs_retention_days: 30`（可迭代默认值）
- [x] 1.3 实现：`raw-evidence-contract.md` §五 明确窗口 = 默认 30 天 + 每个 `(层 / 单位)` 至少最新 1 次；窗口外清理前 [必须] 复测预算并留台账

## 2. 快照与回归

- [x] 2.1 实现：核心快照再生（`raw-evidence-contract.md`）+ `.dsh` 镜像同步；快照 `--check` 0 不一致
- [x] 2.2 回归：`check_norms.py .` 0 error / 12 warning；`volume_report.py .` 再测 under budget
- [x] 2.3 文档影响分析：改动在 `norms/` 与 defaults；`docs/` 无对应文档；**本 change 未删除任何证据**
