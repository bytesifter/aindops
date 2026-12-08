# 迭代测试计划：2026.12.05-converge-inventory-engine

- 分支：feature/converge-inventory-engine
- 批次：2026.12.05

## 覆盖取舍

本轮规划面 = 10 个 change，覆盖 6 个共享引擎脚本（`worktree_inventory.py`、`dsh_sessions.py`、`ledger.py`、`volume_report.py`、`runs_evidence.py`、`dsh_session_log.py` / `context_cost_ledger.py` / `loop_ops_metrics.py`）、4 组 skill 文本与模板（audit / machine-provision / 共享模板）、2 处规范正文（`AGENTS-deploy.md`、`raw-evidence-contract.md`）与 1 处取值面（`agents-defaults.yaml`）；实施后才产生代码 diff，规划期 `git diff master...HEAD` 仅含 openspec 与 dev-notes 工件。

- **单元层（建议覆盖 R-2 / R-3 / R-5 / R-6 / R-8 / R-9 / R-11 / R-12）**：引擎改动是纯函数 / 事件流重放 / 脚本分派，可用 `tmp_path`、假 ssh、假 kubectl 与合成会话日志在 pytest 内机械断言；分层取舍按「验证成本 × 风险」——判定逻辑与降级路径成本低、误判风险高，优先入单元层。
- **系统内层（建议覆盖 R-1 / R-2 / R-3 / R-4 / R-7 / R-10 / R-11 / R-12）**：跨文件一致性（契约 / 快照镜像 / 报告模板 / skill 契约 / 入口脚本）需要命令级 rc 与 grep 断言；本仓 `deploy/project.yaml` 的 `aindops` 单位声明 unit + systest，`cli` 单位声明 unit。
- **端到端层（建议覆盖 R-1 / R-2 / R-11）**：目标机根迁移、目标机三面重测、真机 stale 样本窗口只能在部署链上验；项目义务恒含 1 份 e2e，`summary.json` 由 `aind-feature-qualify` 收集，本 skill 不代取证据。
- **F-142 已同批立项并纳入验证面**：外置通道（`runs_evidence.py externalize` / `verify`）与 manifest 在单元层（`test_runs_evidence.py`）覆盖，并在本轮门 11 后、证据提交前完成首次实仓接入（`relocate-runs-volume` 3.3）；`docs/` 文档面不改（D-10 的失效指针只作记录）；历史证据不追溯重取。

## 分层表态

> 已确认（2026-12-06，用户裁决）：三层均 `needed`；理由见下。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎与脚本改动可在 pytest / 假 ssh / 假 kubectl 内机械断言；本轮新增引擎、读取器与降级用例"
  - layer: systest
    stance: needed
    reason: "契约 / 快照镜像 / 报告模板 / 入口脚本是跨文件一致性面，需命令级 rc 与 grep 判定；项目义务含 1 份 systest"
  - layer: e2e
    stance: needed
    reason: "项目义务恒含 1 份 e2e；D-47 根迁移、F-187 三面重测、F-180 真机样本窗口只能经部署链验证；无样本机时按实际记 not_executed"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿；本轮新增 / 修改的目标用例至少覆盖 `test_worktree_inventory.py`（点位三态、归属四值、幽灵面）、`test_dsh_sessions.py`（双 schema 投影）、`test_workitem_ledger.py`（query 摘要与 `--full`）、`test_volume_report.py`（预算 / 跟踪面 / 净增）、`test_runs_evidence.py`（外置 / verify / 幂等 / 失败停）、`test_ledger_timeseries.py`、`test_loop_ops_metrics.py`、`test_context_cost_ledger.py`、`test_dsh_session_log.py`；`bash skills/aind-machine-provision/tests/sample-window.test.sh` 全绿。
- systest：`python skills/_shared/tests/check_norms.py .`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`check_core_snapshot.py`、`check_skill_self_ref.py`、`check_stray_files.py .` 全部 rc=0；`python skills/_shared/scripts/ledger/ledger.py precommit --root .` rc=0；`bash deploy/tests/entry-contract.test.sh` 与 `bash -n deploy/deploy.sh` 通过；`python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3 --dry-run` 输出 `to_externalize=0` 且 `archive.zip` 不在清单；`openspec validate` 10 个 change 全部 valid。
- e2e：`bash deploy/deploy.sh test --env test --branch <分支> --layer e2e` 通过并产出 1 份 `summary.json`（status=pass）；R-1 迁移验收 `deploy.sh check --json` 输出 `{"overall":"pass"}` 且旧根为 symlink；R-2 合并后 `aind-env-tidy` 目标机三面 `source=observed` 并对照 2026-11-28 的 100 条基线；R-11 在专用样本机完成窗口两轮（无样本机时按实际记 `not_executed`，不以离线证据替代）。
