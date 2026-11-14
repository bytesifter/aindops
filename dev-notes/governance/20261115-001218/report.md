# 集成收口报告 20261115-001218

- 时间：2026-11-15 00:12:18
- 应用：andops
- 执行入口：D:\code\andops（M，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md 3.0

## 要点（先看这里）

- 本轮合并：1 个分支（feature/define-skill-classification，归档 2 个 change）；未合并：0 个
- 归档：2 个 change；收口提交 / 发布：T1 结构提交与报告骨架已推送 origin/master
- 需要你处理 / 异常：目标机 T2 隔离工作树含未跟踪证据、`git worktree remove` 被拒（F-38 复发，交 and-feature-discard 乙档）；e2e 未执行（F-46 未修，见 §异常）
- master 集成验证：unit / static / systest 全绿（同指纹 5557e889）；e2e 记 `not_executed`（F-46）
- T2 补充：unit/andops 438/438、unit/cli 115/117（2 skipped、0 failed）、systest/andops 29/29 全 pass；static `shell-syntax` rc=0

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/define-skill-classification | 2026.11.14-define-skill-classification | define-skill-classification + add-skill-classification-iteration | unit=needed / systest=not_needed / e2e=not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons=[]；per_layer unit=pass、systest/e2e=skipped；per_check shell-syntax=pass；task_completeness 25/25 + 14/14） | 已合并（--no-ff，03d0b8dd，形态 ok） | 成功（随 T1 推送） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 段）+ 三件套齐备与互引（`docs_triad`）+ 迭代 ↔ change 双向一致（`iteration_binding`：携带 two change 均被清单声明，无孤儿 / 未声明）+ G3 测试完整性，由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；`reverify=null`（无阻断项）。
- 证据寻址：`evidence_source` = `unit/andops` / `unit/cli` 均指向 `2026.11.14-define-skill-classification`；`summary.json` 指纹 `0cc20828`（andops 438/438 pass、cli 115/117 pass 2 skipped、shell-syntax rc=0），与待合并树一致；无证据过期。
- `machine_pinning` 转录（advisory，[禁止] 据此阻断；判据 AGENTS-deploy.md §九 三态口径）：`items=0`（`dated` 0 条，`exempted_changes=[]`）。
- 纯文档豁免：未声明（`pure_doc.declared=null` / `review=not_declared`），按非纯文档全查。
- 合并形态：precheck `pending`（before a99951fa / feature 60398c6d），postmerge `ok`（merge_sha 03d0b8dd）；合并无冲突。
- `git merge` 结果：40 files changed，1387 insertions，36 deletions；合并提交 03d0b8dd。
- 合并后回收（生命终点 6 件套，四态账）：远端分支 `feature/define-skill-classification` 已删除（尖端 SHA 60398c6d）；目标机 feature 工作树 `worktree remove` 已回收（注册移除 + 目录消失）；ns `andops-feature-define-skill-classification` 经入口 `recycle` 已回收=1；测试 Job / pod 随 `test --collect` 收证即清；本地工作树 `git worktree remove` 已回收（目录与注册均消失）、本地分支 `branch -d` 成功（was 60398c6d，删除前已摘除 gone 上游）；DSH 记录不含该目录。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.14-define-skill-classification | 全覆盖（R-1..R-4 → D1..D7 → unit / static 通过标准；systest / e2e 显式豁免附理由） | 对齐 | 每条需求有判据且落到技术决策；unit / static 通过标准可执行；两道豁免理由（无运行时行为 / 无入口路径变更）与变更面一致；准入时刻文档树与准出时刻一致（本轮合并后仅归档移动） |

- 准入时刻重判在合并前完成（防准出后删文档窗口）；机械齐备（`docs_triad` 全 `ok`）为语义判定前提。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| define-skill-classification | 过（unit needed；systest / e2e 豁免） | 已归档（archive/2026-11-15-define-skill-classification） | 不适用（`skip_specs: true`，本仓不设 specs） | 是（T1 结构提交） |
| add-skill-classification-iteration | 过（同上） | 已归档（archive/2026-11-15-add-skill-classification-iteration） | 不适用（`skip_specs: true`） | 是（T1 结构提交） |

- 归档资格在合并后复判：关联分支已合并（merge_sha 03d0b8dd）；两 change 任务 complete（25/25、14/14），归档组任务由 `openspec archive -y` 通过即达成。
- 归档前以 feature 尖端 SHA 跑 `worktree_merge_form.py`：`already_merged`（merge_sha 03d0b8dd，形态 ok）后方归档；`openspec list` 归档后为空。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: define-skill-classification 收口（归档 2 change）` | 成功 | T1 结构提交：归档产物随此提交入库；合并提交 03d0b8dd 已在链上 |
| M | `docs(admit): 集成收口报告骨架 20261115-001218` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261115-001218（unit/static/systest 全绿 5557e889；e2e 记账 F-46）` | 成功 | T2 证据提交：evidence/ 回传入库 + §九 填空 + 要点 / 异常追加 |

- 收口判定：提交仅限本次运行产物（归档产物 + 报告骨架）；HEAD 领先 `origin/master` → 发布；两者解耦。
- 未纳入本次提交：`norms/business/.andops-norms.json`（CLI 生成空锁，untracked，非本次运行产物，owner=andops-cli）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离 detached worktree `master-t2-20261115-001218` @ 0f1d60b4（origin/master）供给；`check --json` overall=pass；`build` 零清单幂等成功 + `up` 幂等建 ns `andops-master`；收尾经入口 `recycle --env test --branch master`（已回收=1） |
| unit | 已执行 | unit/andops 438/438 pass + unit/cli 115/117（2 skipped、0 failed）pass；static `shell-syntax` rc=0；指纹 `5557e889` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass；指纹 `5557e889` |
| e2e | 未执行(记账) | F-46 未修（显式 `EV_ROOT` 下 entry-contract 步继承环境值 → 挂起并覆盖同目录 unit 证据，上轮实测 >50 分钟），按既有裁定不重蹈；最终树无 e2e 证据，不阻断收口 |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。
- 证据落本轮档案袋 `dev-notes/governance/20261115-001218/evidence/`：`unit/andops`、`unit/cli`、`systest/andops`、`checks/shell-syntax.json`，`runs/` 原始留档（junit.xml / rc.txt / suites.rc / summary.json）已回传入库；入口未暴露 `warm`，预热记「不适用」。
- e2e 去向：台账 F-46（P1 待修，方向 `isolate-contract-ev-root`）；不属本轮交付范围，未在 T2 改代码。

## 未合并（原因）

（本轮 only 对象已合并；无未合并对象。）

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.14-define-skill-classification | norm | and-norm-audit | 通过（0 确证 / 1 待人工确认：`norms/AGENTS-skill.md` §七 与 `skills/_shared/references/mode-schema.md` §二 定义摘要重叠，语义·存疑，非阻断） | `dev-notes/feature/2026.11.14-define-skill-classification/test-reports/norm-audit.md`（准入时刻复跑 `check_norms.py`：errors 0 / warnings 0） |

- 内容面取 `norm`——本轮交付面是规范 / 契约，docs 是投影、checker 是执行面；准入时刻复跑确定性检查（`check_norms.py` 0 错误）与语义判定，结论与准出时刻一致。

## 异常

| 停止点 | 原因 |
|--------|------|
| 工具产物 | `norms/business/.andops-norms.json` 为 CLI 生成空锁（untracked），非本次运行产物，未纳入提交；owner=andops-cli |
| 目标机工作树回收（master-t2 隔离载体） | `git -C ~/.andops/repos/andops.git worktree remove .../master-t2-20261115-001218` 退出 128（contains modified or untracked files：`dev-notes/governance/20261115-001218/evidence/` 未跟踪）；[禁止] `--force`，未收敛项交 `and-feature-discard` 乙档（F-38 复发） |
| 远端分支删除 | 不可回滚动作已完成：`feature/define-skill-classification` @ 60398c6d；尖端 SHA 为唯一还原线索 |
| 集成验证 e2e | F-46 未修（显式 `EV_ROOT` 下 entry-contract 步继承环境值致挂起），按既有裁定不重蹈；e2e 证据记 `not_executed`，去向台账 F-46（P1 待修） |
| 实施发现 | 无新增；既有 F-40 Q1/Q3、F-37、F-46 去向不变（台账单写者维护） |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
