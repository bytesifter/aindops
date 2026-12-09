# 迭代测试计划：closeout-report-conformance

- 分支：feature/closeout-report-conformance
- 批次：2026.12.09

## 覆盖取舍

- 覆盖 **R-1..R-9 全部**。其中 R-1 / R-4 / R-8 为文档与口径面（由 `check_norms` + diff 面复核承载）；R-2 / R-3 为校验器行为面（由 `pytest skills/_shared/tests/test_check_report_schema.py` 与手工对拍承载）；R-5 / R-6 / R-7 为执行载体面（`deploy.sh` 与声明面变更，必须真跑取证）；R-9 为只读复核（不产出新代码）。
- 本迭代触碰 `deploy/deploy.sh`（e2e 取证与静态检查路径）与 `deploy/project.yaml`（声明面），属部署域执行载体本身：只靠本地推断无法证明「声明 → 载体执行 → 证据 → 门禁判定」全链成立，故 systest 与 e2e 均须实跑。
- 不覆盖：`governance` / `discard` 类型的既有 schema↔模板漂移（F-177 另批）；存量报告与存量 e2e 证据不回改、不重跑（冻结口径）。
- 计数基线不写死：本计划只陈述「状态与失败数为 0」，不写绝对用例数——F-167 / F-166 的教训正是「把会漂移的数字写进计划」。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "校验器新增断言与语法对拍只有 pytest 能证明行为正确（test_check_report_schema 增 11 例）；同时承载 andops 全量 pytest 回归"
  - layer: systest
    stance: needed
    reason: "本迭代改 deploy/deploy.sh 的 e2e 取证与静态检查执行路径，共享 runner 上的正交套件是入口行为回归面；缺陷面在入口本身，不跑无法证明载体未回归"
  - layer: e2e
    stance: needed
    reason: "e2e 取证新增 timing 与 steps，必须真跑部署域全动词演练才能产出并验证该证据形态；推断不可替代实跑"
```

## 通过标准

- unit：`test --layer unit --app aindops` 与 `--app cli` 两份 `summary.json` 均 `status=pass`、`counts.failed=0`；`python -m pytest skills/_shared/tests -q` `rc=0`（含 `test_check_report_schema.py` 全部新增用例）
- systest：`test --layer systest` 产 `latest/systest/andops/summary.json` 且 `status=pass`、`counts.failed=0`
- e2e：`latest/e2e/summary.json` `status=pass`、`counts.cases=1`，且含 `timing`（`terminal_elapsed` 为数值或带原因 `null`）与 `steps`（覆盖 `build` / `up` / `check` / `smoke` / `recycle` / `recycle_reentry` / `entry-contract` 七键）
- static：`latest/checks/` 下 `shell-syntax` 与六个检查器共 7 份证据全部 `rc=0`，且 `code_fingerprint` 与取证时树一致
- 门禁自检：`python skills/_shared/worktree_merge_check.py --dir . --ref HEAD` 的 `static_checks.per_check` 全 `pass`、`reverify` 所需层证据齐
- 报告对拍：本迭代准出报告跑 `python skills/_shared/tests/check_report_schema.py --type qualify --report <报告> --evidence-root <test-reports>/latest` `rc=0`
- 文档面：`python skills/_shared/tests/check_norms.py .` `rc=0`；旧计划两处更正注记存在且正文零改动（`git diff` 仅新增行）
- R-9 复核：准出报告「实施发现 + 去向」含 F-170 行，指向 `openspec/changes/archive/2026-11-28-diagnose-cli-runner-spawn-flaky`
