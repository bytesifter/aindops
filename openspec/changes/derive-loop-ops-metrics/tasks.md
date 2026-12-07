# Tasks

## 1. 台账时间序列读面

- [x] 1.1 在 `skills/_shared/scripts/ledger/ledger.py` 新增只读 `ledger_timeseries(root, since, until)`：活动日按 `ts`、`close` 关闭日取 payload `关闭日`/`日期`、`ledger-migrate` 批次单列、按日净变反推开放存量、lead time 可用配对与覆盖率；补 `skills/_shared/tests/test_ledger_timeseries.py`（覆盖迁移批次、关闭日回退、retype 同日一减一加、负存量防护）。验证：`python -m pytest skills/_shared/tests/test_ledger_timeseries.py -q` 通过。
- [x] 1.2 给 `stats` 加 `--daily --since --until` 参数并保持默认输出键不变；`--daily` 时追加 `timeseries`（register / grade / dispatch / close 日计数、积压净增、lead time、coverage / reasons）。验证：`python skills/_shared/scripts/ledger/ledger.py stats --root .` 与改动前输出键集合一致；追加 `--daily` 后输出含 `timeseries` 且 JSON 可解析。
- [x] 1.3 锁定 `grade` 与迁移口径：`grade_events` 与 `register_with_score` 并列输出，`migration_batch` 不进入日序列；补断言到 `test_ledger_timeseries.py`。验证：`python -m pytest skills/_shared/tests/test_ledger_timeseries.py -q` 通过，且 `--daily` 输出含 `migration_batch` 与 `grade` 两键。

## 2. 循环运营派生脚本

前置：`skills/_shared/dsh_session_log.py` 由 D-44 先行交付；本组只消费其读取面（[禁止] 在本脚本内 `import zstandard` 或实现第二套解码）。

- [x] 2.1 新增 `skills/_shared/loop_ops_metrics.py` 骨架：`--repo --home --since --until --json`、`meta`（窗口 / as_of / 来源 / 原因）、四段固定键、只读约束（不写仓库、不调宿主 CLI）。验证：`python skills/_shared/loop_ops_metrics.py --help` 列出五个参数；在临时仓库（有 `openspec/changes`、无台账事件流 / 无会话根）运行 `--json` 返回 exit 0 + `meta.reasons` 非空、四段键存在。
- [x] 2.2 接入 change 面：从活动与归档 `.openspec.yaml` 读 `created`、从归档目录名读归档日、计算 `created→archived` 周期；同时把 `iteration_metrics.py` 的归档日期解析抽为可复用 `archive_entries(repo)`（行为等价，默认 CLI 不变）；补 `test_loop_ops_metrics.py` 的 change 用例。验证：`python -m pytest skills/_shared/tests/test_loop_ops_metrics.py -q` 通过；`python skills/_shared/iteration_metrics.py --repo . --json` 输出与抽取前快照 diff 为空。
- [x] 2.3 接入台账面：经 `ledger_timeseries` 复用日序列与 lead time，不复制 JSONL 解析；输出与 `ledger.py stats --daily` 对齐。验证：`python skills/_shared/loop_ops_metrics.py --repo . --json` 的 `ledger.daily` 与 `python skills/_shared/scripts/ledger/ledger.py stats --root . --daily --since 2026-11-21 --until 2026-12-05` 的 `timeseries` 数值一致。
- [x] 2.4 接入载体面：复用 `worktree_inventory.py --json` 全量盘点（不消费摘要层），输出每日新开（dispatch 最早时点 / `created` 回退 / `unobserved`）、当前在途存量与时长（`snapshot_only: true`、`anchored` / `unanchored`）；补 `test_loop_ops_metrics.py` 的载体用例（含无 inventory 降级）。验证：`python -m pytest skills/_shared/tests/test_loop_ops_metrics.py -q` 通过；实跑输出 `carriers.snapshot_only=true` 且 `in_flight` 与 `anchor` 计数自洽。
- [x] 2.5 接入 skill 命中面：经 `dsh_session_log` 全帧流式读取与 `row_identity`，只计顶层会话、按最后一条 `session/end-seed` 去重，输出 `raw` / `counted` / `by_skill` / `session_coverage` / `zero_hit` / `legacy_names` / `forms` / `excluded`；补 `test_loop_ops_metrics.py` 的合成日志用例（有边界 / 无边界 / 空会话 / 子代理种子）。验证：`python -m pytest skills/_shared/tests/test_loop_ops_metrics.py -q` 通过；实跑输出原始 79 与去重 6 同量级（以当日日志为准，README 记快照）；`grep -n "import zstandard" skills/_shared/loop_ops_metrics.py` 无命中。
- [x] 2.6 聚合与降级：四段合并为稳定排序 JSON；缺 `zstandard` 或会话根时记 `zstd-unavailable` / `no-session-root` 并跳过 skill 段，change / 台账 / 载体继续；退出码 0（部分降级）/ 2（致命仓库错误）。验证：同一命令连跑两次 `--json` 输出逐字节一致；用临时空 `--home` 运行返回 0 且 `meta.reasons` 含会话根原因。

## 3. 降级与只读守卫

- [x] 3.1 补四类降级路径测试：无 zstd、无会话根、无 inventory、坏事件行；断言均记因且不吞成 0。验证：`python -m pytest skills/_shared/tests/test_loop_ops_metrics.py skills/_shared/tests/test_ledger_timeseries.py -q` 通过。
- [x] 3.2 只读守卫：运行前后 `git status --porcelain` 不变；输出只进临时文件或基线目录。验证：运行 `python skills/_shared/loop_ops_metrics.py --repo . --json > $env:TEMP\loop-ops.json` 前后 `git status --porcelain` 一致，且临时输出不入库。

## 4. V0 基线

- [x] 4.1 用固定窗口 `python skills/_shared/loop_ops_metrics.py --repo . --since 2026-08-01 --until 2026-12-05 --json` 生成 `dev-notes/analysis/20261205-loop-ops-metrics-v0/baseline-20261205.json`，并写 `README.md`：口径、四类数字、来源、排除原因、复算命令、`caliber_version`。验证：JSON 可解析且含 `meta` + 四段；README 含完整命令与四类数字；无 token 字段、无会话正文。
- [x] 4.2 复核稳定键：同命令重跑输出到临时文件，对 `skill_hits` / `changes` / `ledger.daily` / `ledger.lead_time` 做 JSON 等值断言；`carriers.in_flight` 差异写 README「快照漂移」不改基线。验证：`python -c` 断言稳定键 0 差异；README 有快照漂移小节。
- [x] 4.3 基线数字自洽核对：README 的 register / close / dispatch 日计数与 JSON 对齐，lead time 覆盖与 `closes_total` 对齐，已归档 / 活动 change 数与目录实点一致。验证：`python -c` 逐项比对 JSON 与 README 数字，全部相等。

## 5. 镜像与验证

- [ ] 5.1 同步 `.dsh` 装配面：`python skills/_shared/local_copy_sync.py`，确认新增 / 修改文件已镜像。验证：`python skills/_shared/tests/check_skill_copy_sync.py` exit 0。
- [x] 5.2 跑目标测试与 openspec 校验：`python -m pytest skills/_shared/tests/test_loop_ops_metrics.py skills/_shared/tests/test_ledger_timeseries.py -q`；`openspec validate derive-loop-ops-metrics`。验证：两项均返回 0 / valid，无未跟踪的临时文件。

## 6. 集成检查

- [x] 6.1 全链实跑：`python skills/_shared/loop_ops_metrics.py --repo . --json`、`python skills/_shared/scripts/ledger/ledger.py stats --root . --daily`、`python skills/_shared/iteration_metrics.py --repo . --json` 三条命令均成功；`git status --porcelain` 只含预期文件（脚本、测试、README、JSON、镜像）。验证：三条命令 exit 0；`openspec status --change derive-loop-ops-metrics --json` 显示 proposal / design / tasks 齐备；`openspec validate derive-loop-ops-metrics` 返回 valid。

## Workflow follow-up

- 评审通过后归档 `derive-loop-ops-metrics`，确认 `openspec list` 不再列出。
- 实施顺序：本 change 在 D-44 之后（迭代 README）；合并前用 D-44 `design.md` D6 的守卫命令复核 `skills/_shared` 内 `import zstandard` 仅命中 `dsh_source.py` / `dsh_session_log.py`。
