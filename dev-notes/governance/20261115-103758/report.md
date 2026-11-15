# 集成收口报告 20261115-103758

- 时间：2026-11-15 10:37:58
- 应用：andops
- 执行入口：D:\code\andops（M，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md 3.0

## 要点（先看这里）

- 本轮合并：1 个分支（feature/add-requirement-harvest，归档 2 个 change）；未合并：0 个
- 归档：2 个 change；收口提交 / 发布：T1 结构提交与报告骨架已推送 origin/master
- 需要你处理 / 异常：本轮 test-plan 三层表态全 `not_needed`（有理由），G3 按等价捷径通过；master 集成验证待 T2（见 §master 集成验证结果）
- master 集成验证：四行记 `未执行(待 T2)`，T2 填实

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-requirement-harvest | 2026.11.15-add-requirement-harvest | add-requirement-harvest + add-requirement-harvest-iteration | unit=not_needed / systest=not_needed / e2e=not_needed（三者均有非空理由） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons=[]；per_layer 全 skipped（等价捷径）；per_check shell-syntax=pass；task_completeness 19/19 + 9/9） | 已合并（--no-ff，9deff090，形态 ok） | 成功（随 T1 推送） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 段）+ 三件套齐备与互引（`docs_triad`）+ 迭代 ↔ change 双向一致（`iteration_binding`：携带的两个 change 均被清单声明，无孤儿 / 未声明）+ G3 测试完整性，由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；`reverify=null`（无阻断项）。
- 证据寻址：`evidence_source` 为空（三层均 `not_needed`，无分层证据义务）；`per_check` `shell-syntax` = pass，证据 `latest/checks/shell-syntax.json` rc=0、指纹 `ea49d067`，与待合并树一致。
- `machine_pinning` 转录（advisory，[禁止] 据此阻断；判据 AGENTS-deploy.md §九 三态口径）：`items=0`（`dated` 0 条，`exempted_changes=[]`）。
- 纯文档豁免：未声明（`pure_doc.declared=null` / `review=not_declared`）；本轮按正常门禁全查（非纯文档：新增 skill 与 docs）。
- 合并形态：precheck `pending`（before e0303586 / feature e94f47ce），postmerge `ok`（merge_sha 9deff090）；合并无冲突（merge-base = master HEAD，分支已含主干全部提交）。
- `git merge` 结果：26 files changed，1323 insertions，3 deletions；合并提交 9deff090。
- 合并后回收（生命终点 6 件套，四态账）：远端分支 `feature/add-requirement-harvest` 已删除（尖端 SHA e94f47ce）；目标机无该分支工作树（qualify 未供给，`已不存在`）；无分支派生 ns（W6 无运行时，`已不存在`）；无测试 Job / pod；本地工作树 `git worktree remove` 已回收、本地分支 `branch -d` 成功（was e94f47ce，删除前摘除 gone 上游）；DSH 记录不含该目录。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.15-add-requirement-harvest | 全覆盖（R-1..R-5 → D1..D6 → static / 五轮样例通过标准；unit / systest / e2e 显式豁免附理由） | 对齐 | 每条需求有判据且落到技术决策；通过标准可执行（checker rc=0、样例报告留痕、diff 白名单）；三段豁免理由（无代码 / 无运行时对象 / 无目标环境路径）与变更面一致；准入时刻文档树与准出时刻一致 |

- 准入时刻重判在合并前完成（防准出后删文档窗口）；机械齐备（`docs_triad` 全 `ok`）为语义判定前提。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-requirement-harvest | 过（三层 not_needed，有理由；static pass） | 已归档（archive/2026-11-15-add-requirement-harvest） | 不适用（`skip_specs: true`，本仓不设 specs） | 是（T1 结构提交） |
| add-requirement-harvest-iteration | 过（同上） | 已归档（archive/2026-11-15-add-requirement-harvest-iteration） | 不适用（`skip_specs: true`） | 是（T1 结构提交） |

- 归档资格在合并后复判：关联分支已合并（merge_sha 9deff090）；两 change 任务 complete（19/19、9/9），归档组任务由 `openspec archive -y` 通过即达成。
- 归档前以 feature 尖端 SHA 跑 `worktree_merge_form.py`：`already_merged`（merge_sha 9deff090，形态 ok）后方归档；`openspec list` 归档后为空。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: add-requirement-harvest 收口（归档 2 change）` | 成功 | T1 结构提交：归档产物随此提交入库；合并提交 9deff090 已在链上 |
| M | `docs(admit): 集成收口报告骨架 20261115-103758` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只填空与追加 |

- 收口判定：提交仅限本次运行产物（归档产物 + 报告骨架）；HEAD 领先 `origin/master` → 发布；两者解耦。
- 未纳入本次提交：`norms/business/.andops-norms.json`（CLI 生成空锁，untracked，非本次运行产物，owner=andops-cli）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(待 T2) | 待 T2 |
| unit | 未执行(待 T2) | 待 T2 |
| integration（系统内） | 未执行(待 T2) | 待 T2 |
| e2e | 未执行(待 T2) | 待 T2 |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。
- 证据将落本轮档案袋 `dev-notes/governance/20261115-103758/evidence/`（显式 `EV_ROOT` / `EV_LATEST=.`，一轮一目录）。

## 未合并（原因）

（本轮 only 对象已合并；无未合并对象。）

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.15-add-requirement-harvest | norm | and-norm-audit | 通过（0 确证 / 0 待人工确认 / 0 未验证；准入时刻复跑 `check_norms.py`：errors 0 / warnings 0） | `dev-notes/feature/2026.11.15-add-requirement-harvest/test-reports/norm-audit.md` |

- 内容面取 `norm`——本轮交付是 skill 契约 / references / docs 投影，无代码；准入时刻复跑确定性检查与语义判定，结论与准出时刻一致。

## 异常

| 停止点 | 原因 |
|--------|------|
| 工具产物 | `norms/business/.andops-norms.json` 为 CLI 生成空锁（untracked），非本次运行产物，未纳入提交；owner=andops-cli |
| 文档事实 | 迭代 `test-plan.md` 页脚「分支：feature/w6-requirement-harvest」与实际分支 `feature/add-requirement-harvest` 不一致（迭代解析按 README `**分支**` 注记已通过）；事实留痕，不阻断，后续若复跑入口解析需留意 |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
