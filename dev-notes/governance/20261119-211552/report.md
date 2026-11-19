# 集成收口报告 20261119-211552

- 时间：2026-11-19 21:15:52
- 应用：andops（DSH 装配面，`project_id_source=dsh`）
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 1 个分支（`feature/split-skills-single-mode` 承载 5 change），未合并 0 个；门禁机械面 `allowed=true`，语义面 `recommended_disposition=block`（waiver — unit 表态与执行面矛盾），按用户 2026-11-19 裁定「记账后继续合并」放行并留痕。
- 归档 5 个 change；T1 结构 / 补回 / 台账 / 骨架共 6 个提交均已推送（`origin/master` = 报告骨架提交）；回收：远端分支、本地工作树、本地分支、目标机工作树、feature ns 全到终态；工作树无归属会话（`not_applicable`）。
- 需要你处理 / 异常：F-103（localenv 声明键三处不一致，项目声明被静默忽略）、F-104（活跃面旧名残留 + checker 扫描面缺口）、F-105（准出静态检查 runs 未回传，本轮 manual 补回）、F-106（示例动作段与计数残留）。
- 追加（T2）：隔离树 `master-t2-20261119-211552` @ `16f82241` 三层全跑且全绿（unit 520/520 + cli 115+2skip / systest 29/29 / e2e pass），指纹同为 `5cd9b6a8`；21 文件证据回传入库（集合 / sha256 双向 21/21、目标树 status 0）；T2 隔离树与 `andops-master` ns 均已回收。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/split-skills-single-mode | 2026.11.19-skill-independence | split-skills-single-mode、refactor-harvest-three-layer、move-version-placeholder-to-docs、author-skill-map、add-iteration-draft | 三层全 `not_needed`（unit / systest / e2e 各带非空理由）+ 声明静态检查 shell-syntax | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 机械过（`allowed=true`）；语义 `block` 经用户裁定放行 | 已合并(--no-ff, `8c60c3377826285d535511e340f335b45d87a8b3`，形态 ok) | 成功（qualify 已推 feature 尖端 `ba110412`；合并后远端分支已删） |

- 门禁判据：迭代声明制（页脚 `**批次**` + `**change 清单**`）+ 计划表态（`test-plan.md` 的 ` ```test-stances ` 段）+ 三件套齐备与互引（`AGENTS-docs.md` §1.8）+ 迭代↔change 双向一致（`AGENTS-openspec.md` §六）+ G3 证据兑现，由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定。
- 门禁机械面（准入时刻 `--dir` = 待判 feature worktree、`--branch` = `feature/split-skills-single-mode`、显式 `--iteration` = `2026.11.19-skill-independence`）：`allowed=true`、`reasons=[]`、`per_layer` 三层 `skipped`（三层全 `not_needed` 且理由非空 = 显式豁免）、`per_check` shell-syntax=`pass`、`docs_triad` 四项全 `ok`、`iteration_binding.status=ok`（携带集 5 项 ↔ 清单 5 项，orphans / undeclared 空）、`task_completeness` split 20/20（另四条经 `--completeness-only`：harvest 10/10、placeholder 11/11、skill-map 9/9、draft 8/8——本轮勾 3.1）、`plan_source` = 本迭代、`machine_pinning.items=[]`。
- **显式 `--iteration` 的由来（F-02 在册）**：首次仅传 `--branch` 时引擎判 `iteration_status=missing`（迭代目录名 `skill-independence` 与分支后缀 `split-skills-single-mode` 不同源），计划与证据全落空、`allowed=false`；按标准 §三「显式给 `--branch` / `--iteration`」重判为绿。事实基座：`gate.json`。
- 门禁未过的语义面（`and-feature-assess`，原始件 `assess.json`）：`recommended_disposition=block`，唯一 fail 为 `waiver`——unit `not_needed` 理由「无运行时代码改动」与执行面矛盾（本批含脚本迁移 R095-R099 与 `config.ps1` 声明键读取变更，且三处键名互不一致；详见 F-103）。
- **用户裁定留痕**：2026-11-19 21:15，用户选择「记账后继续合并（以用户指令覆盖门禁）」；本 skill 据此计算 `allowed=true`，并把两处缺陷登记 F-103 / F-104（另 F-105 / F-106 为执行与审计发现）。裁定不改变「计划表态 / 证据义务 / T2 覆盖」的既有语义。
- 合并前置与形态：`worktree_merge_form.py` precheck `verdict=pending`（退出 0，before=`a6d4fbe8`、feature=`ba110412`）；合并后 `verdict=ok mode=postmerge`（merge_sha=`8c60c337`，first_parent=`a6d4fbe8`、second_parent=`ba110412` 两父对齐全），非 `bypassed` / `invalid`。

| gate | status | 来源 | 理由 |
|------|--------|------|------|
| 机械面（引擎字段） | pass | `worktree_merge_check.py`（`gate.json`） | `allowed=true`；`docs_triad` 四项 ok；`iteration_binding` ok；shell-syntax pass |
| triad_chain | pass | `requirements.md:13-20` / `design.md` D1..D6/D8 / `test-plan.md:13-44` | R-1..R-8 逐项落决策与可判定验收；三层豁免各带非空理由，静态守卫为验收面，链无缺口 |
| evidence_shape | pass | `test-reports/latest/checks/shell-syntax.json` | rc=0、指纹 `fd7b80c` 与待合并树一致；三层豁免不产证据义务，无形状矛盾 |
| task_judgment | pass | 五条 change `tasks.md` + `qualify-report.md:13` | 4 条 complete；draft 7/8 的未完成项 3.1 为 master 侧台账回写，人判放行并承接至本轮（本轮已勾选） |
| content_face | pass | 迭代 `README.md` 的 `**内容面**：norm` | 准入时刻调 `and-norm-audit`，结论见「内容面审计」小节 |
| waiver | **fail** | `test-plan.md:25-27` vs `config.ps1:222` / `and-localenv-clean/SKILL.md:53` / `.dsh/andops.yaml:21` | unit 理由「无运行时代码改动」与执行面矛盾（脚本迁移 + 声明键行为变更）；用户裁定放行 → F-103 |
| machine_pinning_judgment | pass | `machine_pinning` | `items=[]`、`exempted_changes=[]`，不产 finding |

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.19-skill-independence | R-1..R-8 → design D1..D6/D8 → 三层 `not_needed`（各带理由）+ 静态面通过标准（5 个 checker / 28 目录对拍 / 旧名 0 命中） | 对齐 | 每条 R 有对应决策与可判定验收；静态面即可判定面；无「needed 层缺通过标准」缺口。语义复核同时发现静态面覆盖不到声明面与计数（F-103 / F-104 / F-106），不属三件套链缺口 |

- 准入时刻重判（防准出后删文档窗口）：本判定读合并前 feature 尖端 `ba110412` 的三件套实文，与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| split-skills-single-mode | 过（三层 not_needed + shell-syntax） | 已归档（20/20） | 不适用（`skip_specs` 声明，本仓不设 specs） | 是（T1） |
| refactor-harvest-three-layer | 过（同上，同迭代） | 已归档（10/10） | 不适用（`skip_specs`） | 是（T1） |
| move-version-placeholder-to-docs | 过（同上） | 已归档（11/11） | 不适用（`skip_specs`） | 是（T1） |
| author-skill-map | 过（同上） | 已归档（9/9） | 不适用（`skip_specs`） | 是（T1） |
| add-iteration-draft | 过（同上；任务 3.1 本轮勾选） | 已归档（8/8） | 不适用（`skip_specs`） | 是（T1） |

- 归档资格合并后复判：五条 change 的关联分支 `feature/split-skills-single-mode` 已合并 master（merge `8c60c337`）；`openspec validate --strict` 五条均 valid（rc=0）；`openspec archive <change> -y` 五条均 rc=0，产物落 `openspec/changes/archive/2026-11-19-<change>/`；归档后 `openspec list` = 「No active changes found」。
- 归档前历史形态判定：以 feature 尖端 SHA `ba110412` 跑 `worktree_merge_form.py` → 已由本轮 merge 并入（`merge_sha=8c60c337`），非「有祖先关系、无合并提交」形态 → 允许归档。
- 台账关闭复核：D-20（split-skills-single-mode）与 D-01 / D-02 / D-13（add-iteration-draft）随本轮归档按 `ledger-contract.md` §三 关闭为 `已交付`（D-01..D-13 原任务记「已立项」，同轮归档取代）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: split-skills-single-mode master 收口（5 change 归档 + 迭代 C 表）`（`4bbef2a6`） | 成功 | T1 结构提交：归档产物 + 迭代 `lifecycle.json` 按契约 §4.2 闭集重写 |
| M | `docs(admit): 补回准出静态检查原始件（runs 3 批次 6 件）20261119-211552`（`267f8f50`） | 成功 | 证据补回：目标机 `runs/` 未入库件经 `scp` 回传（F-105） |
| M | `docs(ledger): register F-103 F-104 F-105`（`60af42b8`） | 成功 | 台账提交（独立）：register 三处缺陷 |
| M | `docs(ledger): close D-01 D-02 D-13 D-20`（`dbe51bbc`） | 成功 | 台账提交（独立）：归档关闭复核 |
| M | `docs(ledger): register F-106（内容面审计：示例动作段与计数残留）`（`72b15a36`） | 成功 | 台账提交（独立）：内容面审计发现 |
| M | `docs(admit): 集成收口报告骨架 20261119-211552` | 成功 | T1 报告骨架：本报告 + `gate.json` / `assess.json` 入库，T2 只填空与追加 |

- 收口判定：提交仅限**本次运行产物**（归档移动 + 迭代 C 表 + runs 回传 + 台账三批 + 报告 / 两份判定原始件）；[禁止] 裸 `git add -A`，逐路径 add。工作区在提交前无他人代码 / 历史滞留实现混入；本地另清理一处工具生成 `__pycache__`（`skills/and-workitem-ledger/` 空壳，未跟踪忽略物，见「异常」）。
- 发布：合并 + T1 提交后 `rev-list --count origin/master..master` > 0 → 已 `push origin master`（提交与发布解耦判定）。
- 发布能力：`and-version-release` 已按 `move-version-placeholder-to-docs` 退役为文档占位，本仓无版本计划 → `release` 动作 `not_applicable`，不阻塞收口。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离树 `master-t2-20261119-211552` @ `16f82241`（origin/master，detached）→ `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零工作负载零镜像产出）→ `up --env test --branch master` 幂等建 ns `andops-master`；入口未暴露 `warm` 动词 → 记「不适用」 |
| unit | 已执行 | andops 520/520 pass；cli 115 pass + 2 skip（117 cases）/ 0 failed；载体 `shared-runner`；指纹 `5cd9b6a8`；`evidence/unit/{andops,cli}/summary.json`（异步提交 → kubectl 终态确认 → `test --collect` 收证，Job 收证即清） |
| integration（系统内） | 已执行 | systest/andops 29/29 pass；载体 `shared-runner`；指纹 `5cd9b6a8`；`evidence/systest/andops/summary.json` |
| e2e | 已执行 | pass（套件级 1 例；演练步 build / up / check / smoke / recycle×2 / entry-contract 全过，rc=0；指纹 `5cd9b6a8`）；`evidence/e2e/summary.json`；另跑声明静态检查 `checks/shell-syntax.json` rc=0 |

- 集成验证置于收口末步（镜像从推送的代码构建，部署必在推送之后）；按 `delivery` 档三层全跑，[禁止] 继承 feature 计划的 `not_needed`（`integration-standards.md` §3.1）；失败不阻断收口，仅出报告驱动新迭代。
- **T2 执行事实（追加）**：偏序 check → unit → static → build → up → systest → e2e（`unit` 先于构建，`verification-pipeline.md` §一）；一轮一个证据目录——全部入口调用经同一显式 `EV_ROOT=/root/.andops/tmp/andops/admit-20261119-211552/evidence` + `EV_LATEST=.` 驱动，五份 `summary.json`（unit×2 / systest / e2e）与 `checks/shell-syntax.json` 指纹同为 `5cd9b6a8`（= `16f82241` 树）。长动作异步（`--async` 取句柄 → 只读 `kubectl wait` 终态 → `test --collect` 收证），判定只读 `summary.json`，未以退出码作结论。
- **T2 证据回传（追加）**：目标机 `evidence/` 共 24 文件，按留档闭集剔除 3 个 `.handle` 认领锚 → 21 文件经 `scp` 回传入库至 `dev-notes/governance/20261119-211552/evidence/`；三项验收——① 文件名集合相等（21/21）、② 逐件 sha256 相等（21/21）、③ 目标机隔离树 `git status --porcelain -uall` = 0 行。
- **T2 回收（追加）**：隔离树普通 0 行、忽略件按判据① 例外（`.pytest_cache` 40 / `cli/node_modules` 248 / 6 个 `__pycache__` 75，逐目录 `git ls-files` 均 0、`.gitignore` 抽样覆盖）→ `git worktree remove` rc=0（无 `--force`），注册 0 + DIR_GONE；`andops-master` ns 经 e2e 演练末尾 `recycle` ×2 回收，`kubectl get ns` 无 andops ns。
- **T2 偏差（追加）**：① `check --env test --json` 入口无输出（rc=0），改用 `check --json` 得 `{"overall":"pass"}`；② 三件顺序第 2 环用只读 `kubectl wait` 替代 `wait --job`（F-99 在册：`wait` 未列动词表且在 detached 树派生 ns 不符），未发明第二判据；结论仍由 `test --collect` 产出。
- **T2 豁免（追加）**：无跳层——按 `delivery` 档三层全跑（unit / systest / e2e），不继承 feature 计划的三层 `not_needed`（`integration-standards.md` §3.1）；本节无「T2 豁免」行。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无，按 delivery 三层全跑） | — | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-11-19 21:52，`[issue-ledger] OK`（含 F-103..F-106） |
| `check_norms.py` | rc=0 | 2026-11-19 21:52，正确形态 `check_norms.py <仓库根>`（errors=0 / warnings=0；`norms` 子路径为误用形态） |
| `check_lifecycle_object_list.py` | rc=0 | 2026-11-19 21:52，A=26 / B=24 / 9 个实例文件（T2 追加后 29 行） |
| `check_docs.py` / `check_skill_copy_sync.py` | rc=0 / rc=0 | 2026-11-19 21:52，`[docs] OK` / 副本 0 处不一致 |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。落盘 `dev-notes/feature/2026.11.19-skill-independence/lifecycle.json`（T1 22 行 + T2 追加 7 行 = 29 行），`check_lifecycle_object_list.py` rc=0。
>
> **更正（T2 追加）**：T1 本节原记「20 行」为误（阅读压缩行未计入实例数），实为 22 行；T2 追加 7 行后共 29 行，机器读面以 `lifecycle.json` 为准。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| target-wt | target-worktree | /root/.andops/worktrees/andops/feature/split-skills-single-mode | ephemeral | machine | admit | reclaimed | reclaim | null | ssh 直驱 `worktree remove` rc=0；注册 0 + DIR_GONE；path=whitelist（runs 6 件先回传，latest 行尾规范化后 restore） | null | null | null |
| local-wt | local-worktree | D:/code/andops/.agents/worktrees/split-skills-single-mode | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0；注册 0 + 目录消失；前置 = 无归属会话（不存在） | null | null | null |
| feature-branch | feature-branch | feature/split-skills-single-mode | ephemeral | repo | admit | reclaimed | reclaim | null | `--unset-upstream` → `branch -d` rc=0（was ba110412），无 `-D` | null | null | null |
| remote-ref | remote-ref | origin/feature/split-skills-single-mode | ephemeral | repo | admit | reclaimed | reclaim | null | `push origin --delete` → [deleted]；尖端 SHA ba110412（唯一还原线索） | null | null | null |
| k8s-ns | k8s-ns | andops-feature-split-skills-single-mode | ephemeral | machine | admit | reclaimed | reclaim | null | 入口 `recycle --env test --branch feature/split-skills-single-mode`：已回收=1；`kubectl get ns` 无该 ns | null | null | null |
| image-tag | image-tag | 192.168.56.101:5000/andops | ephemeral | machine | admit | not_applicable | reclaim | null | 零工作负载：build 零镜像产出，recycle 镜像候选空集 | null | 候选空集（零工作负载） | policy |
| merge-commit | master-commit | 8c60c3377826285d535511e340f335b45d87a8b3 | durable | repo | admit | created | merge | null | merge --no-ff，形态 ok（两父 a6d4fbe8 / ba110412） | null | null | null |
| tip-commit | commit | ba11041268bad12dea0e81099fa65e3a3db0bd53 | ephemeral | repo | admit | promoted | promote | null | 分支尖端随 merge 入 master | null | null | null |
| active-change-1 | active-change | split-skills-single-mode | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-split-skills-single-mode/（20/20） | null | null | null |
| active-change-2 | active-change | refactor-harvest-three-layer | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-refactor-harvest-three-layer/（10/10） | null | null | null |
| active-change-3 | active-change | move-version-placeholder-to-docs | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-move-version-placeholder-to-docs/（11/11） | null | null | null |
| active-change-4 | active-change | author-skill-map | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-author-skill-map/（9/9） | null | null | null |
| active-change-5 | active-change | add-iteration-draft | ephemeral | repo | admit | archived | archive | null | → archive/2026-11-19-add-iteration-draft/（8/8；任务 3.1 本轮完成） | null | null | null |
| archived-change-1..5 | archived-change | 2026-11-19-{split-skills-single-mode,refactor-harvest-three-layer,move-version-placeholder-to-docs,author-skill-map,add-iteration-draft} | durable | repo | admit | created | archive | null | 五条归档产物随 T1 结构提交入库 | null | null | null |
| test-evidence | test-evidence | dev-notes/feature/2026.11.19-skill-independence/test-reports/ | durable | repo | admit | kept | collect | null | latest/checks（fp fd7b80c）+ 3 批次 runs 6 件（admit 补回，F-105） | null | null | null |
| iteration-docs | iteration-docs | dev-notes/feature/2026.11.19-skill-independence/ | durable | repo | admit | promoted | promote | null | 三件套 + reports + C 表随 merge 入库 | null | null | null |
| job-1 | job | andops-static-shell-syntax-1795091280 | ephemeral | machine | qualify | reclaimed | reclaim | null | 静态检查 Job rc=0 收证即清（TTL 兜底） | null | null | null |
| report-admit | report | dev-notes/governance/20261119-211552/report.md | durable | repo | admit | created | report | null | 本报告（T1 骨架，T2 只追加） | null | null | null |
| t2-worktree | target-worktree | /root/.andops/worktrees/andops/master-t2-20261119-211552 | ephemeral | machine | admit | reclaimed | reclaim | null | detached @ origin/master 16f82241；`worktree remove` rc=0（无 `--force`）；注册 0 + DIR_GONE；path=whitelist（.pytest_cache 40 / cli/node_modules 248 / 6 个 __pycache__ 75，逐目录 tracked=0） | null | null | null |
| t2-k8s-ns | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | null | e2e 演练末尾 `recycle` ×2 → `kubectl get ns` 无 andops ns | null | null | null |
| t2-job-unit-andops | job | andops-unit-andops-5cd9b6a8 | ephemeral | machine | admit | reclaimed | collect | null | unit/andops pass 520/520（fp 5cd9b6a8）；collect 后即清 | null | null | null |
| t2-job-unit-cli | job | andops-unit-cli-5cd9b6a8 | ephemeral | machine | admit | reclaimed | collect | null | unit/cli pass 115 + 2 skip（117 cases；fp 5cd9b6a8）；collect 后即清 | null | null | null |
| t2-job-systest | job | andops-systest-andops-5cd9b6a8 | ephemeral | machine | admit | reclaimed | collect | null | systest/andops pass 29/29（fp 5cd9b6a8）；collect 后即清 | null | null | null |
| t2-job-static | job | andops-static-shell-syntax-1795095436 | ephemeral | machine | admit | reclaimed | reclaim | null | shell-syntax rc=0；同步收证后即清 | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261119-211552/evidence/ | durable | repo | admit | promoted | promote | null | 21 文件回传入库（剔除 3 个 `.handle`）；集合 21/21、sha256 21/21、目标树 status 0 | null | null | null |

- `archived-change-1..5` 在 C 表 JSON 中为逐行实例（此处为阅读压缩一行；机器读面以 `lifecycle.json` 为准）。
- 会话对象：本分支工作树无归属会话（宿主会话列表无该目录）→ 不建行；`handoff` / `archive-session` 记 `not_applicable（无会话）`。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | 本轮唯一待合并对象经机械门禁通过、语义 fail 经用户裁定放行后合并 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.19-skill-independence | norm | `and-norm-audit`（范围收敛至本批改动面：`norms/` 六文件 + 根 `AGENTS.md`） | 确定性 `check_norms.py .` rc=0（errors=0 / warnings=0）；语义 2 处（F-106：`AGENTS-skill.md:22` 示例动作段与计数、`mode-matrix.md:5` 17 vs 28），建议后续 change 修正；不阻断准入（内容面结论供人决策） | 本报告（准入时刻独立重判） |

## 异常

| 停止点 | 原因 |
|--------|------|
| 门禁（语义面） | `waiver` fail（unit 表态与执行面矛盾）+ F-103 声明键不一致 → 语义 `block`；经用户裁定「记账后继续合并」放行，非静默放行 |
| 门禁（迭代解析） | 仅传 `--branch` 时 `iteration_status=missing`（F-02 在册：目录名与分支后缀不同源）；按标准显式 `--iteration` 重判为绿，两次判定均留痕 |
| 准出欠账（已补） | 目标机 `runs/` 3 批次 6 件未回传（F-105）；本轮 `scp` 回传入库并随 T1 提交，回收前完成，未丢件 |
| 本地空壳（已清） | `skills/and-workitem-ledger/` 残留 1 个忽略 `__pycache__`（迁移前编译器产物，未跟踪、可再生）；删除前 `git status -uall` 为空、`git ls-files` 无受跟踪件，按判据① 例外清理后 `check_skill_contracts` 转绿 |
| 回收（目标机树） | 忽略物仅 `skills/_shared/__pycache__/` 1 目录；文件数未及采集（删除前计数命令被本地 shell 展开破坏），按工具生成例外处置 |
| 台账口径 | 任务 3.1 原记「已立项」，因 change 同轮归档，按 `ledger-contract.md` §三 关闭复核记 `已交付`（不一致处在 D-01 行注记） |

## 实施发现与去向

- **F-103（skill / P1 `57 [4,1,4,2,3]`）**：localenv 声明面键三处不一致（实现 `skills.and-localenv` / SKILL.md `skills.and-localenv-clean.*` / 项目 `.dsh/andops.yaml` `skills.and-localenv-govern`），项目声明被静默忽略。去向：`align-localenv-declaration-key`（拟立）。
- **F-104（规范 / P2 `46 [2,2,3,2,3]`）**：活跃面旧名残留 6 文件 + `check_skill_contracts` 扫描面缺口（deploy / cli-templates / 声明面根未覆盖）。去向：`widen-retired-name-scan`（拟立）。
- **F-105（skill / P1 `63 [3,3,4,2,4]`）**：准出侧 `test --layer static` runs 未回传。去向：`wire-qualify-static-runs-return`（拟立）。
- **F-106（规范 / P2 `32 [2,1,1,1,4]`）**：内容面审计发现示例动作段（`manage` vs `provision`）与计数（17 vs 28）残留。去向：`align-norm-counts-and-examples`（拟立）。
- 四条均已以独立台账提交落库（`60af42b8` / `72b15a36`），committer = skill。

## 图例

- 短把手：M = D:/code/andops（master worktree，完整路径只在图例出现一次）。

**最后更新**：2026-11-19
**版本**：0.1

