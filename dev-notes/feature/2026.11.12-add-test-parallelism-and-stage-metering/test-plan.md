# 迭代测试计划：add-test-parallelism-and-stage-metering

- 分支：feature/add-test-parallelism-and-stage-metering
- 批次：2026.11.12

## 覆盖取舍

- 本迭代全部改动落在部署入口（deploy.sh）与规范/声明面——四层全跑：unit 覆盖 python/node 运行时契约（含门禁引擎回归）；systest 覆盖入口 shell 套件全量（28 个，含本轮新增行为）；static 覆盖 shell 语法（声明检查）；e2e 覆盖部署域全动词演练（含 entry-contract 契约回归）。e2e 同时是本轮改动（deploy.sh 大改）的最强回归面，不可豁免。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: ""
  - layer: systest
    stance: needed
    reason: ""
  - layer: e2e
    stance: needed
    reason: ""
```

## 通过标准

- unit（覆盖 R-3 / R-4 的底层引擎回归面：门禁引擎与 _shared 契约零回归）：经入口 `test --layer unit` 产出两份证据（andops / cli），summary.json 均 status=pass，code_fingerprint 同本轮树指纹；门禁引擎（worktree_merge_check）回归零失败
- systest（R-1 / R-3）：经入口 `test --layer systest` 产出一份证据（andops），summary.json status=pass（28 套件 0 失败，计数口径 = 套件）；worker 池执行（summary.parallelism.workers ≥ 1 留痕，R-4）；本轮墙钟对比上轮 systest 段留痕（对照 stage_target_seconds=240）
- static（R-2 的同步基线 + 全仓 shell 语法）：经入口 `test --layer static` 产出 checks/shell-syntax.json，rc=0（契约测试含本轮新增场景全绿为前置事实）
- e2e（R-1 / R-2 的入口契约全量回归）：经入口 `test --layer e2e` 整项目一份 status=pass（六动词演练 + entry-contract 契约回归含 (13) 组全绿）
- 计量留痕（R-4）：systest 证据 timing.terminal_elapsed 与 parallelism.workers 可复查（8.2 核验项）
