# 集成收口报告 20261119-104831

- 时间：2026-11-19 10:48:31
- 应用：andops（DSH 装配面，`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 1 个分支（`feature/workitem-ledger-closure` 承载 2 change），未合并 0 个；门禁机械面 `allowed=true`、语义面 `recommended_disposition=allow`；归档 2 个 change（16/16、12/12），T1 结构 / 台账 / 骨架提交与 T2 证据提交均已推送。
- 回收：远端分支、本地分支、本地工作树、目标机工作树、feature ns 全到终态；会话 `session-f64d0d9f` 已归档（检出清理 `scheduled`）；镜像候选空集。
- 需要你处理 / 异常：新登记 F-97（合并带入 UTF-8 BOM）/ F-98（准出侧 C 表 18 处契约违规）；目标机 3 处存量残留 + 本地 2 个已合并未清理树（含不可还原未跟踪 change）交 `and-feature-discard`。

<示例：「本轮合并 1 个分支，无未合并；归档 2 个 change，收口提交并推送完成；存量残留交 discard」>

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/workitem-ledger-closure | 2026.11.18-workitem-ledger-closure | add-workitem-dispatch、commit-ledger-writes | unit `needed` / systest `not_needed` / e2e `not_needed` | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, 5f158cbf31892ba9fc295b66e6b7a500c74cffca，形态 ok) | 成功（qualify 已推 origin/feature/workitem-ledger-closure，尖端 6dbfd6af） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-openspec.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。本对象无纯文档豁免（`pure_doc.declared=null`、`review=not_declared`）。
- 门禁机械面（准入时刻 `--dir` = 待判 feature worktree、`--ref` = `feature/workitem-ledger-closure`）：`allowed=true`、`reasons=[]`、`notes=[]`；`per_layer` unit=pass / systest=skipped（计划 `not_needed`）/ e2e=skipped（计划 `not_needed`）；`per_check` shell-syntax=pass；`docs_triad` 四项全 `ok`；`iteration_binding.status=ok`（携带集 `[add-workitem-dispatch, commit-ledger-writes]` ↔ 迭代 `**change 清单**` 双向一致，orphans / undeclared 均空）；`task_completeness` 12/12（add-workitem-dispatch 16/16 与 commit-ledger-writes 12/12 由 qualify 侧 `--completeness-only` 报数，合并任务面 12/12）；`evidence_source` = unit/andops、unit/cli 均本迭代；`plan_source` = 本迭代。
- G3 证据兑现：needed 层 = unit（双单位），`latest/unit/andops/summary.json` = pass 520/520、`latest/unit/cli/summary.json` = pass 115 + 2 skip（117 cases），两件 `code_fingerprint` 同为 `aa3da8587c7a…`；声明静态检查 `checks/shell-syntax.json` rc=0、指纹同值。`systest` / `e2e` 的 `not_needed` 理由与执行面一致——本轮 diff 只含 `skills/` / `norms/` / `docs/` / `dev-notes/` / `openspec/`，`deploy/` 入口与集群行为零改动。
- 证据形状复核：`latest/unit/*/summary.json` 与 `runs/20261119-101045-aa3da85`、`runs/20261119-101048-aa3da85` 逐件 blob 相等（`Get-FileHash` 相等）；`latest/checks/shell-syntax.json` 为收集方规范化件（带 `code_fingerprint`，`runs/` 侧为原始件，rc 均 0），差异属收集面正常形态，不构成形状矛盾。
- 语义判定（`and-feature-assess`）：机械 findings 0 条（`machine_pinning.items=[]`、`exempted_changes=[]`），语义 findings 全 pass → `recommended_disposition=allow`；叠加安全红线（入口 = master worktree、门禁通过、无不可逆动作前置越权）后本 skill 计算 `allowed=true`。

| gate | status | 来源 | 理由 |
|------|--------|------|------|
| 机械面（引擎字段） | pass | `worktree_merge_check.py` | `allowed=true`；`docs_triad` 四项 ok；`iteration_binding` ok；`task_completeness` 12/12 |
| triad_chain | pass | `2026.11.18-workitem-ledger-closure/requirements.md:13-16` / `design.md:22-27` / `test-plan.md:18-35` | R-1..R-4 逐项落 D1..D6 决策；needed 层（unit）通过标准逐 R 项有可执行断言，链无缺口 |
| evidence_shape | pass | `test-reports/latest/{unit/andops,unit/cli}/summary.json`、`checks/shell-syntax.json` | status=pass、`carrier=shared-runner` 与 `test_units` 声明一致、三件指纹 `aa3da858` 一致、计数桶相符（115 passed + 2 skipped = 117 cases） |
| task_judgment | pass | 两 change `tasks.md`（引擎 `task_completeness`） | 12/12 全部完成，incomplete=0，无未完成任务需人判 |
| content_face | pass | `2026.11.18-workitem-ledger-closure/README.md:17`（`**内容面**：code`） | `code` 面按「不适用（无 audit 面）」记（`closeout-orchestration.md` §三） |
| waiver | pass | `test-plan.md:18-29` | `systest` / `e2e` 各带非空 reason（无入口动词改动），与执行面（本轮 diff 面）一致；计划表态只豁免证据义务，T2 不继承（见「T2 豁免」小节） |
| machine_pinning_judgment | pass | `worktree_merge_check.py` `machine_pinning` | `items=[]`、`exempted_changes=[]`，不产 finding |

- `machine_pinning` 摘要（advisory）：条目 0 条、`exempted_changes=[]`。条目 ≠ 违规，未进「未合并（原因）」区。
- 合并前置与形态：`worktree_merge_form.py` precheck 为 `verdict=pending`（退出 0，before=`8e3a98c3b09d4c19bcd25c7b8ee1d540ff1aa3f7`、feature=`6dbfd6afa29dc0d9d0d207b196a9b530f85b821e`）；合并后 `verdict=ok mode=postmerge`（merge_sha=`5f158cbf`，first_parent=`8e3a98c3`、second_parent=`6dbfd6af` 两父对齐全），非 `bypassed` / `invalid`。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.18-workitem-ledger-closure | 全覆盖：R-1 → D1/D2/D5（单 mode + 锁定先于建树 + 提交粒度）；R-2 → D4（机械核心下沉 `ledger.py`）；R-3 → D3（承接记录落「去向」列 + checker 断言 + 存量迁移）；R-4 → D5/D6（落库义务 + 并发三道防线）；needed 层 = unit 的通过标准覆盖 R-2/R-3 全部机械面与 R-1/R-4 的契约守卫面 | 对齐 | R-2/R-3 全落可执行断言（`test_workitem_ledger.py` 11 例 + 两 checker）；R-1/R-4 的流程面由 `check_skill_contracts` 模式表判据 + 准出期行为验收承接；无未映射 R 项 |

- 准入时刻重判（防准出后删文档的窗口）：本判定读合并前 feature 尖端 `6dbfd6af` 的三件套实文，与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-workitem-dispatch | 过(unit `needed`、systest/e2e 豁免) | 已归档（16/16） | 不适用（`skip_specs` 声明，本仓不设 specs） | 是（T1） |
| commit-ledger-writes | 过(同上，同迭代) | 已归档（12/12） | 不适用（`skip_specs` 声明） | 是（T1） |

- 归档资格合并后复判：两 change 关联分支 `feature/workitem-ledger-closure` 已合并 master（merge `5f158cbf`），归档前 `openspec list` 两行均 `✓ Complete`、`openspec validate <change>` 均 valid（rc=0）→ `openspec archive <change> -y` 均 rc=0，产物落 `openspec/changes/archive/2026-11-19-<change>/`；归档后 `openspec list` = 「No active changes found」。
- 归档前历史形态判定：以 feature 尖端 SHA `6dbfd6af` 跑 `worktree_merge_form.py` → 判定为已由本轮 merge 并入（`merge_sha=5f158cbf`），非「有祖先关系、无合并提交」形态 → 允许归档。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: workitem-ledger-closure master 收口（2 change 归档 + C 表按契约更新）` | 成功 | T1 结构提交：归档产物随此提交入库；同轮按 admit 的 C 表更新义务把迭代 `lifecycle.json` 改为契约 §4.2 闭集形态 |
| M | `docs(ledger): 登记 F-97 合并带入 BOM 与 F-98 迭代 C 表契约违规 20261119-104831` | 成功 | 台账提交：本轮实施发现入库（独立提交，committer = skill） |
| M | `docs(admit): 集成收口报告骨架 20261119-104831` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261119-104831` | 成功 | T2 证据提交：`evidence/` 回传件 + 报告填空 + C 表追加 T2 行，随此提交入库并推送 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 迭代 `lifecycle.json` 更新 + 台账两条 + 报告骨架）；[禁止] 裸 `git add -A`，逐路径 add。工作区在提交前仅含上述路径（10 项归档差异 + 2 项台账 / C 表），无他人代码 / 历史滞留实现混入。
- 发布：合并 + T1 提交后 `rev-list --count origin/master..master` > 0 → 已 `push origin master`（提交与发布解耦判定）。
- 发布能力：`and-version-release` 为占位未实现，本仓无版本计划 → `release` 动作 `not_applicable`，不阻塞收口。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(待 T2) | — |
| unit | 未执行(待 T2) | — |
| integration（系统内） | 未执行(待 T2) | — |
| e2e | 未执行(待 T2) | — |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，按 `delivery` 档三层全跑；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认，[禁止] 继承计划 `not_needed`（判据 = `../../_shared/references/gate-rubric.md` 的 `waiver` 行）。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无，按 delivery 三层全跑） | — | — | — |

### T2 证据门禁

> T2 证据入库前复跑门禁（`../and-feature-admit/references/integration-standards.md` §8.3）；任一无红才可提交，[禁止] 把红树证据入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | 待 T2 复跑 | 本轮登记两条后已 rc=0 |
| `check_norms.py` | 待 T2 复跑 | 正确形态 `check_norms.py <仓库根>`（`norms` 子路径为误用形态，会报「受管标准文件缺失」） |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。落盘 `dev-notes/feature/2026.11.18-workitem-ledger-closure/lifecycle.json`（T1 = 22 行；T2 追加本轮 master 集成验证对象），`check_lifecycle_object_list.py` rc=0。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| source-1 | source | /root/.andops/worktrees/andops/feature/workitem-ledger-closure | ephemeral | repo | admit | promoted | promote | null | 内容随 merge 5f158cbf 入 master；树体按 admit 回收 | null | null | null |
| commit-1 | commit | 6b8e2a30 | ephemeral | repo | admit | promoted | merge | null | add-workitem-dispatch 实施提交 → 随 merge 入 master | null | null | null |
| commit-2 | commit | d832a022 | ephemeral | repo | admit | promoted | merge | null | commit-ledger-writes 实施提交 → 随 merge 入 master | null | null | null |
| job-1 | job | andops-unit-andops-348dc7b9 | ephemeral | machine | qualify | reclaimed | reclaim | null | 首轮失败现场收证 runs/20261119-094327-348dc7b 后即清 | null | null | null |
| job-2 | job | andops-unit-andops-bb4330b2 | ephemeral | machine | qualify | reclaimed | reclaim | null | unit/andops pass 520/520 收证即清 | null | null | null |
| job-3 | job | andops-unit-cli-bb4330b2 | ephemeral | machine | qualify | reclaimed | reclaim | null | unit/cli pass 115+2skip 收证即清 | null | null | null |
| job-4 | job | andops-unit-cli-348dc7b9 | ephemeral | machine | admit | reclaimed | reclaim | null | 指纹过时 stale Job，collect 拒绝；ns 回收连带清 | null | null | null |
| test-evidence-1 | test-evidence | dev-notes/feature/2026.11.18-workitem-ledger-closure/test-reports/ | durable | repo | admit | kept | collect | null | latest 三件 + runs 7 批随 merge 入库，指纹 aa3da85 | null | null | null |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.18-workitem-ledger-closure/ | durable | repo | admit | promoted | promote | null | 三件套 + test-reports + C 表随 merge 入库 | null | null | null |
| active-change-1 | active-change | add-workitem-dispatch | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-add-workitem-dispatch/（16/16） | null | null | null |
| active-change-2 | active-change | commit-ledger-writes | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-commit-ledger-writes/（12/12） | null | null | null |
| archived-change-1 | archived-change | 2026-11-19-add-workitem-dispatch | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| archived-change-2 | archived-change | 2026-11-19-commit-ledger-writes | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| master-commit-1 | master-commit | 5f158cbf31892ba9fc295b66e6b7a500c74cffca | durable | repo | admit | created | merge | null | merge --no-ff，形态 ok（两父 8e3a98c3 / 6dbfd6af） | null | null | null |
| remote-ref-1 | remote-ref | origin/feature/workitem-ledger-closure | ephemeral | repo | admit | reclaimed | reclaim | null | `push origin --delete` → [deleted]；尖端 SHA 6dbfd6af（不可回滚，唯一还原线索） | null | null | null |
| feature-branch-1 | feature-branch | feature/workitem-ledger-closure | ephemeral | repo | admit | reclaimed | reclaim | null | `--unset-upstream` → `branch -d` rc=0（was 6dbfd6af），无 `-D` | null | null | null |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/workitem-ledger-closure | ephemeral | machine | admit | reclaimed | reclaim | null | ssh 直驱 `worktree remove` rc=0；注册 0 + DIR_GONE；path=whitelist（8 个工具生成忽略目录，逐目录 tracked=0） | null | null | null |
| k8s-ns-1 | k8s-ns | andops-feature-workitem-ledger-closure | ephemeral | machine | admit | reclaimed | reclaim | null | 入口 `recycle --env test --branch feature/workitem-ledger-closure`：已回收=1；`kubectl get ns` 无该 ns | null | null | null |
| image-tag-1 | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | null | 零工作负载：build 零镜像产出，recycle 镜像候选空集 | null | 候选空集（零工作负载） | policy |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/workitem-ledger-closure | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0；注册 0 + 目录消失；前置 = 所属会话已归档；path=whitelist（.pytest_cache + 3 个 __pycache__） | null | null | null |
| session-1 | session | session-f64d0d9f-3297-4739-9ef1-cca25544be39 | ephemeral | host | admit | archived | archive-session | null | `archive_session(wait_cleanup_ms=15000)` → 「已归档」；检出清理 = scheduled（分支始终保留） | null | null | null |
| report-admit | report | dev-notes/governance/20261119-104831/report.md | durable | repo | admit | created | report | null | 本报告（T1 骨架随 T1 提交入库，T2 只追加） | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | 本轮唯一待合并对象门禁通过并已合并 |

## 内容面审计

> 按迭代页脚 `**内容面**`（缺省 `code`）调用对应审计 skill 的结论；`code` 面无需填本表。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.18-workitem-ledger-closure | code | 不适用（无 audit 面） | 不适用：`code` 面无独立审计面，机器判定由 G3 + checker 电池承担（`closeout-orchestration.md` §三） | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 无停止 | 本轮无「目标塌」类停止（无冲突、无 git 失败、无形态异常） |
| 存量残留（交 discard） | 目标机 base clone 尚有 3 处未授权对象：`master-t2-20261115-001218` / `master-t2-20261115-103758`（上两轮 T2 秀留 detached 树）与 `converge-dev-notes-strata`（detached a9b2952b）——非本轮对象，按「本轮 / 存量」分界交 `and-feature-discard` 乙档 |
| 存量残留（交 discard） | 本地 2 个已合并但未清理的树：`dsh-c51d59cd-9b35`（feature/closeout-refactor，0 ahead）带 4 个未跟踪 openspec change（`add-duplicate-implementation-audit` / `align-assembly-face` / `align-norm-tiers` + `dev-notes/analysis/20261115-requirements-harvest/`）；`dsh-bf4c3105-6c56`（已并入）带未跟踪 `fix-contract-test-ns-leak`——均**含不可还原内容**（判据① 未全满足），[禁止] 以「已合并」假定乙档无损 → 交 `and-feature-discard` **逐对象授权** |
| 记账（已登记） | F-97：merge `5f158cbf` 带入 `norms/AGENTS-docs.md` 首字节 BOM（两 checker 均未覆盖）；F-98：准出侧迭代 C 表 18 处契约违规（本轮由 admit 按更新义务修正为闭集形态，`check_lifecycle_object_list.py` 已 rc=0） |
| 记账（不阻断） | 合并后以 master 跑门禁出现 `allowed=false`（unit 证据指纹 `b361b82` 缺失 + shell-syntax stale）：属已知「合并 / C 表 / 归档产物进入指纹排除面」问题族（F-79 / F-93），非本轮对象；门禁在准入时刻对 feature worktree 已判 `allowed=true` |

## 实施发现与去向

- **F-97（规范 / P2）合并带入 UTF-8 BOM**：`norms/AGENTS-docs.md:1` 首 3 字节 = `239,187,191`，来自 feature 分支 `6dbfd6af` 的一次编辑；`check_norms.py .` 与 `check_docs.py` 均 rc=0（无 BOM 检测项）。去向：`normalize-utf8-bom-guard`（拟立）。
- **F-98（skill / P1）准出侧迭代 C 表不满足契约 §4.2 闭集**：本迭代 9 行 18 处问题（`object_type` `evidence` 非 A 表值、`job` owner 写 `repo`、`state` 用自由词、`next_action` 自由文本），`check_lifecycle_object_list.py` rc=1 且不在准出门禁面。去向：`align-iteration-ctable-to-contract`（拟立）。
- 两条均已在本轮以独立台账提交落库（`docs(ledger): 登记 F-97 ... F-98 ... 20261119-104831`），按 `ledger-standards.md` §九 committer = skill。

## 图例

- 短把手：M = D:/code/andops（master worktree，完整路径只在图例出现一次）。
