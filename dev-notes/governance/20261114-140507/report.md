# 集成收口报告 20261114-140507

- 时间：2026-11-14 14:05:07
- 应用：andops
- 执行入口：D:\code\andops（M，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md 3.0

## 要点（先看这里）

- 本轮合并：2 个分支（feature/retire-fallback-evidence-face、feature/add-dsh-state-reader，归档 2 个 change）；未合并：0 个
- 归档：2 个 change；收口提交 / 发布：T1 已提交并推送 origin/master
- 需要你处理 / 异常：目标机 retire 工作树含未跟踪证据、`git worktree remove` 被拒（F-38 复发，交 and-feature-discard 乙档）；两个本地 DSH 工作树与本地分支随宿主持久记录生命周期（交 discard 对账）；e2e 待 T2
- master 集成验证：见 §master 集成验证结果（T1 记 `未执行(待 T2)`，T2 填实）
- T2 补充：unit/andops 434/434、unit/cli 115/117（2 skipped、0 failed）、systest 29/29 全 pass（同指纹 ccef5eef）；static rc=0；e2e 未执行(记账 F-46)

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/retire-fallback-evidence-face | 2026.11.14-retire-fallback-evidence-face | retire-fallback-evidence-face | unit=needed / systest=needed / e2e=needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons=[]；assess disposition=allow） | 已合并(--no-ff, 332d06a0，形态 ok) | 成功（随 T1 推送） |
| feature/add-dsh-state-reader | 2026.11.14-add-dsh-state-reader | add-dsh-state-reader | unit=needed / systest=needed / e2e=not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons=[]；assess disposition=allow） | 已合并(--no-ff, a0221c61，形态 ok) | 成功（随 T1 推送） |

- 门禁判据：迭代解析 + 计划表态（`test-plan.md` 的 ` ```test-stances ` 段）+ 三件套齐备与互引（`docs_triad`）+ 迭代 ↔ change 双向一致（`iteration_binding`）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定（`and-feature-assess`）。
- 判定材料：`--dir` 分别指向两个 feature worktree，`--branch` / `--change` 显式；`per_layer` retire = unit/systest/e2e 全 pass，add-dsh = unit/systest pass / e2e skipped；`per_check` 两者 shell-syntax 均 pass；`evidence_source` 全部指向各自迭代内 `test-reports/latest/**`（retire 四层同指纹 50a4053a；add-dsh 三层同指纹 fe357a8c）。
- `task_completeness`：retire 18/18、add-dsh 26/26，无 apply 未完成项（归档组任务以 `openspec archive` 通过即达成）。
- `machine_pinning` 转录（advisory，[禁止] 据此阻断；判据 AGENTS-deploy.md §九 三态口径）：retire `items=2`（`dated` 0 条，`exempted_changes=[]`，均为命名 / 史实叙述，语义判定 `warning`）；add-dsh `items=0`（`exempted_changes=[]`）。
- `notes`：retire 的 `iteration_binding` 含旧格式迭代 `2026.11.08-rebind-andops-machine-101-temp`（清单缺失，按记账处理，不阻断）。
- 合并形态：precheck 两分支均 `pending`（before f08a90cf / 332d06a0），postmerge 均 `ok`；合并无冲突（预演 `merge-tree` rc=0）。
- 远端：合并后已删除本次两个远端 feature 分支（尖端 SHA 记入「异常」；远端删除不可回滚）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.14-retire-fallback-evidence-face | 全覆盖（R-1/R-2/R-3 → D1-D4 → unit/systest/e2e 通过标准） | 对齐 | 需求项逐条落到技术决策与三层通过标准；plan 三层全 needed 且证据全兑现；证据形状与声明一致 |
| 2026.11.14-add-dsh-state-reader | 全覆盖（R-1..R-9 → D1-D9 → unit/systest 通过标准，e2e 豁免理由） | 对齐 | 需求项逐条落到技术决策与通过标准；e2e `not_needed` 理由（不新增部署对象 / 不改入口动词）与变更面一致 |

- 机械齐备（`docs_triad` 全 `ok`）通过后由 AI 逐迭代判定；准入时刻文档树与准出时刻一致（两分支自准出后仅有文档 / 证据提交，代码指纹未变）。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| retire-fallback-evidence-face | 过（unit/systest/e2e needed） | 已归档（archive/2026-11-14-retire-fallback-evidence-face） | 不适用（`skip_specs: true`，本仓不设 specs） | 是（T1 结构提交 110e280c） |
| add-dsh-state-reader | 过（unit/systest needed；e2e 豁免） | 已归档（archive/2026-11-14-add-dsh-state-reader） | 不适用（`skip_specs: true`） | 是（T1 结构提交 110e280c） |

- 归档资格在合并后复判：两分支尖端均 `already_merged`（332d06a0 / a0221c61 各为其合并提交），change 任务 18/18、26/26；`openspec archive -y` 通过即达成归档组任务。
- `openspec list --json` 归档后为空；`archive/` 两副本 `tasks.md` 勾选计数 18/26，源目录已移除（无源目录 / 归档副本双份残留）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: retire-fallback-evidence-face + add-dsh-state-reader 收口（归档 2 change）` | 成功 | T1 结构提交（110e280c）：归档 2 change；合并提交 332d06a0 / a0221c61 已在链上 |
| M | `docs(admit): 集成收口报告骨架 20261114-140507` | 成功 | T1 骨架提交：本报告随此提交入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261114-140507（unit/static/systest 全绿 ccef5eef；e2e 记账 F-46）` | 成功 | T2 证据提交：evidence/ 回传入库 + §九 填空 + 要点追加行 |
| M | `docs(ledger): 关闭 F-22 / F-04 / F-32 并补 F-38 复发证据（20261114-140507）` | 成功 | T2 台账提交：三项随本批 change 交付关闭；F-38 补记本轮复发 |

- 收口判定：提交仅限本次运行产物（归档产物 + 报告骨架 + T2 证据 + 台账更新）；HEAD 领先 `origin/master` → 发布；两者解耦，in-progress change 不门控。
- 台账：本批交付关闭 F-22（dsh 读面交付）/ F-04（回落收容退役）/ F-32（runs 闭集），移入索引并写依据与日期；F-38 补记本轮复发证据；F-46（e2e）/ F-43（T2 共享树）/ F-26（CRLF）维持既有状态。
- 未纳入本次提交：`norms/business/.andops-norms.json`（CLI 生成物，owner=andops-cli，非本次运行产物）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check --json` overall=pass；隔离 detached worktree `master-t2-20261114-140507` @ 89ca7d3c（origin/master）供给；`build` 零清单幂等成功 + `up` 幂等建 ns `andops-master`；收尾经入口 `recycle --env test --branch master`（已回收=1）并移除隔离 worktree |
| unit | 已执行 | unit/andops 434/434 pass + unit/cli 115/117（2 skipped、0 failed）pass；static `shell-syntax` rc=0；指纹 `ccef5eef` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass；指纹 `ccef5eef` |
| e2e | 未执行(记账) | F-46 未修（显式 `EV_ROOT` 下 entry-contract 步必挂起，前两轮实测 >50 分钟），按既有裁定不重蹈；最终树无 e2e 证据，不阻断收口 |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑（见 `integration-standards.md` §九）；失败不阻断收口，仅出报告驱动新迭代。
- T2 经隔离 detached worktree（`master-t2-20261114-140507`）对 `origin/master` 取证，显式 `EV_ROOT` / `EV_LATEST=.` 固定本轮档案袋（F-27 一轮一目录）；隔离载体同时回避目标机共享 master 工作树与并行会话的 F-43 干扰。
- 证据落 `dev-notes/governance/20261114-140507/evidence/`：`unit/andops`、`unit/cli`、`systest/andops`、`checks/shell-syntax.json`，`runs/` 原始留档（junit.xml / rc.txt / suites.rc / summary.json）已回传入库；入口暴露 `warm` 为否，预热记「不适用」。

## 未合并（原因）

（本轮范围 only = 上述两个会话对象，二者均合并；无未合并对象。）

## 内容面审计

两迭代页脚 `**内容面**` 均为 `code`，无 article / norm / design 审计路由义务，不适用（不填表）。

## 异常

| 停止点 | 原因 |
|--------|------|
| 目标机工作树回收（retire） | `git -C ~/.andops/repos/andops.git worktree remove .../feature/retire-fallback-evidence-face` 退出 128（contains modified or untracked files：`test-reports/latest/`、`test-reports/runs/` 未跟踪）；[禁止] `--force`，未收敛项交 `and-feature-discard` 乙档（F-38 复发） |
| 本地工作树与分支（两对象） | 两分支仍被 DSH 会话工作树 checkout（`retire-fallback-evidence-face` ← 会话 b9b2645b…；`add-dsh-state-reader` ← 会话 37d50d06…）；宿主记录生命周期归宿主，`git branch -d` 前置（去除 checkout）不满足 → 交 `and-feature-discard` 对账；另两分支 upstream 已随远端删除显示 `gone`，删除前须 `git branch --unset-upstream` |
| 远端分支删除 | 不可回滚动作已完成：`feature/retire-fallback-evidence-face` @ 29302f48、`feature/add-dsh-state-reader` @ 9b2efebe；尖端 SHA 为唯一还原线索 |
| 集成验证 e2e | F-46 未修（显式 `EV_ROOT` 下 entry-contract 步继承环境值致挂起），按既有裁定不重蹈；e2e 证据记 `not_executed`（记账），去向既有台账 F-46（P1 待修） |
| 工具产物 | `norms/business/.andops-norms.json` 为 CLI 生成物（untracked），非本次运行产物，未纳入提交 |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
