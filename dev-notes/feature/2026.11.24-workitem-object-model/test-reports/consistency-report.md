# change↔代码一致性核对报告（2026.11.24-workitem-object-model）

- 时间：2026-11-24 18:05
- 档位（profile）：delivery
- 核对范围：`add-workitem-roadmap-model` / `add-task-workitem-type` / `add-dispatch-parallel-criteria` / `sync-batch-dispatch-with-openspec-branch-rule`（本步重取分支携带集）
- 核对方式：`openspec validate --changes`（内置 change 工件一致性）+ 逐 change tasks 完成度（`worktree_merge_check.py --completeness-only`）+ 关键交付物存在性抽查
- 边界：本报告 [禁止] 作为 `and-feature-admit` 合并门禁输入（门禁只消费 `summary.json`）

## 结论

**可复核 CRITICAL 数：0**

- `openspec validate --changes`：4 passed / 0 failed（四条均 `skip_specs: true`，按仓规不设 specs）。
- change 完成度：四条全 `complete`（16/16、11/11、13/13、5/5，共 45 项）。
- 交付物抽查（均可指认）：`dev-notes/milestones.md` / `dev-notes/tasks.md` 由 render 生成；`skills/_shared/tests/check_milestone_ledger.py` / `check_task_ledger.py` 在位；`ledger.py` 册注册表 `LEDGER_SPECS` 内 4 册（F/D/M/T）；`dispatch-plan` 输出含 `parallel` 段（实测取证 `test-reports/parallel-sample.md`）；`norms/AGENTS-openspec.md` 含「批次派发例外」；`test_dispatch_parallel.py` / `test_ledger_retype.py` 等 35 项新用例在册。

## 本轮追加修正（范围外，已记账）

| # | 修正 | 位置 | 验证 |
|---|---|---|---|
| C1 | 集群段后恢复契约沙箱（F-131），组 (17) 7 条断言转绿 | `deploy/tests/entry-contract.test.sh`（fi 后 `export EV_ROOT/EV_LATEST`） | 契约套件 rc=0；e2e 层 1/1 pass |

## 分组 findings

### CRITICAL（带 `<file>:<lines>` 位置证据）

无。

### WARNING（记账，继续）

| # | finding | 位置证据 |
|---|---|---|
| W1 | 下游项目缺册即红：`precommit` 读四 checker，缺 `dev-notes/milestones.md` / `tasks.md` 时 checker rc=2 | `norms/AGENTS-docs.md:142`（白名单四处）；`skills/_shared/tests/check_milestone_ledger.py:150`（台账缺失 → rc=2）；`skills/_shared/scripts/ledger/ledger.py`（`precommit` 按册遍历） |

- 处置：已写入迭代 `requirements.md` / `design.md`「下游承接项」（BREAKING=是），建议承接 change `seed-ledger-pages-on-update`；不阻断本轮（本仓两册已在位）。

### SUGGESTION（记账）

| # | finding | 位置证据 |
|---|---|---|
| S1 | `machine_pinning` 命中 1 条但无机器取值语义：命中行为 design 附录的台账甄别表引用行（`D-30` 一行），不含机器名 | `openspec/changes/add-workitem-roadmap-model/design.md:103`（引擎输出 `dated=false`）；人工复核：该行为「存量甄别清单」引用台账原文，非机器选择 |
| S2 | systest 首跑单套件偶发红：`skills/and-machine-provision/tests/owner-coverage.test.sh` 在共享 runner 首轮 rc=1，同树单跑 29/29 全过、复跑层绿 | `test-reports/runs/20261124-153315-cdcf178/systest/andops/suites.rc:20`（`owner-coverage.test.sh rc=1`）；复跑证据 `test-reports/latest/systest/andops/summary.json`（status=pass, 29/29） |
