# Tasks

## 1. 盘点引擎摘要层（worktree_inventory.py）

- [x] 1.1 改前基线：在 master worktree 运行 `python skills/_shared/worktree_inventory.py --project 0000000000000000000000000000000000000000 --master-dir <master worktree> --json`，把全量 stdout 落临时基线文件并记录 sha256 与字节数。验证：基线文件可 `json.loads`，sha256 与字节数已记入本轮实施记录。
- [x] 1.2 在 `skills/_shared/worktree_inventory.py` 新增摘要构造（信封 `schema` / `engine` / `as_of` / `root` / `detail_path` + `counts` + `top`），`main()` 默认打印摘要；新增 `--full`、`--out`、`--top`；`--json` 保持现行全量别名；`--output-dir` 分支原样。验证：默认命令输出含摘要键；`--full` 输出全量顶层键；`--help` 含三个新开关。
- [x] 1.3 落盘与失败语义：`--out` 先写同目录临时文件再 `os.replace`，父目录不存在时创建；`--out` 与 `--output-dir` 互斥 rc=2；摘要 `detail_path` 指向落盘文件。验证：`--out <临时文件>` 后 stdout 摘要含 `detail_path` 且文件 JSON 可解析；`--out` + `--output-dir` 返回 rc=2 且 stderr 有因；写失败时旧文件不变。
- [x] 1.4 计数一致性：摘要 `counts` 从同一 `inv` 派生，与全量数组长度 / 分桶逐项相等；未观测面保持 `null`，不得折成 `0`。验证：同一输入分别取默认摘要与 `--full`，用一段 Python 断言 `counts.sessions.total == len(full["sessions"])`、`counts.git_worktrees.total == len(full["git_worktrees"])`、`counts.unregistered_worktrees is None`（DSH 宿主 `worktree_source=git` 场景）。
- [x] 1.5 兼容锁回归：`--json` 且无 `--out` / `--output-dir` 的全量 stdout 与 1.1 基线 sha256 相等；`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 全绿。验证：sha256 对拍相等 + pytest 通过。

## 2. 台账 query 摘要层（ledger.py）

- [x] 2.1 在 `skills/_shared/scripts/ledger/ledger.py` 新增 `build_query_summary(rows, filters, root, top_n)`；`query` 默认输出摘要（`schema` / `engine` / `as_of` / `root` / `count` / `by_ledger` / `by_status` / `by_priority` / `top` / `filters`）；新增 `--full`（保持现行 `{"rows", "count"}`）、`--out`、`--top`。验证：默认 `query --root .` 输出含上述键；`--full` 仍只有 `rows` 与 `count`；`--ledger F --priority P1` 的 `filters` 正确回显且 `count` 与 `--full` 的 `len(rows)` 相等。
- [x] 2.2 top-N 与分组边界：默认 `--top 10`；`--top 0` 省略 `top` 键；负数 rc=2；`by_status` 按状态前缀分组（`已派发(summarize-engine-output)` 归入 `已派发`），`by_priority` 含 `P0` / `P1` / `P2` / 未知桶。验证：本仓全量 query 检查 `by_status` 无带半角括号的键；`--top 0` 无 `top`；`--top -1` 返回 rc=2。
- [x] 2.3 回归：`python -m pytest skills/_shared/tests/test_workitem_ledger.py -q` 全绿；`query_ledger()` 的函数签名与返回 `list[dict]` 不变，其它子命令（`stats` / `accept` / `append`）输出不受影响。验证：pytest 通过 + `python -c "import sys, pathlib; sys.path.insert(0, 'skills/_shared/scripts/ledger'); import ledger; assert isinstance(ledger.query_ledger(pathlib.Path('.')), list)"`。

## 3. 体积报告信封与落盘（volume_report.py）

- [x] 3.1 在 `skills/_shared/scripts/volume_report.py` 输出加信封 `schema` / `engine` / `as_of` / `root` / `detail_path`，`sections` / `any_over` 原值不变；新增 `--out`；不新增 `--full`（该引擎无更深明细）。验证：`python skills/_shared/scripts/volume_report.py .` 四段键齐全、`any_over` 为 bool；`--out <临时文件>` 的 `sections` 与 stdout `sections` 深比较相等。
- [x] 3.2 四计数回归：`runs` / `raw_manifest` / `events` / `archive` 的 `path` / `bytes` / `files` / `budget_bytes` / `over` / `growth_30d_lines` 字段名与类型不变；`bytes` / `files` 不取整。验证：改前先存一份 `sections` 基线，改后对新输出 `sections` 做 `json.loads` 深比较相等；`over` 与 `any_over` 关系自洽。
- [x] 3.3 治理消费面：按 `_shared/templates/governance-report.md:122` 的四项原值引用口径，确认报告仍可直接从 `sections` 取四段 `bytes` 与 `over`，无需解析摘要外包装。验证：用脚本从新输出取 `sections.runs.bytes` / `.over` 等四组值并打印，结果与观测原值一致。

## 4. 镜像与接口说明同步

- [x] 4.1 把 `skills/_shared/worktree_inventory.py`、`skills/_shared/scripts/ledger/ledger.py`、`skills/_shared/scripts/volume_report.py` 逐字节同步到 `.dsh/skills/_shared/` 对应镜像；不单独演化镜像逻辑。验证：三对文件 `git hash-object` 相等；分别运行 `python .dsh/skills/_shared/worktree_inventory.py --help`、`python .dsh/skills/_shared/scripts/ledger/ledger.py query --help`、`python .dsh/skills/_shared/scripts/volume_report.py .` 均 rc=0。
- [x] 4.2 在三个引擎 docstring 与 `--help` 写明层级约定：默认摘要 / `--full` 全量 / `--out` 落盘 / `--json` 为全量兼容别名 / 体积报告无 `--full`。验证：三份 `--help` 文本含上述五条约定，且默认命令实际行为与文本一致。
- [x] 4.3 更新 `norms/core/inventory-contract.md` 的输出形态条款：默认摘要信封（`schema` / `engine` / `as_of` / `root` / `detail_path`）、`--json` 全量兼容、`--full`、`--out`；文件尾版本升；`ledger-contract.md` 不动。验证：`grep -n "默认摘要\|--full\|--out" norms/core/inventory-contract.md` 命中，`python skills/_shared/tests/check_norms.py .` rc=0。
- [x] 4.4 再生快照与镜像：`python skills/_shared/sync_core_snapshot.py` → `python skills/_shared/local_copy_sync.py`；验证 = `python skills/_shared/tests/check_core_snapshot.py` 与 `check_skill_copy_sync.py` rc=0，`skills/_shared/references/inventory-contract.md` 哈希与 `.dsh` 副本一致且快照头含新源哈希。

## 5. 集成验证与回归

- [x] 5.1 三引擎实测：对同一输入分别取摘要与全量，断言摘要计数 / 分组与全量一致；记录三引擎默认输出字节数与 F-185 基线（133.6KB / 57 次调用）对照口径。验证：输出一张三行对照表（引擎 / 摘要字节 / 全量字节 / 计数一致 bool）。
- [x] 5.2 全量回归：`python -m pytest skills/_shared/tests/test_worktree_inventory.py skills/_shared/tests/test_workitem_ledger.py skills/_shared/tests/test_worktree_classify.py -q` 全绿；用 1.1 基线文件跑 `python skills/_shared/worktree_gate.py --inventory <baseline.json> --session smoke --idle-days 14` 冒烟 rc=0；用 1.3 生成的分片目录跑 `python skills/_shared/read_inventory_slice.py --index-dir <dir> --type changes --anchor <name>` rc=0。验证：pytest 输出全绿 + 两条冒烟命令 rc=0。
- [x] 5.3 空值语义回归：对本仓当前 DSH 输入断言 `counts.unregistered_worktrees is None`；`counts.target_branches.summary` / `counts.target_worktrees.summary` 在该面 `*_source` 为 `unobserved:*` 时保持 `null`，不得出现 `0`；`volume_report` 的 `over: false` 与 `0` 字节不可混淆。验证：一段 Python 断言脚本通过并打印相关键值。

## Workflow follow-up

- 实现完成后进入准出：按 `aind-feature-qualify` 跑分层测试，证据落 `dev-notes/feature/2026.12.05-converge-inventory-engine/test-reports/`。
- 满足项目评审后按 `openspec-archive-change` 归档本 change。
