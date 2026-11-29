# 迭代测试计划：inflight-ledger-closeout

- 分支：feature/inflight-ledger-closeout
- 批次：2026.11.29

## 覆盖取舍

覆盖需求项 = `R-1`..`R-11`（需求清单见 `requirements.md`）。分层映射：unit 覆盖 R-1..R-7 + R-9 的文案断言；systest 覆盖 R-1..R-11 的机械面（checker + 真现场复算）；e2e 覆盖 R-8..R-11 的运行级行（门槛项 2/4/6/9/10/11/12）与 R-6 的真机写链推送面。

- **unit（必测）**：差异集中在 `_classify_carrier` / `plan_dispatch` 过滤 / `_push_ledger` 三处，断言成本最低、回归面集中——新增 7 例推送单测 + 4 例四态与入口同构断言即可覆盖（R-1..R-7）；不做的代价是引擎口径改动无回归护栏。
- **systest（必测）**：台账投影、标准面与门禁面的一致性只有 checker 与真现场复算能拦——8 个 checker 全集 + 两次 `dispatch-plan` 逐字节一致 + 基准对拍（`in_flight` 11 / `stale` 5 / `legacy` 2）；成本中等，能拦住「文实两挂」类问题。
- **e2e（必测）**：覆盖 R-8..R-11 的运行级行（门槛项 2/4/6/9/10/11/12）与 R-6 真机推送面；13 条门槛项里 7 行卡在「POSIX bash / 目标机」；本机 `bash` 是 WindowsApps 的 WSL 桩（`bash -c 'echo BASH_OK'` rc=1），[禁止] 本机代跑。e2e 门槛 = 目标机 `115` 可达 + base clone 内本迭代工作树存在 + 目标机有 POSIX bash；覆盖 entry-contract 套件、`deploy.sh --help` 含 `prune`、真机写链推送复算。
- **不设独立「文档审阅」层**：文档面由 `check_docs.py` + 变更-文档映射核对表承担，归入 systest；纯静态审阅无独立可判定标准。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "人判：引擎四态 / 候选过滤 / 推送三档差异集中且可断言（新增 7 例 + 4 例，证据见 test-reports/push-chain-evidence.md §1 与 integration-evidence.md §2）；确认人=用户，2026-11-29"
  - layer: systest
    stance: needed
    reason: "人判：标准面与门禁面须由 8 个 checker + 真现场 dispatch-plan 复算（11 / 5 / 2 对齐）复核（证据见 test-reports/integration-evidence.md §1-§2）；确认人=用户，2026-11-29"
  - layer: e2e
    stance: needed
    reason: "人判：运行级欠账（entry-contract 套件 / prune --help / 真机写链推送）本机无 POSIX bash 不可替代，门槛与命令清单见 test-reports/threshold-carry-plan.md §5；确认人=用户，2026-11-29"
```

## 通过标准

- **unit**：`python -m pytest skills/_shared/tests -q` 全绿（本轮实测 **782 passed**）；其中 `test_ledger_push.py` 7 例与 `test_workitem_ledger.py` 的四态 / 两入口同构断言必须逐条通过，[禁止] 以 skip / xfail 形式存在。
- **systest**：`check_issue_ledger.py .` / `check_demand_backlog.py .` / `check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py .` / `check_docs.py .` / `test_report_contract.py` / `check_bom_free.py .` 全 rc=0；`dispatch-plan` 两次输出逐字节一致，且 `in_flight=11` / `stale_in_flight=5`（均 `redispatch`）/ `legacy_in_flight=2`（均 `close`，`archive_path` 命中 `2026-11-13-closeout-chain-gaps`）。
- **e2e（R-8..R-11 + R-6，目标机 115，随准出部署轮执行）**：`bash deploy/tests/entry-contract.test.sh` rc=0（含 `(15-a)` / `(15-b)` 与 prune / recycle 用例组）；`bash deploy/deploy.sh --help` 输出含 `prune`；`git -C <wt> status --porcelain -uall` 为空且迭代 `runs/` 与目标机 `runs/` 文件名集合与逐件 blob 相等；台账写链 `git rev-list --count @{upstream}..HEAD` = 0（`deferred` 场景接受「本地已提交、远端待补推」并留痕）。**门槛任一不满足 → 记原因，[禁止] 判通过。**

### 目标机运行级批（e2e 执行清单）

- 逐条命令、预期与门槛见 `test-reports/threshold-carry-plan.md` §5（单一权威）：覆盖归档门槛项第 2 / 4 / 6 / 9 / 10 / 11 / 12 行（单对象通道 2、`deploy.sh --help` 含 `prune`、entry-contract 用例组、`(15-a)/(15-b)`、显式导出证据面回归、工作树空 + `runs/` 对拍、全量守卫套件项）。

### 治理轮演练（9.2，非本迭代执行）

- 前置清单见 `test-reports/threshold-carry-plan.md` §6：对象来源 = 治理报告稳定小节「已合并载体残留（无主）」/「目标机分支残留（无主）」；通道 1/2/3 各 ≥1、逐对象授权、四态 + `path` / `proof` 落 `dev-notes/governance/<ts>/report.md`。本迭代只登记触发点，[禁止] 记为「演练完成」。
