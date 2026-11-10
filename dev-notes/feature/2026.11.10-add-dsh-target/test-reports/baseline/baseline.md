# 基线（closeout-chain-gaps 0.1，事后补记）

> 修复前时刻已过：下列「修复前」值取自本轮改动落地前的实测输出（同一命令、同一仓库），仅作对照基线，不构成新证据。

## 门禁评估对象（#1）

| 视角 | 命令 | 修复前 | 修复后 |
|---|---|---|---|
| admit（master 目录评估 feature 分支） | `worktree_merge_check.py --dir <master> --branch feature/add-dsh-target --change add-dsh-target` | `allowed:false`、`carried: []`、`iterations: []`、`docs_triad.requirements: missing` | `--ref feature/add-dsh-target`：`carried` 4 项、`iterations` 1 项、三件套 `ok`、`iteration_binding.status=ok` |
| qualify（本 worktree） | `--dir . --change add-dsh-target` | `iteration_binding.status=violated`（旧基数判据，2 个 change） | `iteration_binding.status=ok`（清单声明 4 个 change） |

## 分支台账（#7）

| 项 | 值 |
|---|---|
| 本地 `feature/*` | 4（已并入 2 / 未并入 2） |
| 远端 `origin/feature/*` | 113 |
| 台账分类（实测） | A 114 / B 1 / C 2 |

## 测试与守卫基线

- `python -m pytest skills/_shared/tests -q`：改动前 322 passed；改动后 323 passed（新增台账用例）
- 守卫：`check_norms` 0 / `check_skill_contracts` 0 / `check_skill_copy_sync` 0 / `check_verification_pipeline` 0
