# 准出验证报告：entry-contract-convergence（2026.11.25）

- profile：`delivery`
- 执行入口指纹：branch = `feature/entry-contract-convergence`；worktree = `D:\code\andops\.agents\worktrees\entry-contract-convergence`；host = `session-de90bfd8-8224-4f15-8448-8e19576b1e97`；session = `session-de90bfd8-8224-4f15-8448-8e19576b1e97`
- 机器：`101`（`.dsh/machines/active`）；环境：`test`（`deploy/envs/test.env`）
- 证据指纹：`4409ebe4`（最终树，`git rev-parse --short HEAD` = `fe8604d1`）

## 要点（先看这里）

- 门禁机械面：`worktree_merge_check.py` → `allowed=true`，`per_layer = unit:pass / systest:pass / e2e:pass`，`per_check.shell-syntax = pass`；`docs_triad = 全 ok`；`iteration_binding = ok`（5 个 change 全部声明且被分支携带）。
- 准入评估器：`assess.py` → `recommended_disposition = allow`，16 条 findings 全为 `machine_pinning` 的 advisory（`dated` 与条目性提示，非违规）。
- **未闭合项**：内容面审计的 AI 面（`and-norm-audit` / `and-design-audit`）本轮未执行，理由与待判项见「内容面审计」节；`lifecycle.json`（C 表）未创建（F-161 已登记该缺口）。

## 门禁判定

| 项 | 结论 | 依据 |
|---|---|---|
| 执行入口 | 通过 | 当前 worktree = feature 分支，非 master |
| 改动门槛 | 通过 | 本轮 diff 含代码 / 测试 / 规范 / 文档（52 文件，+1956 / −60） |
| 迭代↔change 双向一致 | 通过 | `iteration_binding.carried` = 5 change，`declared` 与之一致，无孤儿 |
| 三件套齐备与对齐 | 通过 | `docs_triad`：requirements / design / test-plan / cross_refs 全 `ok` |
| 机器名硬编码自查（advisory） | 记账 | 16 条 `machine_pinning` 提示均为 `dated` 或条目性，按 `./norms/AGENTS-deploy.md` §九 三态口径不阻断 |

## 验证闭环步骤

| 步 | 动作 | 结果 |
|---|---|---|
| 1 | 合入 master（同步主干） | `dae5887f` merge master → 无冲突 |
| 2 | 提交本轮改动 | `fe8604d1`（最终树重取证据） |
| 3 | 目标机构给 | 目标 worktree `/root/.andops/worktrees/andops/feature/entry-contract-convergence` 在位，HEAD = `fe8604d1` |
| 4 | unit | `latest/unit/{andops,cli}/summary.json` `status=pass`，指纹 `4409ebe` |
| 5 | systest | 本轮现场执行：`test --layer systest --env test --branch feature/entry-contract-convergence` → `status=pass`，证据 `latest/systest/andops/`，归档 `runs/20261125-090403-4409ebe/` |
| 6 | e2e | `latest/e2e/summary.json` `status=pass` |
| 7 | static | `latest/checks/shell-syntax.json` `pass` |
| 8 | 收证与清理 | 入口日志确认「Job 清理（同步收证后即清）」+「快照清理：4409ebe4（无认领引用，D6）」 |
| 9 | 准入评估器 | `assess.py` → `allow` |

## 偏差记账

1. **systest 证据由本轮补取**：进入准出时门禁仅报 `systest/andops 证据缺失`（unit / e2e / static 已在位），本轮在 101 上重新执行 systest 并回传证据，门禁随之 `allowed=true`。
2. **`latest/systest` 与 `runs/20261125-090403-4409ebe` 为本轮新增**，其余层证据沿用前轮（指纹同值 `4409ebe`，故可寻址）。
3. **`lifecycle.json` 未创建**：属 F-161 已登记缺口（qualify 侧不产 C 文件），本轮不擅自补造。
4. **内容面审计 AI 面未执行**（见下节）：不为闭合而假装执行。

## 三件套语义对齐结论（AI 判定）

- `requirements.md` R-1～R-10 与 5 个 change 的 What Changes 映射一致；决策 D1～D12 与 `design.md` 逐条对得上；`test-plan.md` 三层 `needed` 已由人确认（2026-11-24），代码实现与表态一致。
- 一致性核对（change ↔ 代码）：5 个 change 的 tasks 已全部勾选或留有窗口项记录；未发现「文档承诺 > 实现」的空头项。

## 内容面审计

| 面 | 结论 | 依据 |
|---|---|---|
| code | 机器面通过 | `check_contracts.py` rc=0；契约套件 `pass=247 fail=0`（`runs/` 归档） |
| norm | 机器面通过 / AI 面待判 | `check_norms.py .` rc=0。AI 面（`and-norm-audit`）本轮未执行：规范改动集中在 `AGENTS-deploy.md` §三 / §五 / §八，属结构性新增义务，建议准入侧按 `mixed` 面复判 |
| design | 机器面通过 / AI 面待判 | `check_docs.py .` rc=0；`docs/reference/skill-map.md`、`docs/architecture/*` 的动词面已改指针形态。AI 面（`and-design-audit`）本轮未执行，同上 |
| article | 不适用 | 本轮无 `articles/` 产物 |

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| 契约套件无「按组运行」能力，单次验证固定 12–25 分钟，直接导致本轮多次「改一行→全量重跑」的返工 | 待登记（master 侧 `and-workitem-register`）：`add-contract-suite-group-filter`（建议：`--only <组>` 或 `--from/--to`），收益覆盖 qualify / admit 每轮 |
| 快照身份断言（组 18）最初通过「污染提交路径」构造，结果被入口的 sha 判等重建掩盖，改为函数级单测才成立 | 已在本轮实现中改正；该方法可复用（测试写作纪律：优先函数级单测而非路径注入） |
| `lifecycle.json` 缺生产者（F-161） | 已登记，本轮未处理 |
| 内容面 AI 审计未执行（本报告第 6 节） | 交准入侧复判；若准入要求必须执行，应在下一轮补 `and-norm-audit` / `and-design-audit` |
