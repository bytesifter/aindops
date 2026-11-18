# 集成收口报告 20261118-224536

- 时间：2026-11-18 22:45:36
- 应用：andops（DSH 装配面，`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 2 个分支（`feature/recycle-chain-convergence` 承载 2 change、`feature/retire-skill-type-doctrine` 承载 1 change），未合并 0 个；两对象门禁机械面 `allowed=true`、语义面 `recommended_disposition=allow`。
- 归档 3 个 change（`fail-closed-recycle-execution-side` 6/6、`cleanup-static-job` 5/5、`retire-skill-type-doctrine` 14/14）；T1 结构提交 + 台账提交 + 报告骨架提交已推送。
- 台账：关闭 F-82 / F-83（本轮两 change 的派发项），新增 F-91（`check --json` 参数位序）/ F-92（副本同步在 git 侧不可见）；D-06 拒绝理由改记成本侧。
- 回收：两分支远端 / 本地分支、目标机工作树、feature ns、本地工作树全部到终态；会话无归属（`not_applicable`）；`andops` ns / Job 复核清零。
- 集成验证（T2 追加）：三层全跑全 pass（unit 513/513 + cli 115/2 skip、systest 29/29、e2e 1 例含全动词演练 + entry-contract），static rc=0；指纹 `619d1139` = 已推送 `6a6051a2` 树；证据 21 文件回传入库（文件名集合 + 逐件 sha256 双 21/21）；T2 隔离树 / 一次性域 / `andops-master` ns 均已回收，无异常。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/recycle-chain-convergence | 2026.11.18-recycle-chain-convergence | fail-closed-recycle-execution-side、cleanup-static-job | unit `needed` / systest `not_needed` / e2e `needed` | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, a1c1e8af8c0662679862809c0904b15a4211c633，形态 ok) | 成功（qualify 已推，尖端 b8609059 与本分支同点） |
| feature/retire-skill-type-doctrine | 2026.11.18-retire-skill-type-doctrine | retire-skill-type-doctrine | unit `needed` / systest `not_needed` / e2e `not_needed` | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, b8dd25ac6277c7e559683aad7f50b348ad23a7e5，形态 ok) | 成功（qualify 已推，尖端 2d52b927 与本分支同点） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 段）+ 三件套齐备与互引（`docs_triad`）+ **迭代 ↔ change 双向一致**（`iteration_binding`）+ G3 测试完整性，由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断。两个对象均无纯文档豁免（`pure_doc.review=not_declared`）。
- 门禁机械面（准入时刻 `--dir` = 待判 feature worktree）：`recycle` → `allowed=true`、`reasons=[]`、`per_layer` unit=pass / systest=skipped（计划 `not_needed`）/ e2e=pass、`per_check` shell-syntax=pass、`docs_triad` 四项全 `ok`、`iteration_binding.status=ok`（携带集 `[cleanup-static-job, fail-closed-recycle-execution-side]` ↔ 迭代 `**change 清单**` 双向一致，orphans / undeclared 均空）、`task_completeness` 6/6（`cleanup-static-job` 另见盘点 5/5）、`evidence_source` = unit/andops、unit/cli、e2e 均本迭代；`retire` → `allowed=true`、`per_layer` unit=pass / systest=skipped / e2e=skipped（两者均计划 `not_needed`）、`task_completeness` 14/14、`iteration_binding.status=ok`（`[retire-skill-type-doctrine]` 单向一致）、`evidence_source` = unit/andops、unit/cli。
- G3 证据兑现：`recycle` 的 needed 层（unit / e2e）各有证据且指纹同为 `507b72f9…`，static 声明检查 rc=0；`systest` 的 `not_needed` 理由与执行面一致——本轮 diff `git diff --name-only master...b8609059` 只含 `deploy/` / `openspec/` / `dev-notes/`，`skills/` 零改动（systest 套件面 = `skills/*/tests`）。`retire` 的 needed 层仅 unit（513 + 115/2skip 零失败）、static rc=0，指纹同为 `b76500cc…`；`systest` / `e2e` 的 `not_needed` 理由与 diff 一致——本轮只改 `skills/` / `norms/` / `docs/` / `.dsh/skills`，`deploy/` 入口零改动。
- 语义判定（`and-feature-assess`）：两对象机械 findings 分别为 2 条 `warning`（`machine_pinning`）/ 0 条，语义 findings 全 pass → `recommended_disposition=allow`；叠加安全红线（入口 = master worktree、两对象均门禁通过、无不可逆动作前置越权）后本 skill 计算 `allowed=true` ×2。

| gate | status | 来源 | 理由 |
|------|--------|------|------|
| 机械面（引擎字段） | pass | `worktree_merge_check.py` ×2 | `allowed=true`；`docs_triad` 四项 ok；`iteration_binding` ok；`task_completeness` 6/6 + 14/14 |
| triad_chain | pass | `2026.11.18-recycle-chain-convergence/requirements.md:7-11` / `design.md:14-20` / `test-plan.md:16-27`；`2026.11.18-retire-skill-type-doctrine/requirements.md:8-11` / `design.md:15-20` / `test-plan.md:13-24` | recycle：R-1/R-2→D1–D3→(5-k)/(5-l)/e2e recycle×2；R-3→D3'/D4→(7-e)/(13-i)；R-4→D5；R-5→README 逐句比对。retire：R-1/R-2→D1–D3→unit（禁标签断言 + 抬头）；R-3/R-4→D4/D5→unit（副本一致 + 零命中 grep）。链覆盖无缺口 |
| evidence_shape | pass | `recycle` `test-reports/latest/{unit/andops,unit/cli,e2e}/summary.json`、`checks/shell-syntax.json`；`retire` 同构 3 件 | `status=pass`、`code_fingerprint` 各自迭代内一致（`507b72f9…` / `b76500cc…`）、`carrier=shared-runner` 与 `test_units` 声明一致、计数桶与声明相符（unit/cli 115 passed + 2 skipped = 117 cases）；e2e 按契约不携带 `carrier`。副本一致性的 1 处偏差另记（F-92，见「异常」） |
| task_judgment | pass | `openspec/changes/{fail-closed-recycle-execution-side,cleanup-static-job,retire-skill-type-doctrine}/tasks.md`（引擎 `task_completeness`） | 6/6、5/5、14/14 全部完成，无未完成任务需人判 |
| content_face | pass | recycle `README.md:11`（`**内容面**：code`）；retire `README.md:20`（`**内容面**：norm`） | `code` 面按「不适用（无 audit 面）」记；`norm` 面经 `and-norm-audit` 准入时刻复跑（见「内容面审计」） |
| waiver | pass | `recycle/test-plan.md:21-27`、`retire/test-plan.md:17-24` | `not_needed` 均带非空理由且与执行面（本轮 diff 面）一致；计划表态只豁免证据义务，T2 不继承（见「T2 豁免」小节） |
| machine_pinning_judgment | pass（含 1 条 warning） | `worktree_merge_check.py` `machine_pinning` | recycle 2 条：`cleanup-static-job/proposal.md:5`（dated=true，历史事实形态，从宽不改写）、`fail-closed-recycle-execution-side/tasks.md:16`（dated=false，实为宿主机执行环境事实 Git Bash / WSL，非目标机机器取值 → warning，advisory 非阻断）；retire `items=[]`、`exempted_changes=[]` |

- `machine_pinning` 摘要（advisory）：recycle 条目 2 条（dated 1 / 未 dated 1）、`exempted_changes=[]`；retire 条目 0 条。条目 ≠ 违规，未进「未合并（原因）」区。
- 合并前置与形态：`worktree_merge_form.py` precheck 两对象均 `verdict=pending`（退出 0，before=`497f250b` / `a1c1e8af`、feature=`b8609059` / `2d52b927`）；合并后 `verdict=ok mode=postmerge`（merge_sha=`a1c1e8af` / `b8dd25ac`，两父对齐全）。归档前以 feature 尖端 SHA 复跑历史形态 → 两对象均 `already_merged`（同 merge_sha），非 `bypassed`。
- 台账去向：F-82 / F-83 由本轮两 change 关闭（归档时复核派发项）；F-91（`check --json` 参数位序，recycle 迭代偏差 #2）/ F-92（副本同步 git 不可见，本轮 admit 实测）新登记；D-06（已拒绝）理由改记成本侧。详见 `dev-notes/issues.md` / `dev-notes/backlog.md`，处级证据落「实施发现与去向」小节。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.18-recycle-chain-convergence | 全覆盖：R-1/R-2 → D1–D3 → (5-k)/(5-l)/e2e recycle×2；R-3 → D3'/D4 → (7-e)/(13-i)；R-4 → D5 → entry-contract 离线段；R-5 → README 逐句比对 | 对齐 | 每条 R 项均有技术决策与可判定通过标准，且 needed 层证据已兑现；systest 豁免理由与 `skills/` 零改动相符 |
| 2026.11.18-retire-skill-type-doctrine | 全覆盖：R-1/R-2 → D1/D2/D3 → unit（`check_skill_contracts` 禁标签 + 抬头）；R-3/R-4 → D4/D5 → unit（副本一致 + 零命中 grep）+ static | 对齐 | 每条 R 项可追到技术决策与至少一个 needed 层判据；systest / e2e 豁免理由非空且与本轮无运行期行为相符 |

- 准入时刻重判（防准出后删文档的窗口）：本判定读合并前 feature 尖端 `b8609059` / `2d52b927` 的三件套实文，与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fail-closed-recycle-execution-side | 过(unit/e2e `needed`、systest 豁免) | 已归档（6/6） | 不适用（`skip_specs: true`，本仓不设 specs） | 是（T1） |
| cleanup-static-job | 过(同上，同迭代) | 已归档（5/5） | 不适用（`skip_specs: true`） | 是（T1） |
| retire-skill-type-doctrine | 过(unit `needed`、systest/e2e 豁免) | 已归档（14/14） | 不适用（`skip_specs: true`） | 是（T1） |

- 归档资格合并后复判：三 change 关联分支均已合并 master（merge `a1c1e8af` / `b8dd25ac`），`openspec list` 三行均 `✓ Complete`，`openspec validate <change> --strict` 全 valid（rc=0）→ `openspec archive <change> --yes` 全 rc=0，产物落 `openspec/changes/archive/2026-11-18-<change>/`；归档后 `openspec list` = 「No active changes found」。
- 归档前台账复核：`fail-closed-recycle-execution-side` 派发项 F-82 关闭；`cleanup-static-job` 派发项 F-83 关闭（均见「合并门禁与合并」节尾）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: recycle-chain-convergence + retire-skill-type-doctrine 收口（3 change 归档）` | 成功 | T1 结构提交：归档产物 + 两迭代 `lifecycle.json` + 副本再生（`.dsh/skills/.../mode-schema.md`）随此提交入库；hash 由 git log 提供，不写入报告 |
| M | `docs(ledger): 关闭 F-82 / F-83，登记 F-91 / F-92，D-06 理由改成本侧` | 成功 | 台账提交：本轮实施发现与关闭依据入库 |
| M | `docs(admit): 集成收口报告骨架 20261118-224536` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261118-224536` | 成功 | T2 证据提交：`evidence/` 21 文件 + 报告填空（四行 + 追加段）+ C 表追加 7 行（17 → 24）随此提交入库并推送 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 两迭代 `lifecycle.json` + 台账变更 + 报告骨架 + 合并带入副本的再生）；[禁止] 裸 `git add -A`，逐路径 add。既有生成物漂移（`.dsh/.andops-manifest.json` 缺 `and-requirement-harvest` 条目、`norms/business/.andops-norms.json`）经 `git restore` 复位、不纳入本次提交（F-49 / 生成锁域在册）。
- 发布：合并 + T1 提交后 `rev-list --count origin/master..master` > 0 → 已 `push origin master`（提交与发布解耦判定）。
- 发布能力：`and-version-release` 为占位未实现，本仓无版本计划 → `release` 动作 `not_applicable`，不阻塞收口。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离树 `master-t2-20261118-224536` @ `6a6051a2`（origin/master，detached）→ `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零工作负载零镜像产出）→ `up` 幂等建 ns `andops-master`；`warm` 钩子入口未暴露（`--help` 无该动词），记「不适用」 |
| unit | 已执行 | andops 513/513 pass；cli 115 pass + 2 skip / 0 failed；载体 `shared-runner`；指纹 `619d1139`；`evidence/unit/{andops,cli}/summary.json`（异步提交 → `wait --job` → `test --collect` 收证，Job 收证即清） |
| integration（系统内） | 已执行 | systest andops 29/29 pass；载体 `shared-runner`；指纹 `619d1139`；`evidence/systest/andops/summary.json` |
| e2e | 已执行 | pass（套件级 1 例；演练步 build / up / check / smoke / recycle×2 / entry-contract 全过，rc=0；指纹 `619d1139`）；`evidence/e2e/summary.json`；另跑声明静态检查 `checks/shell-syntax.json` rc=0 |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，按 `delivery` 档三层全跑；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。
- **T2 执行事实（追加）**：在**独立 detached 隔离树** `/root/.andops/worktrees/andops/master-t2-20261118-224536` @ `6a6051a2`（= 本轮已推送的 origin/master，非共享 master worktree）内执行；偏序 `check → unit → static → build → up → systest → e2e`（`unit` 先于构建，`verification-pipeline.md` §一）；一轮一个证据目录——全部入口调用（`test --async` / `wait --job` / `test --collect` / `test --layer static` / `build` / `up` / `test --layer e2e`）经同一显式 `EV_ROOT=/root/.andops/tmp/andops/admit-20261118-224536/evidence` + `EV_LATEST=.` 驱动，四份 `summary.json` + `checks/shell-syntax.json` 指纹同为 `619d1139`（= `6a6051a2` 树）。长动作全异步（`--async` 取句柄 → `wait --job` burst 轮询 → `test --collect` 收证），判定只读 `summary.json`，未以 `wait` 退出码作结论。
- **F-83 现场验证（追加）**：同步 `test --layer static` 收证后入口输出「`Job 清理：andops-static-shell-syntax-1795014234`」，Job 收证即清已生效（本轮 merge `a1c1e8af` 承载该修复）；T2 末 ns 内无 Job / pod 残留。
- **T2 证据回传（追加）**：目标机 `evidence/` 共 24 文件，按留档闭集剔除 3 个 `.handle` 认领锚 → **21 文件**（`unit/{andops,cli}/{summary.json,report.md}`、`systest/andops/{summary.json,report.md}`、`e2e/{summary.json,report.md}`、`checks/shell-syntax.json` + `runs/` 4 批次原始件：unit×2 / checks / systest / e2e）经 scp 回传入库至 `dev-notes/governance/20261118-224536/evidence/`；三项验收——① 文件名集合相等（21/21）、② 逐件 sha256 相等（21/21）、③ 目标机隔离树 `git status --porcelain -uall` = 0 行。
- **T2 回收（追加）**：隔离树按 `safety-redlines.md` §三 处置——普通 0 行、忽略 11 条目（`cli/node_modules` 248 / 6 个 `__pycache__` 76 / `.pytest_cache` 4，逐目录 `git ls-files` 均为 0，判据① 例外）→ `git worktree remove` rc=0（无 `--force`），注册 0 + DIR_GONE；一次性域 `/root/.andops/tmp/andops/admit-20261118-224536/` 用后即清（TMP_GONE）；`andops-master` ns 由 e2e 演练 `recycle` ×2 自闭环，`kubectl get ns` 无 andops ns 残留。
- **T2 豁免（追加）**：无跳层——按 `delivery` 档三层全跑（unit / systest / e2e），不继承 feature 计划的两处 `not_needed`（`integration-standards.md` §3.1）；本节无「T2 豁免」行。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认，[禁止] 继承计划 `not_needed`。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无，按 delivery 三层全跑） | — | — | — |

### T2 证据门禁

> T2 证据入库前复跑门禁（`../and-feature-admit/references/integration-standards.md` §8.3）；任一无红才可提交，[禁止] 把红树证据入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-11-18 23:13:07，`[issue-ledger] OK` |
| `check_norms.py` | rc=0 | 2026-11-18 23:13:07，正确形态 `check_norms.py <仓库根>`：errors=0 / warnings=0 |
| `check_lifecycle_object_list.py` | rc=0 | 2026-11-18 23:13:07，A=26 / B=24 / 7 个实例文件 |
| `check_skill_copy_sync.py` / `check_docs.py` | rc=0 / rc=0 | 2026-11-18 23:13:07，副本 0 处不一致 / `[docs] OK` |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。落盘 `dev-notes/feature/2026.11.18-recycle-chain-convergence/lifecycle.json`（24 行 = T1 17 + T2 追加 7，承载本轮 T2 对象）与 `dev-notes/feature/2026.11.18-retire-skill-type-doctrine/lifecycle.json`（15 行，本轮新建——原迭代缺 C 表实例文件），`check_lifecycle_object_list.py` rc=0（7 个实例文件）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rc-iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.18-recycle-chain-convergence/ | durable | repo | admit | promoted | promote | null | 三件套 + 证据面 + C 表随 merge a1c1e8af 入 master | null | null | null |
| rc-active-change-1 | active-change | fail-closed-recycle-execution-side | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-18-fail-closed-recycle-execution-side/`（6/6，valid） | null | null | null |
| rc-active-change-2 | active-change | cleanup-static-job | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-18-cleanup-static-job/`（5/5，valid） | null | null | null |
| rc-archived-change-1 | archived-change | 2026-11-18-fail-closed-recycle-execution-side | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| rc-archived-change-2 | archived-change | 2026-11-18-cleanup-static-job | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| rc-source-1 | source | feature/recycle-chain-convergence（尖端 b8609059） | ephemeral | repo | admit | promoted | promote | null | 内容随 merge a1c1e8af 入 master（两父 497f250b / b8609059，形态 ok） | null | null | null |
| rc-commit-1 | commit | dd7e54398afc52f7377f55b9ae8f0d8e6b610d88 | ephemeral | repo | admit | promoted | merge | null | T1 固化提交 → 随 merge a1c1e8af 入 master | null | null | null |
| rc-commit-2 | commit | b8609059b50e314e6b984f171d96deb69f9c8d25 | ephemeral | repo | admit | promoted | merge | null | 分支尖端（分层证据 + 验证报告）→ 随 merge a1c1e8af 入 master；归档前历史形态 already_merged | null | null | null |
| rc-remote-ref-1 | remote-ref | origin/feature/recycle-chain-convergence | ephemeral | repo | admit | reclaimed | reclaim | null | `push origin --delete` → [deleted]；`ls-remote --heads` 无该 ref；尖端 SHA b8609059… | null | null | null |
| rc-feature-branch-1 | feature-branch | feature/recycle-chain-convergence | ephemeral | repo | admit | reclaimed | reclaim | null | `--unset-upstream` → `branch -d`（was b8609059）rc=0；无 `-D` / `--force` | null | null | null |
| rc-target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/recycle-chain-convergence | ephemeral | machine | admit | reclaimed | reclaim | null | ssh 直驱 `worktree remove` rc=0（无 `--force`）；DIR_GONE；通道 1（普通 0 行；忽略件 `cli/node_modules` 248 / 6 个 `__pycache__` 76 / `.pytest_cache` 4，逐目录 tracked=0，判据① 例外） | null | null | null |
| rc-k8s-ns-1 | k8s-ns | andops-feature-recycle-chain-convergence | ephemeral | machine | admit | not_applicable | reclaim | null | 目标机入口 `recycle --env test --branch <分支>`：`已不存在=1`（幂等重入命中）；`kubectl get ns` 无 andops ns | null | 目标对象本就不存在（幂等重入命中） | policy |
| rc-local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/dsh-e679730d-2ad9 | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0 → 注册 0 + 目录不存在；所属会话不存在；忽略件 `skills/_shared/__pycache__` 5 件（tracked=0，例外） | null | null | null |
| rc-session-1 | session | （无归属会话） | ephemeral | host | admit | not_applicable | handoff | null | 盘点 `worktree_to_session` 无该工作树映射，`~/.dsh/sessions` 无对应目录 → 未调用 `archive_session` | null | 无归属会话 | policy |
| rc-image-tag-1 | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | null | 零工作负载：build 零镜像产出，recycle 镜像候选空集（判据不适用，免采快照） | null | 候选空集（零工作负载） | policy |
| rc-master-commit-1 | master-commit | a1c1e8af8c0662679862809c0904b15a4211c633 | durable | repo | admit | created | merge | null | before 497f250b / feature b8609059，`--no-ff`；postmerge `verdict=ok` | null | null | null |
| rc-report-admit | report | dev-notes/governance/20261118-224536/report.md | durable | repo | admit | created | report | null | 本报告（T1 骨架 → T2 填空与追加） | null | null | null |
| rt-iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.18-retire-skill-type-doctrine/ | durable | repo | admit | promoted | promote | null | 三件套 + 证据面 + norm 审计 + C 表随 merge b8dd25ac 入 master | null | null | null |
| rt-active-change-1 | active-change | retire-skill-type-doctrine | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-18-retire-skill-type-doctrine/`（14/14，valid） | null | null | null |
| rt-archived-change-1 | archived-change | 2026-11-18-retire-skill-type-doctrine | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| rt-source-1 | source | feature/retire-skill-type-doctrine（尖端 2d52b927） | ephemeral | repo | admit | promoted | promote | null | 内容随 merge b8dd25ac 入 master（两父 a1c1e8af / 2d52b927，形态 ok） | null | null | null |
| rt-commit-1 | commit | 2d52b927147777068fd5164eb5fad4ab116ea812 | ephemeral | repo | admit | promoted | merge | null | 分支尖端 → 随 merge b8dd25ac 入 master；归档前历史形态 already_merged | null | null | null |
| rt-remote-ref-1 | remote-ref | origin/feature/retire-skill-type-doctrine | ephemeral | repo | admit | reclaimed | reclaim | null | `push origin --delete` → [deleted]；尖端 SHA 2d52b927… | null | null | null |
| rt-feature-branch-1 | feature-branch | feature/retire-skill-type-doctrine | ephemeral | repo | admit | reclaimed | reclaim | null | `--unset-upstream` → `branch -d`（was 2d52b927）rc=0 | null | null | null |
| rt-target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/retire-skill-type-doctrine | ephemeral | machine | admit | reclaimed | reclaim | null | ssh 直驱 `worktree remove` rc=0；DIR_GONE；通道 1（忽略件 `cli/node_modules` 248 / 6 个 `__pycache__` 76 / `.pytest_cache` 4，tracked=0，例外） | null | null | null |
| rt-k8s-ns-1 | k8s-ns | andops-feature-retire-skill-type-doctrine | ephemeral | machine | admit | reclaimed | reclaim | null | 目标机入口 `recycle --env test --branch <分支>`：`已回收=1`（删除并复核消失）；连带清 6 个旧 Complete Job（F-83 复现现场）；一次性域 GC | null | null | null |
| rt-local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/retire-skill-type-doctrine | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0 → 注册 0 + 目录不存在；所属会话不存在；忽略件 `skills/_shared/__pycache__` 5 件（tracked=0，例外） | null | null | null |
| rt-session-1 | session | （无归属会话） | ephemeral | host | admit | not_applicable | handoff | null | 盘点无该工作树映射，`~/.dsh/sessions` 无对应目录 | null | 无归属会话 | policy |
| rt-image-tag-1 | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | null | 零工作负载：recycle 镜像候选空集（判据不适用） | null | 候选空集（零工作负载） | policy |
| rt-generated-file-1 | generated-file | .dsh/skills/_shared/references/mode-schema.md | ephemeral | repo | admit | promoted | promote | null | 合并带入副本漂移（源 2026-11-18 vs 副本 2026-11-14）经正源部署 `and update` 再生（ecf7f496 → 25312d9b）；mtime 与源相同致 git 不可见，touch 后随 T1 入库（F-92） | null | null | null |
| rt-master-commit-1 | master-commit | b8dd25ac6277c7e559683aad7f50b348ad23a7e5 | durable | repo | admit | created | merge | null | before a1c1e8af / feature 2d52b927，`--no-ff`；postmerge `verdict=ok` | null | null | null |
| rt-report-admit | report | dev-notes/governance/20261118-224536/report.md | durable | repo | admit | created | report | null | 本报告（同一轮运行，两迭代共用一份） | null | null | null |
| rc-t2-worktree | target-worktree | /root/.andops/worktrees/andops/master-t2-20261118-224536 | ephemeral | machine | admit | reclaimed | reclaim | null | `worktree add --detach` @ 6a6051a2；T2 后 `worktree remove` rc=0（无 `--force`）；注册 0 + DIR_GONE；普通 0 行 / 忽略 11 条目（`cli/node_modules` 248 / 6 个 `__pycache__` 76 / `.pytest_cache` 4，逐目录 tracked=0，判据① 例外） | null | null | null |
| rc-t2-job-unit-andops | job | andops-unit-andops-619d1139 | ephemeral | machine | admit | reclaimed | collect | null | `--async` → `wait --job` → `test --collect`：status=pass（513/513）；收证即清 | null | null | null |
| rc-t2-job-unit-cli | job | andops-unit-cli-619d1139 | ephemeral | machine | admit | reclaimed | collect | null | status=pass（115 passed / 2 skipped / 0 failed）；收证即清 | null | null | null |
| rc-t2-job-systest | job | andops-systest-andops-619d1139 | ephemeral | machine | admit | reclaimed | collect | null | status=pass（29/29）；收证即清 | null | null | null |
| rc-t2-job-static | job | andops-static-shell-syntax-1795014234 | ephemeral | machine | admit | reclaimed | reclaim | null | 同步 static 收证后即清（F-83 修复生效）；rc=0 | null | null | null |
| rc-t2-k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | null | `up` 幂等建 ns → e2e `recycle` ×2 自闭环；T2 末 `kubectl get ns` 无 andops ns（NO_ANDOPS_NS） | null | null | null |
| rc-t2-evidence | test-evidence | dev-notes/governance/20261118-224536/evidence/ | durable | repo | admit | promoted | promote | null | scp 回传 21 文件（`.handle` 按留档闭集剔除）；文件名集合相等 21/21 + 逐件 sha256 相等 21/21；随 T2 证据提交入库 | null | null | null |

- 回收分档（`reclaim-contract.md` §一 三档授权）：本轮全部对象均为**生命终点主回收**（admit 拥有），走通道 1（两棵目标机工作树普通 0 行 / 两棵本地工作树普通 0 行）；忽略件按判据① 例外（白名单目录 `node_modules/` / `__pycache__/` / `.pytest_cache/`，逐目录列文件数与 tracked=0，`.pytest_cache` 的覆盖由 pytest 自写嵌套 `.gitignore` 满足，口径见 F-80）。
- 会话（`host` 对象）：两分支工作树在 `~/.dsh/sessions` 均无对应目录、盘点 `worktree_to_session` 无映射 → `handoff` / `archive-session` 记「无归属会话（`not_applicable`）」，故本地工作树删除前置「会话已归档或不存在」满足；未调用 `archive_session`，也未对任何会话做删除。
- 存量残留（非本轮对象，不入本轮回收）：目标机 `master-t2-20261115-001218` / `master-t2-20261115-103758` 两棵历史 T2 隔离树、`feature/converge-dev-notes-strata` 游离树、`~/.andops/tmp/andops/` 内 `qualify-20261118` 等旧一次性域 → 记「存量」，归 `and-env-tidy` 盘点 / `and-feature-discard` 授权回收（F-85 在册）。
- **T2 追加（7 行，17 → 24）**：新增 T2 隔离树、三个测试 Job（unit×2 / systest）、static Job、`andops-master` ns、回传证据各行；`rc-report-admit` 不变。T2 对象按轮归属落本迭代 C 表（同一轮两迭代共用一份报告，`retire` 迭代 C 表不重复登记轮级对象）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | | | | |

- 本轮两个待合并对象均门禁通过并已合并；`feature/closeout-refactor`、`dsh-bf4c3105-6c56`、`feature/workitem-ledger-closure` 相对 master 无领先提交（已合并或工作树脏未固化），不构成「已准出、已推送」的待合并对象（归 `and-feature-qualify` / `and-env-tidy`）。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.18-recycle-chain-convergence | code | 不适用（无 audit 面） | 不适用（无 audit 面） | — |
| 2026.11.18-retire-skill-type-doctrine | norm | and-norm-audit | 通过（确证 0 / 待确认 0 / 信息项 1） | `dev-notes/feature/2026.11.18-retire-skill-type-doctrine/test-reports/norm-audit.md` |

- 路由取值：迭代页脚 `**内容面**` 分别为 `code` / `norm`（`closeout-orchestration.md` §三）；`code` 面按 `gate-rubric.md` §三 记「不适用（无 audit 面）」。
- `norm` 面**准入时刻复跑**（确定性项，在待判 feature worktree 根执行）：`check_norms.py .` rc=0（errors=0 / warnings=0）、`check_skill_contracts.py` rc=0（0 处命中）、`check_docs.py` rc=0（`[docs] OK`）；语义八维度沿用同轮同树审计结论（①归属 ②交叉引用 ③边界重复 ④内部一致性 ⑤可执行性 ⑥元数据 ⑦语言政策 ⑧时效性 全通过，信息项 = 三篇 docs 版本仍 3.0，仅措辞撤回不升版）。副本一致性一项在复跑时刻为 1 处不一致（rc=1），非同轮声称的 0 处 → 按「声称对树核对」如实记录并登记 F-92，合并后由正源部署再生复位。

## 实施发现与去向（委托台账）

| # | 发现 | 去向（台账 / 处置） |
|---|------|---------------------|
| 1 | 入口迭代解析仍以页脚 `**分支**` 行为匹配键（声明制未落执行面）：两迭代缺行时 `iteration=null`、计划表态与证据根失联 | F-02 复现证据追加（`dev-notes/issues.md`）；change `align-entry-iteration-parse`（拟立）；本轮以页脚临行对齐 |
| 2 | `check --json` 只认 `$1`：标准形态 `check --env <env> --json` 就绪时零输出 | **F-91 新登记**（59 / P1，`fix-check-json-arg-position` 拟立） |
| 3 | 副本同步在 git 侧不可见：`local_copy_sync` / `and update` 保留 mtime → 工作树已同步而入库副本落后；本轮合并带入 1 行漂移 | **F-92 新登记**（65 / P1，`make-copy-sync-visible` 拟立）；本轮已由 `and update` 再生并随 T1 入库 |
| 4 | 副本漂移致准出「镜像已同步 0 处不一致」声称与最终树不符（末次提交后未复跑副本检查） | 归并 F-92（同一影响面：同步在 git 侧不可见 + 末次提交后未复验） |
| 5 | 迭代 `lifecycle.json` 缺失（retire 迭代只有三件套与证据面，无 C 表实例文件） | 本轮 admit 新建（15 行，`check_lifecycle_object_list.py` rc=0）；产出缺口归 `and-feature-qualify` 侧流程改进（未新立行，与 F-79「C 表维护时点」同域） |
| 6 | D-06（已拒绝）理由引「类型属于 mode 不属于 skill」句，该句本轮已撤 | `dev-notes/backlog.md` D-06 行理由改记成本侧（命令面 / 契约重复 / 跨进程交接），保留「已拒绝」结论与日期 |
| 7 | 归档时复核派发项：F-82、F-83 已由本轮两 change 收敛 | 两行移入「已关闭（索引）」，依据 = change 归档 + merge SHA（`dev-notes/issues.md`） |
| 8 | `check_norms.py` 标准文档字面形态 `check_norms.py norms` 仍会假红（正确形态 `<仓库根>`） | F-63 在册（不重复登记）；本轮按正确形态取证 |

## 异常

| 停止点 | 原因 |
|--------|------|
| （记账，非停止）本机就绪读面不可用 | 本机（Windows 执行机）无 kubectl，`deploy.sh check --json` 返回 `overall=fail`；按「入口目标机本地执行」纪律，全部入口调用改在目标机（`ssh` + 目标机 worktree）执行，未据此判环境层失败 |
| （记账，非停止）既有生成物漂移不纳入提交 | `.dsh/.andops-manifest.json` 缺 `and-requirement-harvest` 条目（`and update` 写入）、`norms/business/.andops-norms.json`（生成锁，F-49 在册）→ `git restore` 复位，保持 HEAD 状态，不属本次运行产物 |
| （记账，非停止）副本一致性 1 处偏差 | 合并带入 `.dsh/skills/_shared/references/mode-schema.md` 的「最后更新」落后一行（`check_skill_copy_sync` rc=1）→ `and update` 再生复位并随 T1 入库；机制缺口登记 F-92 |

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径只在图例出现一次）。
