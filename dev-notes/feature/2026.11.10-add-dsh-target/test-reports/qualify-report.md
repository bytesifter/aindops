# 准出报告（and-feature-qualify · feature/add-dsh-target）

## 1. 门禁结果

| 门禁 | 结果 |
|---|---|
| 执行入口非 master | ✅ `feature/add-dsh-target`（worktree `add-dsh-target`） |
| 存在改动 | ✅ 与 master 差异 339 文件 |
| 入口门禁 `worktree_ops_gate` | ✅ `allowed: true` |
| 迭代 ↔ change 双向一致 | ✅ `iteration_binding.status=ok`（4 声明 / 0 孤儿 / 0 未做） |
| 迭代三件套齐备 | ✅ `docs_triad` 全 `ok`（含互引可检） |

## 2. change 完成度（人判留痕）

| change | verdict | 人判 |
|---|---|---|
| `add-dsh-target` | complete | 交付 |
| `iteration-as-declared-unit` | complete | 交付 |
| `closeout-chain-gaps` | incomplete（21/22） | **接受**：唯一未勾 5.2（`carrier: local` 代码已提交，验证需目标机） |
| `add-dsh-state-reader` | incomplete（0/26） | **接受**：规划态，不在本次准出范围 |

## 3. change ↔ 代码 一致性核对（AI 层，本步重取）

| change | 关键声明 | 代码证据 | 结论 |
|---|---|---|---|
| add-dsh-target | 宿主 profile 表 / 声明面根 / 单份 manifest `targets` + faces / update 多宿主 | `cli/src/hosts.ts`、`cli/src/opencode.ts`（`manifestTargetsOf`）、`cli/test/{targets,dsh,manifest,update-targets}.test.mjs` | 一致 |
| iteration-as-declared-unit | `iteration_binding` 双向核对、`--profile`、页脚 `批次`+`change 清单` | `skills/_shared/worktree_merge_check.py`（`iteration_binding` / `docs_triad_multi`）、`worktree_branch_changes.py`（`changed_paths`） | 一致 |
| closeout-chain-gaps | `--ref` 评估、分支台账、`carrier: local`、内容面路由、异步义务 | `worktree_merge_check.py`（`--ref`）、`branch_ledger`、`deploy/deploy.sh`（`local_run` / `local_static_run`）、两 skill 标准 | 一致（5.2 验证待目标机） |
| add-dsh-state-reader | 仅在 proposal 声明读取面 | 无实现（0 任务） | N/A（规划态） |

无带 `<file>:<lines>` 证据的 CRITICAL → 不停下。

## 4. 分层测试证据（目标机 101 实测）

| 层 | 状态 | 被执行单位 |
|---|---|---|
| unit | **pass** | `andops`、`cli` |
| systest | **pass** | `andops` |
| e2e | **pass** | 项目一份（build → up → check → smoke → recycle ×2 → entry-contract） |
| static | **pass** | `shell-syntax` |

- 三层与静态证据同指纹：`d977e7b2f87316578278be6e9637b8379c6de1dd079f0e4431c6f38edec90fad`（与引擎 `code_fingerprint(HEAD)` 一致）
- 执行通道：目标机 `~/.andops/worktrees/andops/feature/add-dsh-target/deploy` 经入口 `deploy.sh`（git 由 skill 直驱：`fetch` + `worktree add`）
- 就绪：`bash deploy.sh check --json` → `{"overall":"pass"}`
- 证据落点：`test-reports/latest/{unit/<unit>,systest/<unit>,e2e}` + `checks/shell-syntax.json`，已随分支提交（`e827f85`、`7ef4eb3`）

## 5. 实施中发现（本轮修复 + 待跟进）

| # | 发现 | 处置 |
|---|---|---|
| F1 | `test --async` + `--collect` 只搬 `junit.xml`/`rc.txt`，**不产出 `summary.json`/`report.md`**（`evidence_emit` 仅在同步路径调用）→ 异步证据不可被 G3 寻址 | 本轮改用同步形态取证；**待修**（缺 async 证据口径） |
| F2 | 入口迭代解析器仍要求页脚 `**分支**`（声明制未落到 `deploy.sh`） | 本轮补兼容注记（规范按旧行读入忽略）；**待修**（解析器应认 `批次` + `change 清单`） |
| F3 | `test --layer e2e` 的演练步 `up --env ${envname}` 在未传 `--env` 时变空值 → 演练失败 | 本轮显式 `--env test` 通过；**待修**（缺省 env 解析） |
| F4 | `owner-gate.test.sh` 临时仓库根缺 `andops.yaml`（声明面根改动后夹具失效） | 本轮补夹具（`65b0797`） |
| F5 | 台账用例在 runner 上 `git commit` 退出 128（无全局 user 配置） | 本轮用例内设身份（`98dfc06`） |

**未执行的本地自检**（不作证据，仅记录）：`pytest skills/_shared/tests` 323 passed、`check_norms` 0、契约守卫 0、副本同步 0、流水线检查器 0。

## 5. 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 |
|---|---|---|---|
| 2026.11.10-add-dsh-target | `code` | 无（code 面不调用审计 skill） | 按 `**内容面**` 声明，无需审计 |

## 6. 语义对齐（三件套链覆盖，AI 判定）

`requirements.md` 的 R-1…R-6 → `design.md` 的 D1…D7 → `test-plan.md` 的层表态，链覆盖成立；R-6（state-reader）在 test-plan 中显式标为不覆盖且理由是「未开工」。

## 7. 推送

- 分支：`feature/add-dsh-target` → `origin`（gitee）
- `git fetch origin` 失败（SSH 权限不可用）→ 主干同步判为「本地 master 已是最新已知尖端 `af246be`」，`git merge master` = Already up to date；推送结果见提交后记录。
