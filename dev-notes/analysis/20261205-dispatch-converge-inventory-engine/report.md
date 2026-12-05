# 派发报告：盘点引擎与度量批（2026.12.05-converge-inventory-engine）

> 状态：**已派发并承接就绪**（锁定提交已推送 + 一棵 worktree 已建且注册 + 会话已迁入）。
> 本批 9 条 / 493 分，批次主题与条目见 `../20261205-dispatch-batch-plan/plan-v2.md` 批 A。

## 入口指纹

- branch：`master`（锁定 / 建树段）→ `feature/converge-inventory-engine`（迁入后）
- worktree：`D:\code\andops`（与 `git rev-parse --show-toplevel` 一致）→ `D:\code\andops\.agents\worktrees\converge-inventory-engine`
- host：`dsh`（Web GUI 127.0.0.1:6323）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`，判据 `base-definition.md` §七

## 取数与候选

- `dispatch-plan`（2026-12-05，F / D / M 三册）：候选 **62** 条（P0 1 / P1 26 / P2 30），弃选 11 条（全部「暂缓未触发复议点」），在途 0，`stale_in_flight` 6 条、`legacy_in_flight` 2 条、`anomalies` 6 条，`parallel` 判定 = `undeclared`（在途批次 0，候选路径多为未声明）。
- 批次计划 v2 的批 A「盘点引擎与度量」：9 条 / 493 分，同波批 B 未开（零共用）。
- 本批承载 1 条 stale 重派：**F-95**（原承接 `2026.11.23-session-lifecycle-boundary` 载体已回收，change 未归档 → 按 `stale_in_flight` 建议 `redispatch`）。

## 人确认（门）

- 2026-12-05 会话确认：用户选定「盘点引擎与度量」（原话「切换到 worktree，我们来修复『盘点引擎与度量』」）。
- `feat_dir` 取计划既定名 `converge-inventory-engine`；批次日期 `2026.12.05`；承接迭代名 `2026.12.05-converge-inventory-engine`。

## 锁定（先锁定后建树）

| 编号 | 册 | change | 提交 | 触碰路径集（payload 留痕，初判） |
|---|---|---|---|---|
| F-187 | F | `fix-target-face-probe-path` | `f083105f` | `skills/_shared/worktree_inventory.py`（双根） |
| F-95 | F | `fix-worktree-session-attribution` | `964b3f17` | `worktree_inventory.py`、`dsh_sessions.py`（双根；dsh_sessions 为推定） |
| D-47 | D | `unify-andops-home-root` | `b6f59e0f` | `worktree_inventory.py`、`deploy/deploy.sh`、`norms/flow/AGENTS-deploy.md` |
| F-137 | F | `volume-runs-budget-trim` | `8a973c0b` | `raw-evidence-contract.md`、`norms/agents-defaults.yaml`、`scripts/volume_report.py` |
| D-46 | D | `derive-loop-ops-metrics` | `e1b13c63` | `worktree_inventory.py`、`iteration_metrics.py`、`scripts/ledger.py` |
| F-185 | F | `summarize-engine-output` | `5c2fbf13` | `worktree_inventory.py`、`scripts/ledger.py`、`scripts/volume_report.py` |
| D-44 | D | `derive-context-cost-ledger` | `d5ed49f3` | `iteration_metrics.py`（推定） |
| D-10 | D | `converge-audit-value-board` | `9d377264` | `aind-worktree-audit/SKILL.md`、`references/audit-standards.md`、`docs/architecture/lines/environment.md` |
| F-180 | F | `stale-sample-machine-capability` | `aeb6d38b` | `aind-machine-provision/`、`norms/flow/AGENTS-deploy.md` |

- 承接三段（9 条同值）：`承接: 2026.12.05-converge-inventory-engine/converge-inventory-engine/feature/converge-inventory-engine`；去向列另附 `；落地计划（原拟立）：<原去向正文>`（承接段之外为散文，`parse_carrier` 按 `；` 截断，不参与三段判定）。
- 触碰路径集口径：证据点名文件 + 仓内实名校正（`and-*` → `aind-*`）；技能文件按 `skills/` 与 `.dsh/skills/` 双根声明；**F-95 的 `dsh_sessions.py`、D-44 的 `iteration_metrics.py` 为推定**，`proposal.md` 的「触碰路径」小节定稿。
- 并行判定：`undeclared（在途批次 0；同波 B 批未开）`——本批与在途无可比对象，判定不阻断。

## 机械校验链

1. 建树前 `dispatch-verify`（master 自检 + 三名一致 + 9 条命中）：**ok**（`entry=master`）
2. 逐条 `append`：9 条全部 `status=appended`、`push=pushed`（每笔事件各自一笔独立提交，committer = ledger CLI）
3. `precommit`（投影对拍 + `check_issue_ledger` / `check_demand_backlog` 双绿）：**ok**
4. 建树后 `dispatch-verify --require-worktree`：**ok**
   - master 侧：`entry=master`，树已建且注册、分支已绑定
   - 树内：`entry=worktree`，`/openspec-propose` 前终态复核同样通过（双入口）

## 建树与迁入

- 建树：`git worktree add .agents/worktrees/converge-inventory-engine -b feature/converge-inventory-engine`，基点 `aeb6d38b`；`git worktree list` 见两棵（master + 本批）。
- 迁入：会话工作目录切至树内，`pwd` / `git branch --show-current` / `git rev-parse --show-toplevel` 三点一致（`feature/converge-inventory-engine`）。
- 终态 = **已派发并承接就绪**。

## 批内实施顺序建议

`F-187`（P0，先修点位）→ `D-47`（定根）→ `F-95`（归属判定）→ `F-185` → `F-137`（输出与体积）→ `D-46` → `D-44`（度量派生）→ `D-10`（看板）→ `F-180`（机器能力）。

理由：点位与默认根决定后续所有取数路径；归属判定依赖同一引擎函数；度量派生依赖引擎输出摘要（F-185）与体积口径（F-137）。

## 遗留 / 下一步

- 同波 **B 批**（会话生命周期与声明面，6 条）未开；D-19 / F-151 仍 stale，留待 B 批重派。
- 未入批 7 条处置见 `plan-v2.md` §五；F-121 / F-08 / F-09 待 `aind-workitem-close`。
- 下一跳：`/openspec-propose` 立本批 change（迭代页脚 `**change 清单**` 声明上述 9 个 change），再 `/openspec-apply-change` 按上列顺序实施。

**落点**：本报告为 master 侧分析产物（`dev-notes/analysis/20261205-dispatch-converge-inventory-engine/report.md`）；feature 侧产物从 propose 起产生。
