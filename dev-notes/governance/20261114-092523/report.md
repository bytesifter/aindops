# 集成收口报告 20261114-092523

- 时间：2026-11-14 09:25:23
- 应用：andops
- 执行入口：M（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md 3.0

## 要点（先看这里）

- 本轮合并：1 个分支（feature/machine-pinning-guard，承载 add-machine-pinning-guard + align-machine-active-format）；未合并：0 个（本轮范围）
- 归档：2 个 change；收口提交 / 发布：已提交并推送（acfef2ef + T2 证据提交）
- master 集成验证：unit / systest 全绿（指纹 3c1fbfe2）；e2e 记账跳过（F-46 已登记）
- 需要你处理 / 异常：目标机工作树回收被未跟踪 runs/ 挡（交 and-feature-discard 乙档）；本地 DSH worktree 与本地分支随会话生命周期（交 discard 对账）；两个 CLI 生成物未纳入收口提交（owner=andops-cli）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/machine-pinning-guard | 2026.11.13-machine-pinning-guard | add-machine-pinning-guard + align-machine-active-format | unit=needed / systest=needed / e2e=not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons 空；评估器 disposition=allow） | 已合并(--no-ff, fc618ab5，形态 ok) | 成功（随 T1 收口推送） |

- 门禁判定于目标机 feature worktree（`~/.andops/worktrees/andops/feature/machine-pinning-guard`，HEAD=4491877，树指纹 `c3db35a9` 与全部证据同源）执行：per_layer unit=pass / systest=pass / e2e=skipped，per_check shell-syntax=pass；`task_completeness` 两 change 均 complete（6/6、4/4）。
- `machine_pinning` 转录（advisory，判据 AGENTS-deploy.md §九 三态口径）：items=0；exempted_changes=[add-machine-pinning-guard, align-machine-active-format]（change 名含 machine——指针主题豁免）；本轮两 change 工件机器取值表述按三态口径产出（未来动作写机制、历史事实带日期），语义判定无违规。
- 重验背景（前轮 admit 20261113-233740 判「未合并」的闭合）：F-27 指纹算法变更致旧证据（ce391d78）失效，qualify 重验环合并 master 后重收证据（c3db35a9）并更新报告（qualify-report.md 重验轮小节），本轮门禁对账通过。
- `worktree_merge_form.py`：precheck=pending（before=8082ea3f，feature=f0a24373）；postmerge=ok（merge_sha=fc618ab5）。合并无冲突。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-machine-pinning-guard | 全覆盖：R-1 → D1-D4 → unit 通过标准（merge_check machine_pinning 用例 + assess 映射单测）与随包标准落点；R-2 → D5 → unit 通过标准（machine_pointer 格式用例）+ 双现场回归 | 对齐 | 准入时刻重判：两 change 同迭代清单承载；R 项与技术决策逐条对应，needed 层（unit/systest）通过标准先于执行锁定且实测全绿；R-1 的 myagent 真实文本夹具双向验证（design D5）留痕于 change 验证文件 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-machine-pinning-guard | 过（unit/systest needed；e2e 豁免） | 已归档（archive/2026-11-14-add-machine-pinning-guard） | 不适用（skip_specs: true，本仓无 specs） | 是（T1 结构提交） |
| align-machine-active-format | 过（随同分支同树；证据同指纹） | 已归档（archive/2026-11-14-align-machine-active-format） | 不适用（skip_specs: true） | 是（T1 结构提交） |

- 归档资格在合并后复判：feature 尖端 f0a24373 历史形态判定 `already_merged`（merge_sha=fc618ab5）；两 change 任务 complete（6/6、4/4）；`openspec archive -y` 通过即达成归档组任务。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: machine-pinning-guard 收口（machine_pinning advisory + 机器指针格式，归档 2 change）` | 成功 | T1 结构提交：合并 fc618ab5 + 归档产物随此入库（**acfef2ef**——归档产物与报告骨架并作一段，见更正节） |
| M | `docs(admit): 集成收口报告骨架 20261114-092523` | 未执行（并入上一提交） | 见 T2 更正节；T2 证据提交：evidence/ 回传 + 本节填空 |

- 收口判定：提交仅限本次运行产物（归档产物 + 报告骨架）；HEAD 领先 origin/master → 发布；两者解耦。
- 未纳入本次提交：`.dsh/.andops-manifest.json` 与 `norms/business/.andops-norms.json`（CLI 生成物，owner=andops-cli，非本次运行产物，记「异常」备查）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 幂等成功（零镜像清单）+ `up` 建 ns `andops-master`；T2 使用隔离 detached worktree `master-t2-20261114-092523`（F-38 回避） |
| unit | 已执行 | unit/andops 424/424 pass + unit/cli 115/117（2 skipped、0 failed）pass；指纹 `3c1fbfe2` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass；指纹 `3c1fbfe2` |
| e2e | 未执行(记账) | F-46 已登记未修（contract 步继承显式 EV_ROOT 致挂起，前轮实测挂起 >50 分钟）——本轮不重蹈，e2e 留待 F-46 修复后的迭代；最终树无 e2e 证据 |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行（integration-standards.md §九）；e2e 中止属既有已知缺陷记账，不阻断收口。
- 证据档案袋：`dev-notes/governance/20261114-092523/evidence/`（unit / systest / runs 原始件回传入库，T2 证据提交）；采集经显式 `EV_ROOT` / `EV_LATEST=.`（F-27 一轮一目录语义）。

## 未合并（原因）

（本轮范围 only=feature/machine-pinning-guard，无未合并对象。另一在途未合并分支 feature/retire-fallback-evidence-face 归其会话轮次，不在本轮处理范围。）

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-machine-pinning-guard | mixed（norm + code） | and-norm-audit | 通过（确定性 errors=0/findings=0；八维度语义逐项通过；准入时刻复核 norms 文件未变——树指纹同源，判据可沿用） | dev-notes/feature/2026.11.13-machine-pinning-guard/test-reports/qualify-report.md「内容面审计」小节 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 目标机工作树回收 | `git worktree remove` 被拒（RC=128，contains modified or untracked files——`test-reports/runs/` 原始件未入库）；按红线[禁止] `--force`，未收敛项交 `and-feature-discard` 乙档兜底（对象：`~/.andops/worktrees/andops/feature/machine-pinning-guard`） |
| 本地工作树与分支 | 分支 feature/machine-pinning-guard 仍被本会话 worktree（DSH 载体）checkout——载体生命周期归宿主（DSH）；`git branch -d` 前置（去除 checkout）不满足，交 `and-feature-discard` 对账（尖端 SHA f0a24373 已随合并入库） |
| 收口提交范围 | `.dsh/.andops-manifest.json` 与 `norms/business/.andops-norms.json` 为 CLI 生成物（owner=andops-cli，既有工作区改动 / untracked 空锁），非本次运行产物，未纳入提交 |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
