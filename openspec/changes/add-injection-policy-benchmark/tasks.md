# Tasks

## 1. 分析动作脚手架与夹具模板

- [x] 1.1 建 `dev-notes/analysis/20261201-skill-injection-benchmark/` 骨架（`harness/`、`fixture/`、`data/`、`.gitignore` 忽略 `runs/` 与 `harness/*.local.yml`）；验证目录树与 `git status`——被忽略路径不出现。
- [x] 1.2 写夹具模板 `fixture/taskq/`：`src/taskq/{__init__,cli,store}.py`、`tests/test_cli.py`、`README.md`、`openspec/config.yaml`、基线 spec `openspec/specs/task-management/spec.md`；验证：复制到仓外临时目录后 `openspec list --json` 的 root 指向该目录、`python -m pytest` 全绿、`git init` + 基线提交后工作树干净。
- [x] 1.3 写 `fixture/taskq/README.md`，记录基线验收命令与预期输出（pytest、openspec validate、旧 JSON 兼容样例）；验证：照 README 在仓外副本执行一次，命令全部通过。

## 2. Harness

- [x] 2.1 写 `harness/prompts.json`：15 轮（12 explore + 1 propose + 2 apply）的阶段、正文、探针（第 6 轮）与诱饵（第 10 轮）、两臂前缀规则；验证：A/B 前缀之外逐字节相同，JSON 可被 `python -m json.tool` 解析。
- [x] 2.2 写 `harness/driver.py`：`BENCH_ROOT`/`--bench-root`、local patch 派生、run 目录创建、夹具复制 + 三个 skill 正文复制与 sha256、`git init`+commit、15 轮 `dsh headless --session-id --json --approval-policy never` 循环、逐轮超时、抓取 `--json` 流与 session 日志、写 `meta.json` 与 manifest 行；验证：`--dry-run` 只打印计划不执行，前缀拼装单测通过。
- [x] 2.3 写 `harness/analyze.py`：解析 session 日志，输出每轮/每 run 的确定性指标（副本数/字节、`ΣS`、`ΣS × 后续调用数`、调用数、重复 `openspec` 入口检查、miss/cacheRead/output、断裂位置）；验证：对预检会话与合成样例各跑一次，字段齐全且手工抽算一致。
- [x] 2.4 写 `harness/replay.py`：按调用骨架扫描副本数 0–19 × 断裂次数 0–8，输出 `data/replay.csv`；验证：n=0 与 n=1 的结果可由公式手算复现，网格覆盖完整。
- [x] 2.5 写 `harness/headless.patch.example.yml`（占位符，不含内网地址与密钥）与 `harness/README.md`（调用方式、BENCH_ROOT、patch 派生、密钥不落盘）；验证：示例可被 YAML 解析，README 中命令与实际调用一致。
- [x] 2.6 Harness 自检：在仓外临时 `BENCH_ROOT` 跑 2 轮 dry run，断言 session id 可捕获、技能注入 1 次、`--session-id` 续接后 `turn/start` 递增且正文不重注；验证：自检脚本退出码 0，临时目录可清理。

## 3. 预注册与预检

- [x] 3.1 写 `protocol.md`：H1（副本成本）/H1b（二次入口检查）/H2（仅迁移是否安全）、两臂、15 轮剧本、指标与公式、端点、运行矩阵与顺序、预测值、pilot 规则、不替换重跑规则、盲评 rubric；验证：小节齐全且与 design D3/D4/D9/D10 逐条一致。
- [x] 3.2 跑 `harness` 预检：headless 技能注入、续接不重注、二次注入不去重、外置目录技能发现、无人值守写入、`openspec init`；验证：每项断言通过，证据写入 `data/preflight.md`。
- [x] 3.3 冻结协议：单独提交 `protocol.md` + `harness/` + `fixture/`；验证：`git rev-parse HEAD` 记入 `data/preflight.md`，提交时 `data/manifest.jsonl` 尚不存在（证明协议先于运行）。

## 4. 试运行与主矩阵

- [x] 4.1 Pilot：按协议跑 1 次 B 臂 15 轮（仅工具链校验，不入主矩阵）；验证：15 轮全部落盘、端点检查执行并记录；若夹具或端点有缺陷，修复后记录偏差再进主矩阵。
- [x] 4.2 主矩阵前半：按预注册顺序 A-01、B-01、B-02 各跑 15 轮；验证：3 个 run 目录、3 个 session id、每 run 15 个 `turns/turn-*.jsonl`、manifest 3 行。
- [x] 4.3 主矩阵后半：继续 A-02、A-03、B-03；验证：6 个 run 全部完成，失败逐条记录，无静默替换。
- [x] 4.4 冻结原始证据：复制 session 日志到 run 目录、计算 sha256、追加 manifest；验证：sha256 与源文件一致，仓内 `git status` 不出现原始日志。
- [x] 4.5 行为与端点落账：逐 run 记录 explore 期写文件、探针答案、诱饵结果、端点（`validate --strict` / tasks / pytest / diff 范围）到 `data/behavior.csv`；验证：6 行齐全，类别为闭集。
- [x] 4.6 跑分析：`analyze.py` → `data/runs.csv`，`replay.py` → `data/replay.csv`；验证：90 个回合行、A 臂副本 12 / B 臂 1、抽 2 个 run 用公式复算一致。

## 5. 质量盲评

- [x] 5.1 定义并执行盲评：评估者只收到目标、12 轮决策点与 change 工件，不收到臂名/transcript；5 维 0–2 分，两名评估者，记录 `data/quality.csv`；验证：盲评材料不含臂标识，6 个 run 都有分。
- [x] 5.2 一致性核对：对同一 run 的第二评与第一评对比，报告一致/不一致项；验证：一致性结论写入 `data/quality.csv` 说明列或 `data/preflight.md`。

## 6. 报告

- [x] 6.1 写 `report.md`（假设 → 数据 → 判决）：逐条给 H1/H1b/H2 判决，列出被证伪项与残留疑点、效度威胁、复算入口（BENCH_ROOT、命令、session id/hash、协议 commit）；验证：每节非空、每个 H 都有判决、被证伪项与残留疑点各至少一条。
- [x] 6.2 数字对拍：从 `data/runs.csv` + `data/manifest.jsonl` 抽 2 个 run 手工重算写入/增量读取/观测 miss；验证：报告数字与重算一致，无来源不明的数字。

## 7. 文章

- [x] 7.1 在 `articles/skill-invocation-discipline.md` 新增 §五「对照实验：同一剧本，两种注入策略」，现 §五→§六、§六→§七，链接到 `../dev-notes/analysis/20261201-skill-injection-benchmark/report.md`；验证：编号连续、链接路径可解析。
- [x] 7.2 主张对齐：§五 每句结论能在 `report.md` 找到对应判决；验证：无超出报告数据的断言，无与判决相反的表述。

## 8. 集成检查

- [x] 8.1 仓库卫生：`git status` 只含预期文件；`git grep` 命不中 `10.126.126.3` 与 `NEWAPI_API_KEY` 值；无 `.zstd`/session 日志入库；`.gitignore` 生效。
- [x] 8.2 变更校验：`openspec validate --strict add-injection-policy-benchmark` 通过；`openspec status --change add-injection-policy-benchmark` 的 proposal/design/tasks 全部 done。
- [x] 8.3 时序审计：`git log` 证明协议提交早于首个 run（`data/manifest.jsonl` 首次提交晚于协议），报告与文章提交在其后；验证：`git log --format="%H %s"` 记录顺序。
- [x] 8.4 复现演练：按 `harness/README.md` 跑 `--dry-run` + 用已有 session 日志跑 `analyze.py`；验证：两条命令在新 shell 可复现，输出与已提交 CSV 一致。

## 9. 第二轮完整数据（复跑）

- [ ] 9.1 写 `rerun-protocol.md`：同协议复跑、新 BENCH_ROOT、新 run id、v2 主数据 / v1 对照、冲突与中止判据；验证：目标、协议不变项、运行根、run id、数据落点、对照判据、盲评与偏差规则齐备。
- [ ] 9.2 环境冒烟：`harness/self_test.py` + 一次最小 headless 调用，确认 provider、凭据、技能注入正常；验证：self-test PASS 且最小调用返回非空。
- [ ] 9.3 第二轮主矩阵：`BENCH_ROOT=D:\code\andops-bench\rerun-20261202`，按 A-01b、B-01b、B-02b、A-02b、A-03b、B-03b 顺序跑 6 次；验证：6 个 run 目录、6 个 session、每 run 15 轮、无 abort。
- [ ] 9.4 第二轮证据冻结：session 日志复制与 sha256、写 `BENCH_ROOT/data/manifest.jsonl`；验证：sha 与源一致，仓内不出现 raw 日志。
- [ ] 9.5 第二轮分析：analyze / replay / behavior 指向新 bench root 与 v2 data dir；验证：90 个回合行、A 副本 12 / B 1、行为类别闭集。
- [ ] 9.6 版本对照：v1 与 v2 的 ΔW/ΔR、H1b、H2 对比；验证：对照表写入 report，若方向冲突则并列两轮并分析原因。
- [ ] 9.7 第二轮盲评：对 v2 的 6 个 change 工件重新匿名盲评（两名评估者）；验证：6 样本 × 2 评估者齐全，映射恢复，一致性记录。
- [ ] 9.8 更新报告与文章：v2 作为主数据，v1 作为第一轮对照；验证：报告数字与 v2 CSV 对齐，文章 §一 表格与 §四 边界说明同步更新。
- [ ] 9.9 第二轮集成与提交：validate、git status、commit；验证：tasks 全勾、无 raw/密钥入库、时序门禁仍通过。

## Workflow follow-up

- 评审通过后执行 `/openspec-archive-change` 归档本 change。
- 归档后确认 `openspec/changes/archive/` 下出现本 change，且 `openspec list` 不再列出。
