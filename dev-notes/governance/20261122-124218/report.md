# 集成收口报告 20261122-124218

- 时间：2026-11-22 12:42:18
- 应用：andops
- 执行入口：M（master worktree，checkout 在 master）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery（调用方未给参数，作用范围声明为全量：本轮待合并对象全集 = 2 个已推送 feature 分支）
- 集成标准版本：references/integration-standards.md 3.1
- entry_fingerprint：worktree = `D:\code\andops`；branch = master（HEAD `9b23154a`，入口时刻）；host = LAPTOP-54A5IK37；session = N/A（dsh 未注入会话标识）。G1 机械面：`git worktree list` / `branch --show-current` 事实核验 checkout=master（退出 0）。

## 要点（先看这里）

- 本轮合并：1 个分支（align-skill-capability-surface，1 个 change）；未合并：1 个（skill-evidence-engine，门禁未过：迭代↔change 双向一致）
- 归档：1 个 change（`skip_specs`，无 spec delta）；收口提交 / 发布：已提交 / 已推送
- 需要你处理 / 异常：无停止级异常。内容面审计（准入时刻 `and-norm-audit`）判出本轮引入 2 确证 + 5 存疑 → 已登记 F-144…F-148；e2e 层为既有 F-131 已知红（待 T2 取证复核，不阻断收口）

> T2 追加注记（2026-11-22 13:09）：集成验证已跑完——部署 / unit / systest 全绿（指纹 `8e11c33c`），e2e 整包 fail 且**复核为 F-131 在册复现**（非本轮引入）；证据 21 件逐件 sha256 回传、T2 隔离树与 `andops-master` ns 已回收。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/align-skill-capability-surface | 2026.11.22-align-skill-capability-surface | align-skill-capability-surface | needed: unit；not_needed: systest / e2e（理由均非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`，`reasons=[]`） | 已合并(--no-ff, `4e67ab75420fb2d611257718808a592f00b63112`，形态 ok) | 成功 |

- 门禁判据：迭代解析（页脚身份锚 `**分支**`）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读段）+ 三件套齐备与互引 + 迭代↔change 双向一致 + G3 测试完整性，由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定。门禁读面：`--dir` 显式指向 feature worktree，`--branch` / `--iteration` 显式给定（[禁止] 以 master 读面判未合并分支）。
- 引擎判定：`allowed=true`、`reasons=[]`、`notes=[]`；`docs_triad` 全 ok；`iteration_binding` ok（携带集 1 change 与迭代清单双向一致，orphans / undeclared 均空）；G3：unit=pass（`evidence_source`：unit/andops、unit/cli 均取自本迭代 `test-reports/latest/`，指纹 `f6a1466`）、systest=skipped、e2e=skipped；静态检查 `shell-syntax`=pass（rc=0，同指纹）。任务完整性报数（`--change align-skill-capability-surface --completeness-only`）：18/18、`incomplete=0`、`verdict=complete`。
- 语义面（`and-feature-assess` 机械映射 + `gate-rubric.md` §三）：`triad_chain` 对齐（R-1…R-6 → D1–D6 → `test-plan.md:11` 覆盖映射 → unit 通过标准）；`evidence_shape` 无矛盾（carrier=shared-runner 与 `deploy/project.yaml:32-36` 一致；计数 andops 639/639、cli 115 pass + 2 skipped 自洽；四件证据指纹同为 `f6a1466`，与判定时刻树一致）；`task_judgment` pass（incomplete=0）；`content_face` pass（准入时刻已调 `and-norm-audit`，结论见「内容面审计」小节）；`waiver` pass（`not_needed` 理由非空且与执行面一致——`deploy/` 零改动、`test_units` 未变，只豁免证据义务）；`machine_pinning_judgment` 无条目。`recommended_disposition=allow`；结合安全红线（入口 master / 远端删除留痕 / 回收无 `--force`）计算 `allowed=true`。
- machine_pinning 摘要（advisory，不进「未合并（原因）」）：`items=[]`、`exempted_changes=[]`——本轮无机器取值条目。
- 引擎 stderr 非阻断提示：`[declaration-root] 未读到 norms\agents-defaults.yaml，回落内置兜底清单`——经核实 master 树上该文件存在（`Test-Path` True），判定取值（unit/andops、unit/cli、shell-syntax）与 `deploy/project.yaml` 声明一致，未影响判定。
- 合并形态：合并前 `worktree_merge_form.py --feature a8f61d68` → `verdict=pending`（退出 0）；`merge --no-ff --no-edit` rc=0（无冲突）；合并后 `--before 9b23154a` 复核 → `verdict=ok`、`merge_sha=4e67ab75`。合并仅本地，发布统一在收口末步（§七）。
- 待合并对象全集说明：第三条本地 feature 分支 `docs-restructure` 与 master 零 diff 且未推送，不构成准入对象（git 状态类自愈面不记入「未合并（原因）」）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.22-align-skill-capability-surface | 全覆盖 | 对齐 | `requirements.md:7-12` R-1…R-6 → `design.md:13-20` D1–D6 → `test-plan.md:11` 覆盖映射；needed 层（unit）通过标准 = 两个 checker 断言及其负例，证据 pass（`latest/unit/{andops,cli}`、`latest/checks/shell-syntax.json`） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| align-skill-capability-surface | 过（unit needed 有证据；systest / e2e not_needed 理由非空） | 已归档（`openspec/changes/archive/2026-11-22-align-skill-capability-surface`） | 不适用（`.openspec.yaml` 声明 `skip_specs`，零 spec delta） | 是 |

- 归档资格【合并后复判】：关联分支已在合并后复判为已并入 master（`merge_form --before` 形态 `ok`、`merge_sha=4e67ab75`）+ change 任务 18/18 完成 + 归档前 `openspec list` 报 `✓ Complete` + `openspec validate --strict` 通过。`openspec archive -y` rc=0；归档以 `-y` 内建 validate 作第二道防线。
- 对以「已合并」身份进入归档的对象，归档前另跑历史形态判定：以 feature 尖端 `a8f61d68` 跑 `worktree_merge_form.py`（合并前 `pending`、合并后 `--before 9b23154a` 复核 `ok`），非 `bypassed` / 退出 2，故归档放行。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: 批次 2026.11.22 skill 产物文本层口径（align-skill-capability-surface）master 收口` | 成功 | T1 结构提交：归档产物（change 移入 `archive/`）+ C 表 admit 行更新随此提交入库；提交仅限本次运行产物（未用 `git add -A`） |
| M | `docs(admit): 集成收口报告骨架 20261122-124218` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |
| M | `docs(ledger): register F-144…F-148`（5 笔）+ `docs(ledger): render 投影对齐事件流（F-140 补偿）` | 成功 | 台账登记独立提交（committer = ledger CLI，非本 skill 收口提交；详见「实施发现」） |

- 收口判定：提交仅限**本次运行产物**（归档移动 + `lifecycle.json` + 报告目录）；工作区另有 `.dsh/.andops-manifest.json`、`norms/business/.andops-norms.json` 两件 M——经核为 EOL（CRLF/LF）归一噪声（`git diff --numstat` 为空、内容零差异），非本次产物，未纳入任何提交。HEAD 领先 `origin/master` → 发布（`push origin master`），与提交解耦。
- 中间事实：台账登记独立提交先行（`9b23154a..712ffef4`一次推送，含 merge 4e67ab75）使远端先行持有合并提交；本 skill 的 T1 结构提交随后在其之上追加，[禁止] `--force` 全程未用。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离树 `master-t2-20261122-124218` @ `origin/master` `9449255d`（detached，不复用共享 master 树）→ 就绪读面 `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零清单零镜像）→ `up --env test --branch master` 幂等建 ns `andops-master`；`warm` 入口未暴露 → 记「不适用」 |
| unit | 已执行 | andops 639/639 pass；cli 115 passed / 2 skipped / 0 failed（carrier=shared-runner 与声明一致）；同指纹 `8e11c33c` |
| integration（系统内） | 已执行 | systest andops 29/29 pass（同指纹 `8e11c33c`） |
| e2e | 已执行(fail) | 整包 fail（`summary.json` status=fail，reason=演练步失败：entry-contract，计数 0/1）：**既有 F-131 在册复现**（entry-contract 组 (17) 沙箱未重新钉入 `EV_ROOT` → 拒跑致 7 条断言红）。本轮分支未触 `deploy/` 面，失败非本轮合并引入；失败不阻断收口，去向 = F-131（待修） |

### T2 执行事实（追加，2026-11-22 13:09）

- 序列按 `verification-pipeline.md` 偏序：`check` → `test --layer unit`（andops / cli 异步，`--async` 取句柄 → `wait --job` → `test --collect` 收证即删 Job）→ `test --layer static`（shell-syntax rc=0，异步三件）→ `build` → `up` → `test --layer systest`（异步三件）→ `test --layer e2e`（入口拒绝 `--async`，整项目一份语义同步执行）。判定只读 `summary.json`，未以 `wait` 退出码作结论。
- 一轮一个证据目录：全部入口调用经同一显式 `EV_ROOT=/root/.andops/worktrees/andops/master-t2-20261122-124218/dev-notes/governance/20261122-124218/evidence` + `EV_LATEST=.` 驱动；四层证据 + 静态检查指纹同为 `8e11c33c532f3036e5339da80e03f9da4734246306ee0d32a55b70cfcbabed8d`（= `9449255d` 树）。
- 收证回传：`evidence/` 原始件 **21 件**（runs 12 + 层与检查 9）回传入库，逐件 sha256 与目标机相等（文件集合与哈希双对账，21/21）；`.handle` 认领件不入库。回传后目标机隔离树 `git status --porcelain -uall` = 0 行。
- T2 隔离树回收：移出证据 + `git restore` 两件工具生成构建产物（`cli/dist/commands.js` / `cli/dist/opencode.js`，cli 测试轮重建，不承载人工改动，判据② 生成物例外）+ 白名单 `git clean -fd -- dev-notes/governance/20261122-124218/evidence`（untracked 证据，回收前已逐件哈希回传验证）→ `git worktree remove` rc=0（无 `--force`），注册消失；`andops-master` ns 由 e2e 演练 recycle 连带回收（kubectl 复核 NotFound）。

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，按 profile `delivery` 全层跑；失败**不阻断收口**，仅出报告驱动新迭代。
- 计划表态的 `systest/e2e not_needed` 只豁免证据义务（T1 / G3），**不继承**到 T2 覆盖（判据 `../../_shared/references/gate-rubric.md` 的 `waiver` 行）。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认，[禁止] 继承计划 `not_needed`。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| - | - | - | - |

### T2 证据门禁

> T2 证据入库前复跑门禁；未落行即视为「未复跑、证据不得入库」。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`；复跑时刻 2026-11-22 13:09（仓库根，无参） |
| `check_norms.py` | rc=0 | 复跑形态 `python skills/_shared/tests/check_norms.py .` → errors=0 / warnings=0；复跑时刻 2026-11-22 13:09（F-63 在册：标准 §8.3 写的 `check_norms.py norms` 形态实测参数错位，本条以规范体系根 `.` 为准） |

## 生命周期对象清单

> C 表（唯一运行清单，权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：源 `dev-notes/feature/2026.11.22-align-skill-capability-surface/lifecycle.json`（qualify 建 15 行 + admit 增 8 行 / 更新 15 行，共 23 行；`check_lifecycle_object_list.py` rc=0；T2 段追加 7 行）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| source-1 | source | `norms/AGENTS-skill.md` + `docs/reference/{mode-matrix,skill-map}.md` + `skills/_shared/references/skill-input-contract.md` + `skills/_shared/tests/{check_norms,check_skill_contracts}.py` + `skills/and-article-validate/SKILL.md` | ephemeral | repo | admit | promoted | promote | - | 随 merge 4e67ab75（--no-ff，形态 ok）入 master | null | null | null |
| commit-1 | commit | a8f61d68b9e6e1e8fd78dd7ba11be6b269976a57 | ephemeral | repo | admit | promoted | promote | - | 分支尖端 a8f61d68 并入 master 4e67ab75（两父 9b23154a + a8f61d68） | null | null | null |
| feature-branch-1 | feature-branch | feature/align-skill-capability-surface | ephemeral | repo | admit | reclaimed | reclaim | - | 本地 `--unset-upstream` rc=0 → `branch -d` rc=0（was a8f61d68）；未用 `-D` / `--force` | null | null | null |
| remote-ref-1 | remote-ref | origin/feature/align-skill-capability-surface | ephemeral | repo | admit | reclaimed | reclaim | - | `push origin --delete` rc=0；`ls-remote --heads` 复核空；尖端 a8f61d68 留痕（远端删除不可回滚） | null | null | null |
| test-evidence-1 | test-evidence | dev-notes/feature/2026.11.22-align-skill-capability-surface/test-reports/ | durable | repo | admit | promoted | promote | - | `latest/unit/{andops,cli}` + `latest/checks/shell-syntax.json` + `runs/` 3 批；随 merge 入 master | null | null | null |
| report-1 | report | dev-notes/feature/2026.11.22-align-skill-capability-surface/test-reports/qualify-report.md | durable | repo | admit | promoted | promote | - | 准出验证报告；随 merge 入 master | null | null | null |
| report-2 | report | dev-notes/feature/2026.11.22-align-skill-capability-surface/test-reports/consistency-report.md | durable | repo | admit | promoted | promote | - | 一致性核对报告（可复核 CRITICAL 0）；随 merge 入 master | null | null | null |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.22-align-skill-capability-surface/ | durable | repo | admit | promoted | promote | - | 三件套 + README（`docs_triad` 全 ok）；随 merge 入 master | null | null | null |
| active-change-1 | active-change | align-skill-capability-surface | ephemeral | repo | admit | archived | archive | - | `openspec archive` rc=0 → `changes/archive/2026-11-22-align-skill-capability-surface`（skip_specs） | null | null | null |
| generated-file-1 | generated-file | `.dsh/skills`（本轮镜像 4 件 + 1 件） | ephemeral | repo | admit | kept | report | - | 副本已随分支提交入库（`local_copy_sync` mirrored 4 / 1；`check_skill_copy_sync` 0 处不一致），不属可回收生成物 | null | null | null |
| local-worktree-1 | local-worktree | `D:/code/andops/.agents/worktrees/align-skill-capability-surface` | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 2 白名单：仅忽略目录 `skills/_shared/__pycache__/`（5 件，tracked=0，F-64 判据① 例外）；`git worktree remove` rc=0（无 `--force`）；前置 = 会话已归档；注册与目录均消失 | null | null | null |
| target-worktree-1 | target-worktree | `/root/.andops/worktrees/andops/feature/align-skill-capability-surface` | ephemeral | machine | admit | reclaimed | reclaim | - | 通道 2 白名单（F-64 判据① 例外，tracked=0）：`cli/node_modules` 248 件 / `__pycache__` 84 件（7 目录）/ `.pytest_cache` 5 件；`git worktree remove` rc=0（无 `--force`）；注册消失 + 目录不存在 | null | null | null |
| k8s-ns-1 | k8s-ns | andops-feature-align-skill-capability-surface | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 `recycle --env test --branch feature/align-skill-capability-surface`：已回收=1；kubectl 复核 NotFound | null | null | null |
| image-tag-1 | image-tag | 无（零工作负载，空镜像清单） | ephemeral | machine | admit | not_applicable | - | - | 零工作负载项目无应用镜像；`recycle` 镜像候选为空集 | null | 零工作负载项目无应用镜像 | deploy/project.yaml 空镜像清单 |
| session-1 | session | session-42b072e7-f474-4420-918d-ad6c39cfd17d | ephemeral | host | admit | archived | archive-session | - | `archive_session`（wait_cleanup_ms=30000）返回「已归档」；检出清理 = retained（分支始终保留，只陈述状态，不作工作树已删证据） | null | null | null |
| master-commit-1 | master-commit | 4e67ab75420fb2d611257718808a592f00b63112 | durable | repo | admit | kept | promote | - | merge --no-ff：两父 9b23154a + a8f61d68；`worktree_merge_form.py --before` verdict=ok | null | null | null |
| t2-worktree-1 | target-worktree | /root/.andops/worktrees/andops/master-t2-20261122-124218 | ephemeral | machine | admit | reclaimed | reclaim | - | T2 隔离 detached 树 @ origin/master 9449255d；`git restore` 两件工具生成构建产物（判据② 生成物例外）+ 白名单 `git clean` 证据；`worktree remove` rc=0（无 --force）；注册消失 + 目录不存在 | null | null | null |
| k8s-ns-2 | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | e2e 演练自闭环 `recycle --env test --branch master` 连带回收；kubectl 复核 NotFound | null | null | null |
| job-t2-1 | job | andops-unit-andops-8e11c33c | ephemeral | machine | admit | reclaimed | collect | - | unit/andops pass（639/639，指纹 8e11c33c）；收证后即删 Job | null | null | null |
| job-t2-2 | job | andops-unit-cli-8e11c33c | ephemeral | machine | admit | reclaimed | collect | - | unit/cli pass（115 + 2 skipped，指纹 8e11c33c）；收证后即删 Job | null | null | null |
| job-t2-3 | job | andops-static-shell-syntax-8e11c33c | ephemeral | machine | admit | reclaimed | collect | - | static/shell-syntax rc=0（指纹 8e11c33c）；收证后即删 Job | null | null | null |
| job-t2-4 | job | andops-systest-andops-8e11c33c | ephemeral | machine | admit | reclaimed | collect | - | systest/andops pass（29/29，指纹 8e11c33c）；收证后即删 Job | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/skill-evidence-engine | 2026.11.22-skill-evidence-engine | make-fingerprint-scheme-comparable, closeout-evidence-chain, ledger-write-chain, make-copy-sync-visible, fix-completeness-named-phantom | needed: unit；not_needed: systest / e2e（理由非空） | 分支绑定违规：`iteration_binding` 双向不一致（5 个 change 全部同时报「孤儿 change」+「声明了没做」）——迭代 README 页脚 `**change 清单**` 用顿号分隔（`dev-notes/feature/2026.11.22-skill-evidence-engine/README.md:10`），而门禁引擎只按 `[,，]` 切分（`skills/_shared/worktree_merge_check.py:182`），整行被解析成 1 个条目与 5 个携带 change 无法对齐；fail-closed 不合并 |

- 门禁引擎其余判定：`allowed=false`、`docs_triad` 全 ok、G3 unit=pass（取该迭代 `test-reports/latest/` 证据）、静态 `shell-syntax`=pass；`machine_pinning` 3 条（均 dated=false，`exempted_changes=[]`，advisory 不入阻断）。阻断项仅 `iteration_binding`。
- **重验指引块（引擎 `reverify` 原样透传；回 `and-feature-qualify` 重验的交接基座）**：

```json
{
  "reverify": {
    "expected_fingerprint": "4115d07839b1333fe52611fbf8048f05c64b7de8c36558b3f4c26f5d02214b95",
    "needed_layers": {
      "unit": [
        "andops",
        "cli"
      ]
    },
    "machine_pointer": "101",
    "master_ahead_commits": 0
  }
}
```

- 交接说明：该块不是豁免通道。修复方向 = 迭代 README 的 change 清单改用`,`（或`，`）分隔，随即在 feature worktree 复跑门禁重验；`expected_fingerprint` 与 `needed_layers` 直接取块内值，[禁止] 手工转录或重算。台账承接：两本台账中 12 行 `承接:` 指向 `2026.11.22-skill-evidence-engine/...`，随该分支未合并继续保持「已派发」状态，本轮不关闭。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.22-align-skill-capability-surface | norm | and-norm-audit（准入时刻执行，入口 = feature worktree，只读） | 脚本面全绿：`check_norms.py .` rc=0（14 项 / 0 errors / 0 warnings，含本轮新增 skill-count-consistency）、`check_skill_contracts.py` rc=0（I1–I8 + 本轮新增 I6d，0 处命中）；语义面八维度 **通过 2 / 不通过 2 / 待确认 4**，本轮引入 7 项（确证 2 + 存疑 5），既有确证 0 | 结论内联本报告（审计未独立落盘，模板只定结构不规定路径） |

- 确证 2 项：① `skills/_shared/references/skill-input-contract.md:12` 的「缓解条款」判据外指 `norms/AGENTS-skill.md` §三，但 §三不含该条款（可执行判据仅存于 I6d 硬编码）；② `skill-input-contract.md:42` 与 `norms/AGENTS-skill.md:42` 逐字重复「参数解析段」判据，而两文件均声明契约「不承载判据」。
- 存疑 5 项：文章校验 skill 路径形态与基准声明并存；计数示例止于 17（实到 28）；两文档页脚「最后更新」未随正文改动；计数断言硬编码 `docs/reference/mode-matrix.md` 路径（分发副本误伤）；契约 :12 模态词未用方括号标记。
- 去向：确证 + 可登记项已登记 F-144…F-148（见「实施发现」）；`code` 面无独立审计面（本轮 diff 命中 `norms/` 与 `docs/reference/`，故路由 `norm` 而非 `code`）。

## 实施发现（带去向）

| 发现 | 来源 | 去向 |
|------|------|------|
| 缓解条款判据外指缺位（§六.4 引用方向条件不成立） | 准入时刻 `and-norm-audit` | 已登记 `F-144`（P2，待修）→ `relocate-input-note-rule` |
| 参数解析段判据双副本（§六.7 主题单一权威） | 同上 | 已登记 `F-145`（P2，待修）→ `dedupe-input-contract-judgments` |
| 计数断言硬编码 `mode-matrix` 路径与措辞（分发副本误伤） | 同上 | 已登记 `F-146`（P2，待修）→ `generalize-skill-count-assertion` |
| 文章校验 skill 路径形态 / 基准声明 / 文件承诺三者并存（存疑待判） | 同上 | `F-147`（P2，暂缓；复议触发点 = `and-article-validate` 下一轮改动时复核） |
| 计数示例止于 17、两文档页脚「最后更新」滞后 | 同上 | `F-148`（P2，暂缓；复议触发点 = 下一轮规范面改动顺手修） |
| 台账承接反查：align 迭代无 `承接:` 行 | 两本台账全量检索 | 无需关闭（`F-144…F-148` 为本轮新登记；`2026.11.22-skill-evidence-engine` 的 12 行承接保持「已派发」） |
| e2e 层既有 F-131（entry-contract 组 (17) 7 条红） | 上游在册 + T2 待复核 | 已在册 `F-131`（P1，待修），T2 若复现仅记账不阻断 |

## 异常

| 停止点 | 原因 |
|--------|------|
| - | 无停止级异常（无合并冲突 / 无 git 写失败 / 无形态异常 / 未收到显式中断） |

## 图例

- 短把手：M = `D:\code\andops`（master worktree 完整路径）。

**最后更新**：2026-11-22
**版本**：1.1（T2 追加：集成验证四行填实 + T2 执行事实 + 证据门禁 + C 表 7 行；T1 判定未改写）
