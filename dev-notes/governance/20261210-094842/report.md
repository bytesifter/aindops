# 集成收口报告 20261210-094842

- 时间：2026-12-10 09:48:42
- 应用：andops
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：`skills/aind-feature-admit/references/integration-standards.md` 3.3
- entry_fingerprint：branch=`master` / worktree=`D:/code/andops` / host=`Windows 本机` / session=`N/A（DSH 宿主未向代理暴露本会话 id）`
- bootstrap 留痕：5 个对象均 `bootstrap.required=true`（改动面触及门禁引擎 / 验证标准），按 `gate-rubric.md` §五 落三项（见「bootstrap 留痕」小节）
- 声明面：`<声明面根>/.dsh/aindops.yaml` 的 `env = auto`（环境层按 auto 执行）；机器声明面 `<声明面根>/machines/active` = `115`

## 要点（先看这里）

- 本轮合并 **5 个分支 / 17 个 change**（naming-term-convergence / docs-norms-conformance / closeout-report-conformance / checker-consistency / admission-trigger-signals），**无未合并**；5 处合并冲突（2 处语义、3 类机械）逐项留痕后收敛。
- 归档 **17 个 change**、台账关闭归口 **22 个 F 行 + 4 个 D 行**；结构提交 + 报告骨架提交已推送。
- 回收：远端分支 5 删除（尖端 SHA 留档）、本地工作树与分支 5 回收、会话 10 归档（含 5 子会话级联）；**目标机 10.126.126.1 全程不可达** → 目标机工作树 / ns / 镜像 tag 未收敛（交 `aind-feature-discard`），**T2 集成验证未执行（就绪门未过，记 not_executed）**。
- 需要人处理：3 个「已合并空载体」分支（converge-*）交 `aind-env-tidy`；master 存量 5 个 complete change 未归档（非本批对象）；5 份内容面审计报告共 30+ 条 finding 已列「实施发现 + 去向 / 待登记清单」。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/naming-term-convergence | 2026.12.09-naming-term-convergence | disambiguate-carrier-term, decouple-article-thesis-wording, add-repo-pin-declaration-clause | unit / systest / e2e 全 needed | R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true；三层 pass；shell-syntax pass；任务 11/11、9/9、23/23） | 已合并(--no-ff, 5c21d1f6，形态 ok) | 成功 |
| feature/docs-norms-conformance | 2026.12.09-docs-norms-conformance | complete-content-face-routing, conform-technical-doc-obligations, align-host-doc-placement, align-priority-pick-n-wording, align-product-tag-naming | 全 needed | ok / ok / ok / ok | 过（三层 pass；shell-syntax pass；任务 8/8、6/6、11/11、4/4、8/8） | 已合并(--no-ff, ff1a2df8，形态 ok) | 成功 |
| feature/closeout-report-conformance | 2026.12.09-closeout-report-conformance | closeout-report-conformance, bind-evidence-root-to-plan | 全 needed | ok / ok / ok / ok | 过（三层 pass；7 项静态检查 pass；任务 11/11、12/12） | 已合并(--no-ff, 7428e7b0，形态 ok) | 成功 |
| feature/checker-consistency | 2026.12.09-checker-consistency | guard-norm-fact-claims, align-governance-report-shape, define-audit-face-applicability, extend-machine-pin-scope | unit / systest needed；e2e not_needed（人确认 2026-12-09，确认人未具名） | ok / ok / ok / ok | 过（unit / systest pass；e2e skipped 按计划表态；shell-syntax pass；任务 14/14、9/9、7/7、9/9） | 已合并(--no-ff, e165e12f，形态 ok) | 成功 |
| feature/admission-trigger-signals | 2026.12.09-admission-trigger-signals | add-trigger-mechanical-signals, audit-norm-meta-injection, define-openspec-admission-criteria | 全 needed | ok / ok / ok / ok | 过（三层 pass；shell-syntax pass；任务 10/10、14/14、10/10） | 已合并(--no-ff, a05121a8，形态 ok) | 成功 |

- 门禁判据：迭代解析 + 计划表态（`test-stances` 机器读段）+ 三件套齐备与互引（`docs_triad`）+ 迭代↔change 双向一致（`iteration_binding`，5 个分支全部 `status=ok`）+ G3 证据兑现，均由 `worktree_merge_check.py` 确定性输出；语义面 AI 复核见下两节。
- 门禁读面：引擎 `--dir` 分别指向 5 个 feature worktree（非 master），`--branch` 显式给分支全 ref；`evidence_source` 全部指向本轮迭代目录，指纹与分支尖端一致。
- 证据形状复核：`summary.json` 的 carrier / counts / code_fingerprint 与声明面（`deploy/project.yaml` 的 `test_units` = aindops(unit,systest) + cli(unit)，carrier=shared-runner；`static_checks` = shell-syntax）一致，无「carrier 与声明不符却自称 pass」「计数桶缺项」矛盾。
- 门禁语义留痕：`machine_pinning` 摘要（advisory）——naming 3 条（dated 0 / undated 3）、docs-norms 5 条（0/5）、closeout 3 条（0/3）、checker 0 条 + `exempted_changes=[extend-machine-pin-scope]`、admission 0 条；全部条目均非违规、未据以阻断。
- 退出码与形态：5 次合并前 `worktree_merge_form.py` 均 `pending`（rc=0），合并后均 `ok`（rc=0，取 `--before` 复核；merge_sha 见表）。

### bootstrap 留痕

| 对象 | bootstrap.required | 触及面 | 分支口径判定（门禁 run） | 分支尖端 fp / 合并后 master 口径 fp | 合并后 master 侧复核 |
|---|---|---|---|---|---|
| naming-term-convergence | true | `_shared/references/evidence-contract.md`、`gate-rubric.md`、`worktree_merge_check.py`、`verify-standards.md` | 三层 pass / allowed=true | `e9b8e8c5f18497d6` / `e9b8e8c5f18497d6`（树相等） | 检查器套件全 rc=0 + 形态 ok |
| docs-norms-conformance | true | `_shared/references/gate-rubric.md` | 三层 pass / allowed=true | `e3abd72f94fd7264` / `49e6ad14d6793ee2` | 同上（主干已含先序分支，树差属多分支轮正常口径差） |
| closeout-report-conformance | true | `verify-standards.md` | 三层 pass / allowed=true | `019148a13629121e` / `fefd806995027969` | 同上 |
| checker-consistency | true | `worktree_merge_check.py` | unit/systest pass + e2e skipped | `3bfec0a512086600` / `6c4a356d1f56cbca` | 同上 |
| admission-trigger-signals | true | `verify-standards.md` | 三层 pass / allowed=true | `b77683197ca4f68b` / `4229389960310416` | 同上 |

- bootstrap 只解锁**口径自指**：5 个分支的证据按**分支口径**成立；证据 scheme 全程 `aeba16f6acd1`（合并前后同 scheme，无 scheme 迁移 → 判定可承继）；本表不构成层证据豁免。
- 「合并后 master 侧复核」= 合并完成后在 master worktree 复跑收口套件（`check_norms` / `check_core_snapshot` / `check_skill_contracts` / `check_skill_copy_sync` / `check_docs` / `check_norm_map` / 三册台账 checker）+ `aind update` 副本再生（`skills：无变更`），全部 rc=0。

## 合并冲突处置（本轮留痕）

| # | 冲突文件 | 类型 | 处置 | 依据 |
|---|---------|------|------|------|
| 1 | `skills/aind-worktree-audit/SKILL.md`（+ `.dsh` 副本） | 语义：naming 更新结尾页脚 vs checker 删除页脚 | 采 checker 口径：删页脚、保留 naming 的术语改动 | 人裁（2026-12-10，选项「采 checker 口径 + 与 admission 重构合流」） |
| 2 | `AGENTS.md`（§六 元规则块） | 语义：admission 压缩重构 §六 vs checker 收紧 §六.2 | 采 admission 的压缩结构，§六.2 并入 checker 的「skills 版本唯一锚 = frontmatter、[禁止] 结尾双锚」；`AGENTS-norm-authoring.md` §四 同步 | 同上人裁 |
| 3 | `norms/core/AGENTS-glossary.md` | 机械：两分支各升版本（1.9 vs 1.8），正文行不同、无冲突 | 取较高修订号 1.9（两侧改动均保留） | 版本号只记修订次数，非策略 |
| 4 | `skills/_shared/references/{closeout-orchestration,gate-rubric}.md`（+ `.dsh` 副本） | 机械：快照头哈希行相冲 + 两侧不同小节改动 | 按权威 `norms/core/` 重生成快照（`sync_core_snapshot.py`）+ 副本镜像；两侧小节改动全部保留 | 快照为生成物（`AGENTS.md` §二 送达规则） |
| 5 | `skills/_shared/tests/test_check_report_schema.py`（+ `.dsh` 副本） | 机械：两分支在文件尾部追加不同测试块 | 双保留（closeout 块 + checker 块） | 追加面互不重叠 |
| 6 | `dev-notes/**/runs/**/rc.txt`（rename/rename） | 机械：两分支各把同一历史 raw 目录外置并新增自己的 run 目录，git 重命名探测误判 | 两侧各自新增的 run 文件均保留；共同删除的历史 raw 目录（已外置）不恢复 | runs 外置语义（`raw-evidence-contract`）+ 内容差异为 0 |

- 语义冲突处置按人裁执行；机械冲突的处置均为「两侧改动并存 / 生成物重生成」，未做内容取舍。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.09-naming-term-convergence | R-1..R-8 → design D1..D10 → unit 全量回归承载 + systest 文本一致性 + e2e 全动词 | 对齐 | 判据锚 `design.md` D1-D10 + `test-plan.md` 通过标准；R-5..R-7 由两个文章条款 change 的验收件承载（`test-reports/*-evidence.md`），test-plan 未逐项引用——记口径瑕疵（见待登记清单） |
| 2026.12.09-docs-norms-conformance | R-1..R-13 全覆盖（test-plan 逐项引用 13/13） | 对齐 | `requirements.md` 判据摘要 + `test-plan.md` 分层通过标准逐条对应 |
| 2026.12.09-closeout-report-conformance | R-1..R-9 → D1-D11（报告面 R-1..R-4 / 证据面 R-5..R-8） | 对齐 | 准出轮判定 + 本轮复核（test-plan 9/9 引用） |
| 2026.12.09-checker-consistency | R-1..R-6 → D1..D10 → unit/systest 通过标准 | 对齐 | 每条 R 有判据摘要并落到具体命令；e2e 显式 not_needed（人确认） |
| 2026.12.09-admission-trigger-signals | R-1..R-7 全覆盖（test-plan 逐项引用 7/7） | 对齐 | 三 change 各有 proposal/design/tasks；判据摘要可复核 |

- 机械齐备（`docs_triad` 全 `ok`）后逐迭代判定；纯文档豁免本轮 0 个（5 个迭代均涉程序面，`pure_doc.review=not_declared`）。
- 计划表态与 T2 覆盖分离：checker 的 e2e `not_needed` 只豁免**证据义务**（G3 / T1）；T2 不继承（本轮 T2 未执行，非豁免）。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| disambiguate-carrier-term | 过(全 needed) | 已归档（archive/2026-12-10-disambiguate-carrier-term） | 不适用（无 spec delta） | 是（T1 结构提交） |
| decouple-article-thesis-wording | 过(全 needed) | 已归档（archive/2026-12-10-decouple-article-thesis-wording） | 不适用 | 是 |
| add-repo-pin-declaration-clause | 过(全 needed) | 已归档（archive/2026-12-10-add-repo-pin-declaration-clause） | 不适用 | 是 |
| complete-content-face-routing | 过(全 needed) | 已归档（archive/2026-12-10-complete-content-face-routing） | 不适用 | 是 |
| conform-technical-doc-obligations | 过(全 needed) | 已归档（archive/2026-12-10-conform-technical-doc-obligations） | 不适用 | 是 |
| align-host-doc-placement | 过(全 needed) | 已归档（archive/2026-12-10-align-host-doc-placement） | 不适用 | 是 |
| align-priority-pick-n-wording | 过(全 needed) | 已归档（archive/2026-12-10-align-priority-pick-n-wording） | 不适用 | 是 |
| align-product-tag-naming | 过(全 needed) | 已归档（archive/2026-12-10-align-product-tag-naming） | 不适用 | 是 |
| closeout-report-conformance | 过(全 needed) | 已归档（archive/2026-12-10-closeout-report-conformance） | 不适用 | 是 |
| bind-evidence-root-to-plan | 过(全 needed) | 已归档（archive/2026-12-10-bind-evidence-root-to-plan） | 不适用 | 是 |
| guard-norm-fact-claims | 过(unit/systest) | 已归档（archive/2026-12-10-guard-norm-fact-claims） | 不适用 | 是 |
| align-governance-report-shape | 过(unit/systest) | 已归档（archive/2026-12-10-align-governance-report-shape） | 不适用 | 是 |
| define-audit-face-applicability | 过(unit/systest) | 已归档（archive/2026-12-10-define-audit-face-applicability） | 不适用 | 是 |
| extend-machine-pin-scope | 过(unit/systest) | 已归档（archive/2026-12-10-extend-machine-pin-scope） | 不适用 | 是 |
| add-trigger-mechanical-signals | 过(全 needed) | 已归档（archive/2026-12-10-add-trigger-mechanical-signals） | 不适用 | 是 |
| audit-norm-meta-injection | 过(全 needed) | 已归档（archive/2026-12-10-audit-norm-meta-injection） | 不适用 | 是 |
| define-openspec-admission-criteria | 过(全 needed) | 已归档（archive/2026-12-10-define-openspec-admission-criteria） | 不适用 | 是 |

- 归档资格均在**合并之后**重新求值：17 个 change 状态均为 complete、关联分支已合并，`openspec archive <change> -y` 逐个 rc=0（17/17）。
- `spec 合并` 列：本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），delta 无消费面；`openspec/specs/` 仅保留 `.gitkeep`。
- 归档先于收口提交执行；归档产物（`openspec/changes/**` 的删除与新增）随 T1 结构提交入库。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: 5 批次 17 change master 收口` | 成功 | T1 结构提交：归档产物 + 工具再生声明面（`.dsh/.aindops-manifest.json`）随此提交入库；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261210-094842` | 成功 | T1 报告骨架提交：本报告 + 5 份内容面审计报告 + 迭代 C 实例更新随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 报告骨架 + 内容面审计报告 + C 实例更新 + `aind update` 再生的 manifest）；未用 `git add -A`。台账关闭为独立提交（committer = ledger CLI，26 笔 `docs(ledger): close <编号>`，已各自推送）。
- 发布：提交后 `rev-list --count origin/master..master` > 0 → `push origin master` 成功；与提交解耦判定。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(待 T2) | G0 就绪门未过：目标机 `10.126.126.1` SSH 全程不可达（3 轮 × 3 次重试，`ConnectTimeout=10s`，全超时；09:03 曾短暂可达）；入口 `deploy.sh` 需在目标机本地执行，[禁止] 回退执行机本地 → 环境层记 `not_executed` |
| unit | 未执行(待 T2) | 同上：unit 经目标机 ns 内 Job（`carrier=shared-runner`），目标机不可达 → `not_executed`（下一轮随 T2 重跑） |
| integration（系统内） | 未执行(待 T2) | 同上 → `not_executed` |
| e2e | 未执行(待 T2) | 同上 → `not_executed` |

- 集成验证在本轮收口提交与推送**之后**尝试执行；就绪门未过按 `AGENTS-deploy.md` §七 处置：环境层证据记 `not_executed`，**不阻断收口**，仅出报告驱动下一轮。T2 隔离工作树（`~/.aindops/worktrees/andops/master-t2-20261210-094842`）因目标机不可达**未创建**，无证据可入库。
- 下一轮：目标机恢复后须以 master 尖端重跑 T2（`delivery` 三层全跑），并补齐本报告 T2 四行。

### T2 豁免（独立人工确认）

本轮**无 T2 跳层豁免**（未落任何豁免行即视为「未豁免、按 profile 全跑」）；四行 `not_executed` 的原因是**就绪门未过**，不是豁免——计划表态的 `not_needed`（checker e2e）不构成本层豁免。

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-12-10 10:05（T2 前复跑） |
| `check_norms.py .` | rc=0 | errors=0 / warnings=12（全为 `norm-ref-direction` advisory，与 master 基线同数） |
| `check_core_snapshot.py` | rc=0 | 权威对拍 19 件 |
| `check_skill_contracts.py` | rc=0 | 十面 0 命中（旧名红已由 closeout 的 `8e7da31b` 修复随合并入库） |
| `check_docs.py .` / `check_norm_map.py .` / `check_skill_copy_sync.py` | rc=0 | `[docs] OK` / 成员 49 地图 49 / 0 处不一致 |
| `check_demand_backlog.py` / `check_milestone_ledger.py` | rc=0 | 台账投影 ≡ render 对拍通过 |
| `check_lifecycle_object_list.py` | rc=1（存量红，非本轮引入） | 唯一命中 = 冻结实例 `2026.11.30-rename-aindops-surface` 的旧词 `recycle`（台账 F-191 在册、契约 §4.3 禁止回改） |

- T2 证据入库前复跑结论：本批收口产物（归档 + 报告 + C 更新 + 副本再生）全部落在绿树上，无红树证据入库。

### T2 执行记录（2026-12-10 09:57 追加）

- **更正**：上表「T2 前复跑」行的时刻记 `10:05` 为误写（未实测）；三册台账 / 规范 / 快照复跑实际发生在**本报告落盘前**（约 09:55–09:58，随 T1 提交 `fa453479` 入库）。结论（全 rc=0）与判定不变，仅时刻字样更正。
- **就绪门尝试记录**（出口 `ssh -o BatchMode=yes -o ConnectTimeout=10..15 root@10.126.126.1`）：09:03（`omen` 回环探测**成功**，随后即断）→ 09:11 / 09:23 / 09:24 / 09:47 / 09:57 全部 `Connection timed out`。目标机全程不可预期可达，T2 无法开始。
- **T2 隔离工作树**：`~/.aindops/worktrees/andops/master-t2-20261210-094842` **未创建**（目标机不可达；不得在不可达机器上留半成品）。
- **T2 证据**：无 `runs/` 原始件、无 `evidence/` 层证据入库；不存在「已收集未回传」件。
- **结论**：T2 记 `not_executed`（就绪门未过），非豁免、非不适用；不阻断收口（`integration-standards.md` §八 / `AGENTS-deploy.md` §七）。**下一轮恢复目标机后必须重跑**：`delivery` 三层全跑（`unit` → `build` / `up` → `systest` / `e2e`），证据落下一代同时刻档案袋并回传。

## 生命周期对象清单

> 权威 = `skills/_shared/references/lifecycle-object-contract.md` §四；本轮实例行 = `dev-notes/governance/20261210-094842/lifecycle.json`（31 行）与 5 份迭代 `lifecycle.json` 的更新版；state 用 §4.2 闭集，action 用 §三 B 表。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wt-naming-term-convergence | local-worktree | D:/code/andops/.agents/worktrees/naming-term-convergence | ephemeral | repo | admit | reclaimed | reclaim | null | 会话归档后 worktree remove：注册移除 + 目录不存在 | null | null | null |
| wt-docs-norms-conformance | local-worktree | D:/code/andops/.agents/worktrees/docs-norms-conformance | ephemeral | repo | admit | reclaimed | reclaim | null | 同上 | null | null | null |
| wt-closeout-report-conformance | local-worktree | D:/code/andops/.agents/worktrees/closeout-report-conformance | ephemeral | repo | admit | reclaimed | reclaim | null | 同上 | null | null | null |
| wt-checker-consistency | local-worktree | D:/code/andops/.agents/worktrees/checker-consistency | ephemeral | repo | admit | reclaimed | reclaim | null | 同上 | null | null | null |
| wt-admission-trigger-signals | local-worktree | D:/code/andops/.agents/worktrees/admission-trigger-signals | ephemeral | repo | admit | reclaimed | reclaim | null | 同上 | null | null | null |
| br-naming-term-convergence | feature-branch | feature/naming-term-convergence | ephemeral | repo | admit | reclaimed | reclaim | null | merge 5c21d1f6 后 git branch -d（尖端 b587f8fc） | null | null | null |
| br-docs-norms-conformance | feature-branch | feature/docs-norms-conformance | ephemeral | repo | admit | reclaimed | reclaim | null | merge ff1a2df8 后 git branch -d（尖端 fbdf1118） | null | null | null |
| br-closeout-report-conformance | feature-branch | feature/closeout-report-conformance | ephemeral | repo | admit | reclaimed | reclaim | null | merge 7428e7b0 后 git branch -d（尖端 cfcb7662） | null | null | null |
| br-checker-consistency | feature-branch | feature/checker-consistency | ephemeral | repo | admit | reclaimed | reclaim | null | merge e165e12f 后 git branch -d（尖端 97891c83） | null | null | null |
| br-admission-trigger-signals | feature-branch | feature/admission-trigger-signals | ephemeral | repo | admit | reclaimed | reclaim | null | merge a05121a8 后 git branch -d（尖端 9046bf89） | null | null | null |
| rr-naming-term-convergence | remote-ref | origin/feature/naming-term-convergence | ephemeral | repo | admit | reclaimed | reclaim | null | push origin --delete 成功；尖端 b587f8fc | null | null | null |
| rr-docs-norms-conformance | remote-ref | origin/feature/docs-norms-conformance | ephemeral | repo | admit | reclaimed | reclaim | null | 删除成功；尖端 fbdf1118 | null | null | null |
| rr-closeout-report-conformance | remote-ref | origin/feature/closeout-report-conformance | ephemeral | repo | admit | reclaimed | reclaim | null | 删除成功；尖端 cfcb7662 | null | null | null |
| rr-checker-consistency | remote-ref | origin/feature/checker-consistency | ephemeral | repo | admit | reclaimed | reclaim | null | 删除成功；尖端 97891c83 | null | null | null |
| rr-admission-trigger-signals | remote-ref | origin/feature/admission-trigger-signals | ephemeral | repo | admit | reclaimed | reclaim | null | 删除成功；尖端 9046bf89 | null | null | null |
| sess-naming | session | session-f11b2b65-857d-470e-a736-eec0c6124583 | ephemeral | host | admit | archived | archive-session | null | `archive_session` 回执已归档；cleanup=unknown（不作工作树已删证据） | null | null | null |
| sess-docs-norms | session | session-dad913a4-dbc1-428d-b49c-adb3dc20b5ba | ephemeral | host | admit | archived | archive-session | null | 同上 | null | null | null |
| sess-closeout | session | session-51819535-5ca7-4ab3-9204-433cccfe14d0 | ephemeral | host | admit | archived | archive-session | null | 同上 | null | null | null |
| sess-checker | session | session-52a38f85-dca5-40fe-a9d5-468aa8cfe989 | ephemeral | host | admit | archived | archive-session | null | 同上 | null | null | null |
| sess-admission | session | session-2007a2a0-1371-4e47-9846-23866cc66d76 | ephemeral | host | admit | archived | archive-session | null | 同上 | null | null | null |
| sess-child-audit-01…05 | child-session | 1b023d71 / a4c804a9 / ed26eac7 / d10d764e / e4bd3747 | ephemeral | host | admit | archived | cascade | null | 随父归档级联；5 个子会话由本轮内容面审计派发，均已归档 | null | null | null |
| wt-converge-inventory-engine | local-worktree | D:/code/andops/.agents/worktrees/converge-inventory-engine | ephemeral | repo | admit | not_applicable | audit | null | eligibility=no-closeout-object（已合并空载体） | null | 载体交 aind-env-tidy | gate |
| br-converge-inventory-engine | feature-branch | feature/converge-inventory-engine | ephemeral | repo | admit | not_applicable | audit | null | left-right 0/0（已合并）；远端 ref 已不存在 | null | 载体交 aind-env-tidy | gate |
| wt-converge-ledger-delivery-chain | local-worktree | D:/code/andops/.agents/worktrees/converge-ledger-delivery-chain | ephemeral | repo | admit | not_applicable | audit | null | 同上 | null | 载体交 aind-env-tidy | gate |
| br-converge-ledger-delivery-chain | feature-branch | feature/converge-ledger-delivery-chain | ephemeral | repo | admit | not_applicable | audit | null | 同上 | null | 载体交 aind-env-tidy | gate |
| wt-converge-session-lifecycle | local-worktree | D:/code/andops/.agents/worktrees/converge-session-lifecycle | ephemeral | repo | admit | not_applicable | audit | null | 同上 | null | 载体交 aind-env-tidy | gate |
| br-converge-session-lifecycle | feature-branch | feature/converge-session-lifecycle | ephemeral | repo | admit | not_applicable | audit | null | 同上 | null | 载体交 aind-env-tidy | gate |
| ns-naming-term-convergence | k8s-ns | aindops-naming-term-convergence（派生名，未观测） | ephemeral | machine | admit | blocked | reclaim | reclaim | 目标机不可达 → replay 未执行 | blocked-env | null | null |
| ns-docs-norms-conformance | k8s-ns | aindops-docs-norms-conformance（派生名，未观测） | ephemeral | machine | admit | blocked | reclaim | reclaim | 同上 | blocked-env | null | null |
| ns-closeout-report-conformance | k8s-ns | aindops-closeout-report-conformance（派生名，未观测） | ephemeral | machine | admit | blocked | reclaim | reclaim | 同上 | blocked-env | null | null |
| ns-checker-consistency | k8s-ns | aindops-checker-consistency（派生名，未观测） | ephemeral | machine | admit | blocked | reclaim | reclaim | 同上 | blocked-env | null | null |
| ns-admission-trigger-signals | k8s-ns | aindops-admission-trigger-signals（派生名，未观测） | ephemeral | machine | admit | blocked | reclaim | reclaim | 同上 | blocked-env | null | null |

- 回收四态账：本地工作树 5 = `已回收`（通道 1「已干净」+ 工具生成忽略物例外：`__pycache__/`、`.pytest_cache/` 目录级 `git check-ignore -q` 成立、目录内无受跟踪文件；`temp/` 为本轮审计报告先入库后的声明临时根）；本地分支 5 / 远端 ref 5 = `已回收`；会话 10 = `archived`（`child-session` 5 经 cascade）；目标机派生 3 类（target-worktree 3 / k8s-ns 5 / 镜像 tag 0）= `失败(blocked-env)` → 交 `aind-feature-discard` 丙档。
- 目标机工作树行另有 3 行（checker / closeout / docs-norms 迭代 C 内的 `target-worktree`）已就地更新为 `blocked(blocked-env)`；本表只列治理面收敛对象。
- 「空载体」6 行不是本轮合并对象：`eligibility = no-closeout-object`，按 skill 标准停在原地、载体交 `aind-env-tidy`，未做任何删除。
- 会话前置复核：`data_plane.attribution = ok`、`ghost_sessions_source = observed`、`worktree_to_session` 无这 5 个工作树行、`ghost_sessions` 无这 5 个工作树行；宿主投影查得 10 个会话（5 top-level + 5 subagent）全部归档后，才执行 `worktree remove`（报告并列工作树路径 / 会话 id / 归属记因见上表）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 本轮无门禁拦下的对象（5/5 过门禁并合并） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.09-admission-trigger-signals | mixed → norm 面 | `aind-norm-audit`（准入时刻实跑） | 不通过：3 通过 / 2 不通过 / 3 待确认；确证 4（本轮新增 2、存量 2） | `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/norm-audit.md` |
| 2026.12.09-naming-term-convergence | mixed → norm 面 | `aind-norm-audit`（准入时刻实跑） | 不通过：2 通过 / 3 不通过 / 3 待确认；确证 7（本轮新增 2 术语对撞 + 1 自违约）、待确认 10 | `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/norm-audit.md` |
| 2026.12.09-naming-term-convergence | mixed → design 面 | `aind-design-audit`（准入时刻实跑；适用性=命中） | 不通过：位置关通过 / 结构关 1 类不合规 / 内容关 6 类不合规（本轮未闭合 1 + 存量 6） | `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/design-audit.md` |
| 2026.12.09-docs-norms-conformance | mixed → norm 面 | `aind-norm-audit`（准入时刻实跑） | 不通过：2 通过 / 4 不通过 / 2 待确认；确证 5（本轮新增 2、存量 3） | `dev-notes/feature/2026.12.09-docs-norms-conformance/test-reports/norm-audit.md` |
| 2026.12.09-docs-norms-conformance | mixed → design 面 | `aind-design-audit`（准入时刻实跑；适用性=命中） | 不通过：内容关 5 条不合规（本轮新增上游锚冲突 1 + 括注失准 1 + 页脚版本 3 存量）、待确认 5 | `dev-notes/feature/2026.12.09-docs-norms-conformance/test-reports/design-audit.md` |
| 2026.12.09-checker-consistency | mixed → norm 面 | 准出轮 `aind-norm-audit`（结论已入库，本轮消费） | pass（八维度全 pass，findings 0） | `dev-notes/feature/2026.12.09-checker-consistency/test-reports/norm-audit.md` |
| 2026.12.09-checker-consistency | mixed → design 面 | 适用性判定（`docs/**` 本轮命中 0） | 未命中（skip，非 N/A） | `dev-notes/feature/2026.12.09-checker-consistency/test-reports/design-audit-applicability.md` |
| 2026.12.09-closeout-report-conformance | mixed → norm 面 | 准出轮 `aind-norm-audit`（结论已入库，本轮消费） | pass（八维度全 pass，findings 0） | `dev-notes/feature/2026.12.09-closeout-report-conformance/test-reports/norm-audit.md` |
| 2026.12.09-closeout-report-conformance | mixed → design 面 | 不适用（`docs/**` 本轮命中 0） | 未命中（skip，非 N/A） | `dev-notes/feature/2026.12.09-closeout-report-conformance/README.md`（无 docs 面改动） |

- 内容面审计是**传感器**：结论（含不合规项）全部记入本报告与下列「待登记清单」；本轮门禁的 `content_face` 判定口径 = 审计已跑且结论已记（`gate-rubric.md` §三），finding 去向由台账承接，不据此阻断合并。
- `code` 面按 rubric 记「不适用（无 audit 面）」。

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|----------|--------|----------------|
| I-1 | F | naming 本轮引入 2 处术语对撞（`通道` 同节双义；机器键 `CARRIER` 被标「执行载体」）与词表 §四 新词准入自违约（5 个限定词未登记） | `aind-workitem-register`（待登记，建议 P2 规范类） |
| I-2 | F | naming design 面：`system-model.md` §7 改「承载形态」与 §3 同词异义、§2/§56 旧名未同步（术语收敛未闭合） | `aind-workitem-register`（待登记，与 I-1 同源可并条） |
| I-3 | F | docs-norms 本轮引入 2 条规范面确证：内容面取值闭集两处互指成环；host 内部结构树在规范与 `agents-defaults.yaml` 双写 | `aind-workitem-register`（待登记，P2） |
| I-4 | F | docs-norms design 面：`shared-engine` 新增上游锚把引擎称「carrier 之一」，与 `system-model.md` §3 明文禁令冲突；`norm-ownership` 上游锚括注把「1.2 演化」指向 §10（实为 `compatibility.md` §7） | `aind-workitem-register`（待登记；本轮新增文本，建议下一轮先修） |
| I-5 | F | admission 本轮引入 2 条规范面确证：`AGENTS-workbench.md` 轻量白名单 / 阈值与 `agents-defaults.yaml` 双写（违 §六.5）；同节 `:12` 禁令与 `:13`「超出即必须开」自相矛盾 | `aind-workitem-register`（待登记，P2） |
| I-6 | F | admission `triggers:` 机械信号与 §六.1「触发条件仅 §二 维护」张力；`norm-authoring.md` 细则与根 §六 判据句重复（§六.7 复述边界待裁） | `aind-workitem-register` + `aind-norm-audit` 复核（待人裁） |
| I-7 | F | 存量：`retired-names.yaml` 的 `and-tidy` 项重复 `new` 键（解析错位、两条旧名丢失）；`mode-schema.md` 契约族闭集 §一/§四不一致；`AGENTS-skill.md:12` 官方链接不可达 | `aind-workitem-register`（待登记，P2 规范类） |
| I-8 | F | 存量：技术方案 5 篇「决策摘要 / 章节锚」欠账（F-154）已由本轮 `conform-technical-doc-obligations` 修复入库——design-audit-naming 的对应不合规在合并后树已消解，需下一轮设计审计复核确认 | `aind-design-audit`（下一轮复核） |
| I-9 | F | 存量：`docs/` 6 处页脚版本非产品版本（F-111 同族）与 3 处示例含个人绝对路径 | `aind-workitem-register`（与 F-111 关联，待并条） |
| I-10 | F | naming `test-plan.md` 未逐项引用 R-5..R-7（通过标准由独立验收件承载）——三件套引用完整性口径瑕疵 | `aind-workitem-register`（待登记，P2） |
| I-11 | F | checker 计划表态 `e2e not_needed` 的确认人未具名（"人确认 2026-12-09" 无姓名）——豁免留痕不完整 | 下一轮 `aind-feature-qualify` 补记（P2） |
| I-12 | F | master 存量 5 个 complete change 未归档：`rebuild-article-latest-data` / `reframe-article-misuse` / `rewrite-article-readability` / `add-benchmark-minimal-rerun` / `add-injection-policy-benchmark`（7 天前 complete，无关联分支） | `aind-feature-admit` 下一轮（按归档资格复判，非本批对象） |
| I-13 | F | 台账 `F-148`（暂缓，复议触发点「下一轮规范面改动」）触发点已由 `guard-norm-fact-claims` 命中，但无承接行 → 未纳入本轮关闭归口 | `aind-workitem-close`（单件补关） |
| I-14 | F | 3 个「已合并空载体」分支（converge-inventory-engine / converge-ledger-delivery-chain / converge-session-lifecycle）的本地工作树 / 分支 / 会话残留 | `aind-env-tidy`（载体交接，`no-closeout-object`） |
| I-15 | F | 目标机 `10.126.126.1` 全程不可达（09:03 曾短暂可达）→ 本轮 T2 / target-worktree / ns 回收未执行 | `aind-machine-observe` 只读观测 + 下一轮 admit 重跑 T2（环境类） |
| I-16 | F | 报告体例检查器未按报告类型分派：`check_report_schema.py --type integration --report <本报告>` 套用了 qualify 专有的「步骤表 11 行」「要点 `- 证据：` 行」断言 → integration 报告必然假红（本报告 9 个必填节与 5 张固定列表均与 `reports/integration.md` schema 一致） | `aind-workitem-register`（待登记；与 F-06 同族，检查器覆盖面） |

- 本 skill 只保证每条带去向；**登记动作**交 `aind-workitem-register`（未在本轮执行）、**关闭**由本轮承接反查完成（26 行）。
- 待登记清单中的 I-1..I-7、I-9..I-10 属本轮审计确证/待确认项，建议下一轮先修 I-4（本轮新增文本与上层设计违规）。

## 异常

| 停止点 | 原因 |
|--------|------|
| 集成验证 | T2 未执行：目标机 10.126.126.1 SSH 不可达（G0 就绪门未过），四行记 `not_executed`，不阻断收口；下一轮须重跑 |
| 回收 | 目标机派生对象未收敛：target-worktree 3 / k8s-ns 5 / 镜像 tag 0（目标机不可达），交 `aind-feature-discard` 丙档经入口回收 |
| 归档 | 无报错（17/17 rc=0）；但 master 存量 5 个 complete change 仍未归档（非本批对象，见 I-12） |
| 收口提交与发布 | 无 git 失败；无 `--force` 重推 |
| 检查器 | `check_lifecycle_object_list.py` rc=1 为**存量红**（F-191：冻结 C 实例旧词），非本轮引入、不在 §8.4 三项门禁内，如实透出；`check_report_schema.py --type integration --report` rc=1 为**规则错配假红**（qualify 专有体例规则套用到 integration 报告，见 I-16），节结构面 0 finding |
| 合并 | 5 处冲突全部收敛：2 处语义（人裁）+ 4 类机械（生成物重生成 / 双保留 / 版本取高 / 重命名误判修复） |

## 图例

- 短把手：M = `D:/code/andops`（master worktree 完整路径）。
- 对象类型 / 动作 / 状态闭集见 `skills/_shared/references/lifecycle-object-contract.md` §二 / §三 / §4.2；四态账见 `reclaim-contract.md` §三。
