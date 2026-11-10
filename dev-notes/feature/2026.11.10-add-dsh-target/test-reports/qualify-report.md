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

## 4. 分层测试证据

| 层 | 状态 | 原因 |
|---|---|---|
| unit | `not_executed` | 本机 `bash` 为 WSL 存根（无发行版），入口 `deploy.sh test --layer` 无法启动；`kubectl` 缺失 |
| systest | `not_executed` | 同上（依赖入口 + 目标环境） |
| e2e | `not_executed` | 同上 |

处置依据：`norms/AGENTS-deploy.md` §七②（环境未就绪 → 提示 + 环境层证据记 `not_executed`，不阻断闭环）。

**就绪读面实测**（Git Bash 5.3.15 可用，`bash deploy/deploy.sh check --json`）：

```json
{"overall":"fail","reason":"kubectl 不可用（目标机集群未就绪）"}
```

补充事实：`kubectl` 不在 PATH、常见安装路径均无；`~/.kube/config` 不存在。即 unit 的 `shared-runner` 载体（ns 内 Job）同样无法提交 → 三层全部不可执行。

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
