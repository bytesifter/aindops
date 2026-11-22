# 集成收口报告 20261122-142531

- 时间：2026-11-22 14:25:31
- 应用：andops
- 执行入口：M（master worktree，checkout 在 master）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：unit-only（宽松档，调用方显式指定；本轮调用方 = 用户指令「采用宽松模式，把 session-9b72451e 合并过来」，作用范围 = 点名该会话所属分支 `feature/skill-evidence-engine`）
- 集成标准版本：references/integration-standards.md 3.1
- entry_fingerprint：worktree = `D:\code\andops`；branch = master（HEAD `666fa5fe`，入口时刻）；host = LAPTOP-54A5IK37；session = N/A（dsh 未注入会话标识）。G1 机械面：`git worktree list` / `branch --show-current` 事实核验 checkout=master（退出 0）。

## 要点（先看这里）

- 本轮合并：1 个分支（skill-evidence-engine，承载 5 个 change：make-fingerprint-scheme-comparable / closeout-evidence-chain / ledger-write-chain / make-copy-sync-visible / fix-completeness-named-phantom）；未合并：0 个
- 归档：5 个 change（均 `skip_specs`）；收口提交 / 发布：已提交 / 已推送
- 需要你处理 / 异常：宽松档 + 人工豁免已按你的指令落痕（systest / e2e 证据义务人工豁免；T2 仅 unit）；合并冲突 `docs/reference/skill-map.md:157` 按你的裁定保留 master 措辞；无停止级异常

> T2 追加注记（2026-11-22 14:32）：集成验证已按档位跑完——`check` pass、unit 双单位全绿（669/669 + 115/2skip，指纹 `2ae38bd1` / 同口径 `b04fd26ff859`）、static rc=0；systest / e2e 按 `unit-only` 档记 `not_executed`。证据 13 件逐件 sha256 回传，T2 隔离树与 `andops-master` ns 已回收；台账承接 12 条关闭结果见「台账关闭归口（T2 段）」。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/skill-evidence-engine | 2026.11.22-skill-evidence-engine | make-fingerprint-scheme-comparable, closeout-evidence-chain, ledger-write-chain, make-copy-sync-visible, fix-completeness-named-phantom | needed: unit；not_needed: systest / e2e（systest 理由与声明面不符 → 人工豁免，见下） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`，放宽档 + 人工豁免） | 已合并(--no-ff, `5ec761554d3601e18e1bf86d8407805bc6482f26`，形态 ok) | 成功 |

- 门禁读面：`--dir` 显式指向 feature worktree，`--branch` / `--iteration` 显式给定；引擎档名 `smoke`（= 集成标准的 `unit-only` 放宽档，引擎 argparse 取值 `delivery / smoke / removal`）。
- 引擎判定：`allowed=true`、`reasons=[]`、`notes=[]`；`docs_triad` 全 ok；`iteration_binding` ok（携带集 5 change 与迭代清单双向一致，orphans / undeclared 均空）；G3：unit=pass（669/669、115 passed + 2 skipped，指纹 `4115d07` / scheme `b04fd26ff859`）、systest=skipped、e2e=skipped；静态 `shell-syntax`=pass（同指纹同口径）。任务完整性报数（逐 change `--completeness-only`）：20/20、17/17、15/15、7/7、8/8，`incomplete` 全 0。
- **门禁前置的机械更正（声明分隔符）**：迭代 README 页脚 `**change 清单**` 用顿号 `、` 分隔（`dev-notes/feature/2026.11.22-skill-evidence-engine/README.md:10`）。**根因 = 判定器版本不对称**：分支内已修引擎分隔符容错（提交 `07433c03`，`skills/_shared/worktree_merge_check.py:182/209` 扩为 `[,，、]`），但本轮门禁在 **master worktree** 上执行、加载的是 master 侧**旧解析器**（只认 `[,，]`），整行被解析成 1 个条目 → 上一轮判「孤儿 + 声明未做」而阻断。本轮在 feature worktree 工作树把分隔符改为 `，`（**未提交于分支**，故判定树指纹仍为分支尖端 `4115d07` 的树），以旧解析器可解析形态复核通过；该更正随本轮收口提交在 master 侧入库（合并后新引擎两形态皆可，保留逗号版以统一写法）。根因与缺口登记为 F-150（缺回归用例 / 缺准出侧分隔符校验）。属**声明面机械更正**，不改变携带集与清偿内容。
- 语义面（`and-feature-assess` 机械映射 + `gate-rubric.md` §三）：`triad_chain` pass（R-1…R-7 → D1–D8 → unit 通过标准）；`evidence_shape` pass（四件证据同指纹同口径、carrier=shared-runner 与声明一致、计数自洽、bootstrap 判定件在册）；`task_judgment` pass（5 change 全 complete）；`content_face` pass（内容面 = `code`，无独立审计面，按 gate-rubric §三 code 行口径记不适用）；`waiver` **needs_human**；`machine_pinning_judgment` warning ×3（dated=false 的指令式机器取值表述，advisory）。评估器 `recommended_disposition=needs_human`。
- **流程决定（安全红线 + 人工授权）**：`allowed=true`。理由 = 机械面全绿（唯一阻断项为本轮已更正的声明分隔符）+ 调用方对本轮 T1 证据义务的**人工豁免授权**（见下）；评估器 disposition=needs_human 已如实记录，不因授权改写。
- **T1 证据义务人工豁免（独立人工确认）**：层 systest / e2e；理由 = 该迭代 test-plan 的 `not_needed` 理由文本与声明面不符（写「test_units 未声明 systest 层」，实际 `deploy/project.yaml:29-36` 为 andops 声明 unit+systest），且计划 `:13` 自称「三层建议全 needed」与表态段矛盾；但实质对象 = 本轮 `deploy/deploy.sh` 改动**仅新增证据元数据字段 `fingerprint_scheme`**（+`fp_scheme()` 计算），不改入口动词链与运行时行为，systest / e2e 无新增可断言对象；确认人 = 用户（本轮指令「采用宽松模式」）；时间 = 2026-11-22 14:17。该豁免**只覆盖 T1/G3 证据义务**，不豁免安全红线，也不改写 T2 覆盖（T2 按 `unit-only` 档只跑 unit）。
- **bootstrap（gate-changing change 通道，`gate-rubric.md` §五）**：三项均已落——① 按分支口径判一次：`dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/bootstrap-judgement.json`（`bootstrap=true`、分支口径 fp `1138a0f6`、当时 master 口径 fp `9c0ef4b5`、scheme `b04fd26ff859`、touched_rule_files 4 件）；② 双指纹留痕：同上件 + 本报告本节；③ **合并后 master 侧复核**：合并树以新模式引擎现算 → `code_fingerprint=90c7443c023220d842ab79535f660720fb7a9b5b840efb11d4d2153b0e3f7eff`、`fingerprint_scheme=b04fd26ff859`（**口径未变** → 自指解除；master 侧新证据由 T2 产出）。bootstrap 未当层证据豁免使用。
- machine_pinning 摘要（advisory，不进「未合并（原因）」）：`items=3`、均 `dated=false`（closeout-evidence-chain `proposal.md:8` / `:9`、make-fingerprint-scheme-comparable `design.md:83`）、`exempted_changes=[]`；语义判定 warning（提示改写为机制表述），不入阻断。
- 引擎 stderr 非阻断提示：`[declaration-root] 未读到 norms\agents-defaults.yaml，回落内置兜底清单`——master 树该文件存在（`Test-Path` True），判定取值与 `deploy/project.yaml` 一致，未影响判定。
- **合并冲突与解法（语义冲突交人）**：`git merge-tree` 预判 `docs/reference/skill-map.md:157` 同行异措辞（master「检查器（机器读面 + 人读面，双文件实现）」vs 分支「检查器（机器读面 + 人读面（双文件实现））」）。经调用方裁定**保留 master 措辞**，以 `-X ours` 解冲突（仅该冲突面受影响，其余 hunk 正常合并）；合并后该行经核对 = master 版。
- **合并前 git 障碍（记账）**：合并首跑因陈旧 `index.lock`（mtime 14:17:41、无任何 git 进程持有）失败；核实无持有者后移除陈旧锁，并把工作区两件工具生成 JSON 的 EOL 归一改动 `git checkout --` 复原（内容零差异），随后合并成功。无 git 写失败遗留。
- 合并形态：合并前 `worktree_merge_form.py --feature 4897d88a` → `verdict=pending`（退出 0）；`merge --no-ff` rc=0；合并后 `--before 666fa5fe` 复核 → `verdict=ok`、merge_sha=`5ec76155`。合并仅本地，发布统一在收口末步。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.22-skill-evidence-engine | 全覆盖 | 对齐 | `requirements.md:8-14` R-1…R-7 → `design.md:15-24` D1–D8 → `test-plan.md:8-13,32` 通过标准（pytest 全绿 + 契约测试）；needed 层（unit）证据兑现（669/669 + 115/2skip） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| make-fingerprint-scheme-comparable | 过（unit needed 有证据） | 已归档（`changes/archive/2026-11-22-make-fingerprint-scheme-comparable`） | 不适用（`skip_specs`） | 是 |
| closeout-evidence-chain | 过（同上） | 已归档（`2026-11-22-closeout-evidence-chain`；首跑因 proposal Why 段超 1000 字符校验警告中断，重跑通过） | 不适用（`skip_specs`） | 是 |
| ledger-write-chain | 过（同上） | 已归档（`2026-11-22-ledger-write-chain`） | 不适用（`skip_specs`） | 是 |
| make-copy-sync-visible | 过（同上） | 已归档（`2026-11-22-make-copy-sync-visible`） | 不适用（`skip_specs`） | 是 |
| fix-completeness-named-phantom | 过（同上） | 已归档（`2026-11-22-fix-completeness-named-phantom`） | 不适用（`skip_specs`） | 是 |

- 归档资格【合并后复判】：5 change 均 `✓ Complete`、任务全勾；关联分支已并入 master（`merge_form --before` `ok`、merge_sha `5ec76155`）→ `openspec archive -y` 逐个 rc=0（内建 validate 作第二道防线）；`openspec list` 现为「No active changes found」。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: 批次 2026.11.22 skill-evidence-engine 五 change master 收口` | 成功 | T1 结构提交：5 change 归档移动 + 迭代 `README` 声明分隔符更正 + C 表 admit 建立 + 本报告骨架与 `attachments/drill_append.py` 随此提交入库（结构与骨架合并为一笔，按目录整体入 stage；提交仅限本次运行产物，未用 `git add -A`） |
| M | `docs(admit): 集成收口报告骨架 20261122-142531` | 不适用（同上笔已入库） | 计划中的独立骨架提交与结构提交同批入库，`git commit` 判「nothing to commit」；T2 只追加本报告 |

- 收口判定：提交仅限**本次运行产物**（归档移动 + 迭代 README 更正 + `lifecycle.json` + 报告目录与附件）；工作区无其他超出改动（合并前已把 EOL 噪声复原）。HEAD 领先 `origin/master` → 发布（`push origin master`），与提交解耦。
- 台账关闭归口：归档后按承接反查得 **12 行** `承接: 2026.11.22-skill-evidence-engine/...`（F 类），由 `ledger.py append` 逐条落 `close` 事件（committer = ledger CLI，独立提交并推送）；本轮 T2 段记录关闭编号与时刻。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(不适用) | 档位 `unit-only` 只选 unit 步；`build` / `up` 不属选中步骤集合（前置闭包按档位映射，`verification-pipeline.md` §五 档位映射见 `integration-standards.md` §十一） |
| unit | 已执行 | andops 669/669 pass；cli 115 passed / 2 skipped / 0 failed（carrier=shared-runner 与声明一致）；同指纹 `2ae38bd1`、同口径 `b04fd26ff859` |
| integration（系统内） | 未执行(不适用) | 档位 `unit-only`：systest 层未选，环境层证据记 `not_executed`（原因「profile unit-only」）；未以 feature 计划的 `not_needed` 充当 T2 覆盖 |
| e2e | 未执行(不适用) | 同上（档位 `unit-only`）；e2e 演练面另有既有 F-131 在册红，本轮不把已知红当结论 |

### T2 执行事实（追加，2026-11-22 14:32）

- 隔离树：`master-t2-20261122-142531` @ `origin/master` `2f07faac`（detached，不复用共享 master 树）。
- 序列按档位 `unit-only` 与 `verification-pipeline.md` 偏序：`check --json`（`{"overall":"pass"}`）→ `test --layer unit --async`（andops / cli 两句柄）→ `wait --job` → `test --collect` → `test --layer static --async`（shell-syntax）→ `wait` → `collect`。`build` / `up` / `systest` / `e2e` 按档位不选（`not_executed`，原因「profile unit-only」）。判定只读 `summary.json`。
- 一轮一个证据目录：全部入口调用经同一显式 `EV_ROOT=/root/.andops/worktrees/andops/master-t2-20261122-142531/dev-notes/governance/20261122-142531/evidence` + `EV_LATEST=.`；unit ×2 + static 三件证据指纹同为 `2ae38bd19d9d23f9dc3dcdf83e2552a9df92362dc93131aa659e0ecff8e8532c`、口径同为 `b04fd26ff859`（= `2f07faac` 树）。
- 收证回传：`evidence/` 原始件 **13 件**（runs 8 + 层与检查 5）回传入库，文件集合与逐件 sha256 与目标机双对账相等（13/13）；`.handle` 认领件不入库；回传后目标机隔离树 `git status --porcelain -uall` = 0。
- T2 隔离树回收：`git restore` 两件工具生成构建产物（`cli/dist/commands.js` / `cli/dist/opencode.js`，判据② 生成物例外）+ 白名单 `git clean -fd -- dev-notes/governance/20261122-142531/evidence` → `worktree remove` rc=0（无 `--force`），注册消失 + 目录不存在；`andops-master` ns 经入口 `recycle --env test --branch master` 已回收=1、kubectl 复核 NotFound；ns 内 Job 收证即清（复核无残留 Job）。
- 执行偏差记账（非阻断）：本轮 T2 中一次**误发的重复 unit 提交**（同一句柄第二次 `--async`）被入口「Job 不可复用（终态未收证）」拒绝，未产生第二个 Job，也未污染证据；已核 ns 内无残留 Job 与重复证据。

### 台账关闭归口（T2 段）

> 归档后按承接反查（`承接:` 迭代段 = `2026.11.22-skill-evidence-engine`）得 12 行 F 类；逐条经 `ledger.py append` 落 `close` 事件（committer = ledger CLI，独立提交并推送），[禁止] 直接编辑投影 md。

| 项 | 结果 |
|----|------|
| 关闭依据 | change 名（5 个已归档 change）+ merge `5ec76155` + 归档路径 + 关闭日 `2026-11-22` |
| 关闭清单 | F-66 / F-67 / F-81 / F-92 / F-98 / F-101 / F-105 / F-109 / F-120 / F-133 / F-139 / F-143（12 条，全部移入「已关闭（索引）」段） |
| 新登记（实施发现） | F-149（test-plan 表态理由与声明面不符）、F-150（change 清单分隔符容错 / 缺回归与校验） |
| 提交 / 推送 | 15 笔 ledger CLI 独立提交（12 `close` + `register F-149` / `register F-150` + `update F-150`），`2f07faac..095f1c49` 三次推送成功；`origin/master..master=0` |
| precommit | close 批 `ok=true`；register 后首轮红（F-150 证据格含竖线致开放表列数 11≠9）→ 经引擎 `update F-150` 事件修正（未手改投影）→ 终检 `ok=true`，两 checker rc=0 |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行；失败**不阻断收口**。
- 计划表态的 `systest/e2e not_needed` 只豁免证据义务（T1 / G3），**不继承**到 T2 覆盖；本轮 T2 的层覆盖由**调用方显式档位** `unit-only` 决定（见下「T2 豁免」）。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| systest | 调用方指定档位 `unit-only`（宽松档）：本轮改动为门禁 / 证据 / 台账 / 副本工具面，systest 层无新增可断言对象 | 用户（本轮指令） | 2026-11-22 14:17 |
| e2e | 同上（档位 `unit-only`）；e2e 演练面既有 F-131 在册红（entry-contract 组 (17)），不应把已知红当本轮结论 | 用户（本轮指令） | 2026-11-22 14:17 |

### T2 证据门禁

> T2 证据入库前复跑门禁；未落行即视为「未复跑、证据不得入库」。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`；复跑时刻 2026-11-22 14:32 与 14:38（后者在台账关闭提交之后复核；仓库根，无参） |
| `check_norms.py` | rc=0 | 复跑形态 `python skills/_shared/tests/check_norms.py .` → errors=0 / warnings=0；复跑时刻 2026-11-22 14:32 与 14:38（F-63 在册：`check_norms.py norms` 形态参数错位，以规范体系根 `.` 为准） |

## 生命周期对象清单

> C 表（唯一运行清单，权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：源 `dev-notes/feature/2026.11.22-skill-evidence-engine/lifecycle.json`（本轮新建：qualify 未产 C 表，admit 一次性建 23 行 + T2 段追加 4 行 = 27 行；`check_lifecycle_object_list.py` rc=0）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| source-1 | source | skills/_shared/{worktree_merge_check.py,worktree_branch_changes.py,references/*,templates/*,tests/*} + skills/_shared/scripts/ledger/* + deploy/deploy.sh + deploy/README.md + docs/reference/skill-map.md + 5 change 工件 | ephemeral | repo | admit | promoted | promote | - | 随 merge 5ec76155（--no-ff，形态 ok；冲突 skill-map.md:157 保留 master 措辞）入 master | - | - | - |
| commit-1 | commit | 4897d88a2aba1b9c52b68b6a8516c438590b85da | ephemeral | repo | admit | promoted | promote | - | 分支尖端 4897d88a 并入 master 5ec76155（两父 666fa5fe + 4897d88a） | - | - | - |
| feature-branch-1 | feature-branch | feature/skill-evidence-engine | ephemeral | repo | admit | reclaimed | reclaim | - | 本地 `--unset-upstream` → `branch -d`（was 4897d88a）；[禁止] -D / --force 全程未用 | - | - | - |
| remote-ref-1 | remote-ref | origin/feature/skill-evidence-engine | ephemeral | repo | admit | reclaimed | reclaim | - | `push origin --delete` rc=0；`ls-remote --heads` 复核空；尖端 4897d88a 留痕（远端删除不可回滚） | - | - | - |
| test-evidence-1 | test-evidence | dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/ | durable | repo | admit | promoted | promote | - | unit ×2 + static + runs 3 批，指纹 4115d07 / scheme b04fd26ff859；随 merge 入 master | - | - | - |
| report-1 | report | dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/qualify-report.md | durable | repo | admit | promoted | promote | - | 准出验证报告；随 merge 入 master | - | - | - |
| report-2 | report | dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/consistency-report.md | durable | repo | admit | promoted | promote | - | 一致性核对报告；随 merge 入 master | - | - | - |
| report-3 | report | dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/bootstrap-judgement.json | durable | repo | admit | promoted | promote | - | gate-changing bootstrap 判定件（双指纹留痕：分支口径 1138a0f6 / 当时 master 口径 9c0ef4b5，scheme b04fd26ff859）；随 merge 入 master | - | - | - |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.22-skill-evidence-engine/ | durable | repo | admit | promoted | promote | - | README（页脚 change 清单）/ requirements / design / test-plan；`change 清单` 分隔符于收口提交更正为逗号（原顿号门禁不可解析） | - | - | - |
| active-change-1 | active-change | make-fingerprint-scheme-comparable | ephemeral | repo | admit | archived | archive | - | openspec archive rc=0 → changes/archive/2026-11-22-make-fingerprint-scheme-comparable（skip_specs） | - | - | - |
| active-change-2 | active-change | closeout-evidence-chain | ephemeral | repo | admit | archived | archive | - | openspec archive rc=0 → changes/archive/2026-11-22-closeout-evidence-chain（skip_specs；首跑因 proposal Why 超长校验警告中断，重跑通过） | - | - | - |
| active-change-3 | active-change | ledger-write-chain | ephemeral | repo | admit | archived | archive | - | openspec archive rc=0 → changes/archive/2026-11-22-ledger-write-chain（skip_specs） | - | - | - |
| active-change-4 | active-change | make-copy-sync-visible | ephemeral | repo | admit | archived | archive | - | openspec archive rc=0 → changes/archive/2026-11-22-make-copy-sync-visible（skip_specs） | - | - | - |
| active-change-5 | active-change | fix-completeness-named-phantom | ephemeral | repo | admit | archived | archive | - | openspec archive rc=0 → changes/archive/2026-11-22-fix-completeness-named-phantom（skip_specs） | - | - | - |
| generated-file-1 | generated-file | .dsh/skills（本轮镜像副本） | ephemeral | repo | admit | kept | report | - | 副本同步面随分支提交入库（make-copy-sync-visible 已使镜像写入 git 侧可见；check_skill_copy_sync rc=0） | - | - | - |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/skill-evidence-engine | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 2：README 修改件与 master 同路径逐字节相等（same-path-equal，内容 = 收口提交的更正版）、`.agents/tmp/drill_append.py` blob 经 `dev-notes/governance/20261122-142531/attachments/` 入 master 树（blob-reachable）；忽略目录 __pycache__ / .pytest_cache（tracked=0）；`worktree remove` rc=0（无 --force） | - | - | - |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/skill-evidence-engine | ephemeral | machine | admit | reclaimed | reclaim | - | 通道 2：`git restore` 两件工具生成构建产物（cli/dist/commands.js、opencode.js，判据② 生成物例外）+ 忽略目录白名单（node_modules 248 件 / __pycache__ 86 件 / .pytest_cache 4 件，tracked=0）；`worktree remove` rc=0（无 --force）；注册消失 + 目录不存在 | - | - | - |
| k8s-ns-1 | k8s-ns | andops-feature-skill-evidence-engine | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 `recycle --env test --branch feature/skill-evidence-engine`：已回收=1；kubectl 复核 NotFound | - | - | - |
| image-tag-1 | image-tag | 无（零工作负载，空镜像清单） | ephemeral | machine | admit | not_applicable | - | - | 零工作负载项目无应用镜像；recycle 镜像候选为空集 | - | 零工作负载项目无应用镜像 | deploy/project.yaml 空镜像清单 |
| session-1 | session | session-9b72451e-fc18-40ba-adc3-2d3dc3a67824 | ephemeral | host | admit | archived | archive-session | - | `archive_session`（wait_cleanup_ms=30000）返回「已归档」；检出清理状态如实记录；list_sessions 复核 [已归档] | - | - | - |
| master-commit-1 | master-commit | 5ec761554d3601e18e1bf86d8407805bc6482f26 | durable | repo | admit | kept | promote | - | merge --no-ff：两父 666fa5fe + 4897d88a；`worktree_merge_form.py --before` verdict=ok；master 口径指纹 90c7443c / scheme b04fd26ff859（bootstrap 复核） | - | - | - |
| t2-worktree-1 | target-worktree | /root/.andops/worktrees/andops/master-t2-20261122-142531 | ephemeral | machine | admit | reclaimed | reclaim | - | T2 隔离 detached 树 @ origin/master 2f07faac；`git restore` 两件工具生成构建产物（判据② 生成物例外）+ 白名单 `git clean` 证据；`worktree remove` rc=0（无 --force）；注册消失 + 目录不存在 | - | - | - |
| k8s-ns-2 | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | T2 unit Job 执行域；收尾入口 `recycle --env test --branch master` 已回收=1，kubectl 复核 NotFound | - | - | - |
| job-t2-1 | job | andops-unit-andops-2ae38bd1 | ephemeral | machine | admit | reclaimed | collect | - | unit/andops pass（669/669，指纹 2ae38bd1）；收证后即删 Job | - | - | - |
| job-t2-2 | job | andops-unit-cli-2ae38bd1 | ephemeral | machine | admit | reclaimed | collect | - | unit/cli pass（115 + 2 skipped，指纹 2ae38bd1）；收证后即删 Job | - | - | - |
| job-t2-3 | job | andops-static-shell-syntax-2ae38bd1 | ephemeral | machine | admit | reclaimed | collect | - | static/shell-syntax rc=0（指纹 2ae38bd1）；收证后即删 Job | - | - | - |
| report-admit-1 | report | dev-notes/governance/20261122-142531/report.md | durable | repo | admit | created | report | - | 本报告（T1 骨架 + T2 追加） | - | - | - |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| - | - | - | - | - |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.22-skill-evidence-engine | code | 无（code 面无独立审计能力） | 不适用（无 audit 面，判据 gate-rubric §三 code 行） | - |

## 实施发现（带去向）

| 发现 | 来源 | 去向 |
|------|------|------|
| 迭代 test-plan 的 systest `not_needed` 理由与声明面事实不符（写「test_units 未声明 systest 层」），且与同文件 `:13`「三层建议全 needed」自相矛盾 | 本轮门禁语义复核（waiver gate） | 已登记 F-149（P2，待修）→ `align-test-plan-stance-with-declaration` |
| 门禁引擎 change 清单只认 `[,，]`，顿号分隔的声明被解析为单条目 → 门禁假阻断 | 上一轮阻断 + 本轮更正 | 已登记 F-150（P2，待修）→ `accept-ideographic-comma-in-change-list` |
| 合并冲突 `docs/reference/skill-map.md:157` 同行异措辞 | 本轮 merge-tree 预判 | 已由调用方裁定保留 master 措辞，本轮解决，无新缺口 |
| `openspec archive closeout-evidence-chain` 首跑因 proposal Why 段超 1000 字符校验警告中断（重跑通过） | 归档步 | 记账（归档内建 validate 的口径差异，非阻断）；随 F-150 一并复核是否需登记 |
| 合并非 git 障碍：陈旧 `index.lock`（无持有进程） | 合并步 | 已按「无持有者」判明后移除，记账于「合并门禁与合并」节尾说明 |

## 异常

| 停止点 | 原因 |
|--------|------|
| - | 无停止级异常（合并冲突已经人裁定解决；陈旧 lock 已核明并解除；无 git 写失败） |

## 图例

- 短把手：M = `D:\code\andops`（master worktree 完整路径）。

**最后更新**：2026-11-22
**版本**：1.1（T2 追加：集成验证四行填实 + T2 执行事实 + 台账关闭归口 + 证据门禁 + C 表 4 行；T1 判定未改写）
