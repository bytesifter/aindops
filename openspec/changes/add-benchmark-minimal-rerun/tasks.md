# Tasks

## 1. 收尾 v2 6 次复跑

- [x] 1.1 停止 6 次 v2 后台矩阵，确认无残留 headless 进程，把 `D:\code\andops-bench\rerun-20261202\runs\A-01b` 移入 `D:\code\andops-bench\superseded-20261202b\`；验证：6-run 进程不存在、`A-01b` 在 superseded 下、`rerun-20261202\runs` 无 `A-01b`。
- [x] 1.2 写 `spotcheck-protocol.md`：n=1/臂、run id `A-01m`/`B-01m`、BENCH_ROOT、四项对照判据（ΔW/ΔR/H1b/H2）、数据落点、不做均值/盲评；验证：文件存在且四项判据与冲突处理齐备。

## 2. 运行器与预检

- [x] 2.1 给 `run_matrix.py` 加 `--include`（按 base run id 过滤，保持 keep-awake、dry-run、已存在跳过）；验证：`--dry-run --include A-01,B-01 --run-id-suffix m` 只列 `A-01m`、`B-01m`。
- [x] 2.2 环境冒烟：`self_test.py` + 一次最小 headless 调用；验证：self-test PASS、最小调用返回非空。

## 3. 最小复跑执行

- [x] 3.1 按顺序跑 `A-01m`、`B-01m`（`BENCH_ROOT=D:\code\andops-bench\rerun-min-20261202`，`--data-dir` 隔离）；验证：2 个 run 目录、2 个 session、每 run 15 轮、无 abort。
- [x] 3.2 冻结证据：复制 session、计算 sha256、写 `BENCH_ROOT/data/manifest.jsonl`，把 v2-min 的 CSV/manifest 复制到 `data/v2-min/`；验证：sha 与源一致、仓内 `git status` 无 raw 日志。

## 4. 分析与对照

- [x] 4.1 用 analyze/behavior 解析 v2-min（v1 路径不动）；验证：30 个回合行、A 副本 12 / B 1、行为类别闭集、端点 2/2 通过。
- [x] 4.2 与 v1 的每 run 范围做四项对照（ΔW、ΔR、H1b、H2），写 `data/v2-min/compare.md`；验证：每项给“一致/不一致”与数字依据。

## 5. 报告与旧 change 收口

- [x] 5.1 报告增加「最小复跑」小节：明确 v1 仍是主数据、v2-min 只作方向抽查；验证：数字与 `data/v2-min/` CSV 对齐，无 v1 数字被替换。
- [x] 5.2 修订旧 change `add-injection-policy-benchmark`：移除未执行的 9.3–9.9，在 group 9 留“由 add-benchmark-minimal-rerun 取代”一行；验证：两个 change 的 `openspec validate --strict` 都通过，旧 change 任务回到完成态（`openspec list` 无未完成项）。

## 6. 集成

- [ ] 6.1 集成检查与提交：`openspec validate --strict` 两个 change、`git status` 只含预期文件、无 raw/密钥、时序门禁仍通过；验证：tasks 全勾、提交成功。

## Workflow follow-up

- 评审通过后分别归档 `add-benchmark-minimal-rerun` 与 `add-injection-policy-benchmark`。
- 归档后确认 `openspec list` 不再列出两个 change。
