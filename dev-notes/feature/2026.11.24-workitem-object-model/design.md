# 迭代：workitem-object-model — 设计（进行中）

> 本文件由 `sync-batch-dispatch-with-openspec-branch-rule` 任务 2.1 建立，仅承载「建树口径推演表」；完整三件套由 `/and-iteration-draft` 在准出阶段派生（若本文件已存在则该步骤不覆盖，人工合并后续草案）。

## 建树口径推演（三种场景 × 两侧条文）

| 场景 | `AGENTS-openspec.md` 结论 | `ledger-standards.md` §8.1 结论 | 一致 |
|---|---|---|---|
| 单 change（非批次派发） | DSH `create_worktree` name = change 名；分支 `feature/<change>` | 不适用（派发标准只约束批次） | 是 |
| 批次派发（`and-workitem-dispatch`，≥1 条台账项 + `feat_dir` ≠ 任一 change 名） | 树名 = `<feat_dir>`、分支 `feature/<feat_dir>`；change 清单由迭代页脚承载 | 建**一棵** `<feat_dir>` 树、分支 `feature/<feat_dir>`，六步同值承接 | 是（例外条与派发标准同文案） |
| 改测试机 / 机器调整 | 仍为单 change 规则（name = change 名） | 不适用（非派发动作） | 是 |

判据三条（openspec 例外条）：① `feat_dir` 与任一拟立 change 名不等；② 台账存在指向该树的 `承接:` 已派发行；③ 承载 change 数 ≥1。三条同时成立才走例外，否则回单 change 规则。

## 实例复核

- 本轮批次树 `workitem-object-model`：`feat_dir` 与四条 change 名均不等（①）、台账四行 `承接:` 指向该树（②）、承载 4 条 change（③）→ 走例外，`git worktree list` 显示 `feature/workitem-object-model`。
- `ledger.py dispatch-verify --feat-dir workitem-object-model --item D-29 --item D-32 --item F-115 --item D-37 --require-worktree` 输出 `ok: true`、`entry: master`。
