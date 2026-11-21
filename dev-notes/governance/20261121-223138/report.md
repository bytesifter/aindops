# 集成收口报告 20261121-223138

- 时间：2026-11-21 22:31:38
- 应用：andops
- 执行入口：M（master worktree，checkout 在 master）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery（调用方未给参数，作用范围声明为全量：本轮待合并对象全集 = 1 分支）
- 集成标准版本：references/integration-standards.md 3.1
- entry_fingerprint：worktree = `D:\code\andops`；branch = master（HEAD `f33f3600`，入口时刻）；host = LAPTOP-54A5IK37；session = N/A（宿主不支持会话映射）。G1 机械面：`git worktree list` / `branch --show-current` 事实核验 checkout=master；gate 引擎会话参数宿主未注入，按降级记法 `N/A（dsh 不支持 会话标识注入）`。

## 要点（先看这里）

- 本轮合并：1 个分支（批次 2026.11.20 三 change：upgrade-session-delete-channel / converge-unclean-target-worktree-reclaim / defer-fingerprint-exclude-face）；未合并：0 个
- 归档：3 个 change；收口提交 / 发布：已提交 / 已推送
- 需要你处理 / 异常：无停止级异常；1 条会话归档被宿主拒绝（`session-663e6b84`，归档域无此会话的 cache 幽灵记录，F-95 同族在册，交 discard / tidy 兜底）；台账关闭 2 条（F-38 / F-94），实施发现登记 1 条（目标机基线裁决，F-141）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/reclaim-and-fingerprint-scope | 2026.11.20-reclaim-and-fingerprint-scope | upgrade-session-delete-channel, converge-unclean-target-worktree-reclaim, defer-fingerprint-exclude-face | needed: unit；not_needed: systest / e2e（理由均非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `f6f0e668afb3324ec5eea74d88ef260d5357aafa`，形态 ok) | 成功 |

- 门禁判据：迭代解析（页脚身份锚 `**分支**`）+ 计划表态（` ```test-stances ` 机器读段）+ 三件套齐备与互引 + 迭代↔change 双向一致 + G3 测试完整性，由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定。门禁读面：`--dir` 显式指向 feature worktree，`--branch` / `--iteration` 显式给定。
- 引擎判定：`allowed=true`、`reasons=[]`；`docs_triad` 全 ok；`iteration_binding` ok（携带集 3 change 与声明清单双向一致，无孤儿 / 无声明未做）；G3：unit=pass（evidence_source：unit/andops、unit/cli 均取自本迭代 `test-reports/latest/`，指纹 `1fbc8849`）、systest=skipped、e2e=skipped；静态检查 shell-syntax=pass。任务完整性报数（`--change` 逐个）：14/14、12/12、20/20，无未完成任务。
- 语义面（`and-feature-assess` 机械映射 + gate-rubric §三）：triad_chain 对齐（R-3/R-4/R-5 → 契约守卫与 `test_session_ops_wiring.py` unit 证据；R-6/R-7/R-8 → `drill-reclaim.md` 演练判据与台账关闭依据，见「三件套语义对齐」）；evidence_shape 无矛盾（carrier=shared-runner 与 `deploy/project.yaml` 声明一致、计数自洽 639+117、指纹与判定时刻树一致）；task_judgment 不适用（incomplete=0）；content_face 命中面=code（本轮 diff 无 norms / articles / 设计文档面）→ 记「不适用（无 audit 面）」；waiver 成立（not_needed 理由非空且与零工作负载执行面一致，只豁免证据义务）。`recommended_disposition=allow`；结合安全红线（入口 master / 远端删除留痕 / 回收无 force）计算 `allowed=true`。
- machine_pinning 摘要（advisory，不进「未合并（原因）」）：1 条——`converge-unclean-target-worktree-reclaim` `proposal.md:9`（dated=false）；`exempted_changes=[]`。语义判定归 `AGENTS-deploy.md` §九三态口径。
- 引擎 stderr 非阻断提示：`[declaration-root] 未读到 norms\agents-defaults.yaml，回落内置兜底清单`——经核实 master 与 feature worktree 均存在该文件（`Test-Path` 均 True），判定取值（unit/andops、unit/cli、shell-syntax）与 `deploy/project.yaml` 声明一致，未影响判定。
- 合并形态：合并前预检 `pending`（退出 0）；合并后 `--before` 复核 `verdict=ok`、`merge_sha=f6f0e668`；合并仅本地，发布统一在收口末步（§七）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.20-reclaim-and-fingerprint-scope | 全覆盖 | 对齐 | `requirements.md:8-13` R-3/R-4/R-5 → 设计「delete_session 通道 + 批量授权 + session-live 重试口径」→ `test-plan.md:10,29` 覆盖映射到契约守卫与 unit 通过标准（证据 pass）；R-6/R-7/R-8 → `test-plan.md:30-31` 映射到演练判据与台账关闭依据（`drill-reclaim.md` §三判据全满足、F-38 关闭依据成立） |

- R-1 / R-2 已撤出（`requirements.md:33-38`，去向 `defer-fingerprint-exclude-face` + F-93 / F-79 回池），不参与链覆盖判定。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| upgrade-session-delete-channel | 过(unit needed 有证据；systest/e2e not_needed 理由非空) | 已归档（`archive/2026-11-21-upgrade-session-delete-channel`） | 不适用（change 声明 `skip_specs: true`） | 是 |
| converge-unclean-target-worktree-reclaim | 过(同上) | 已归档（`archive/2026-11-21-converge-unclean-target-worktree-reclaim`） | 不适用（`skip_specs: true`） | 是 |
| defer-fingerprint-exclude-face | 过(同上) | 已归档（`archive/2026-11-21-defer-fingerprint-exclude-face`） | 不适用（`skip_specs: true`） | 是 |

- 归档资格【合并后复判】：关联分支已合并 master（`merge-base` 形态 `ok`）+ 任务完整性 0 未完成 + `openspec list` 三 change 均 `✓ Complete`；归档以 feature 尖端 `839057fc` 跑历史形态判定 `verdict=ok`。`openspec archive -y` rc=0 ×3，validate（archive 内建）作第二道防线通过。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: 批次 2026.11.20 三 change（reclaim-and-fingerprint-scope）master 收口` | 成功 | T1 结构提交：归档产物 + C 表 admit 行更新随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261121-223138` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档移动 + `lifecycle.json` + 报告目录），未用 `git add -A`；HEAD 领先 `origin/master` → 发布（push origin master），与提交解耦；台账关闭 / 实施发现登记由 ledger CLI 独立提交（见要点）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离树 `master-t2-20261121-223138` @ `origin/master` `9988edd9`（detached，不复用共享 master 树）→ G0 `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零清单零镜像）→ `up --env test --branch master` 幂等建 ns `andops-master`；`warm` 入口未暴露 → 记「不适用」 |
| unit | 已执行 | andops 639/639 pass；cli 115 passed / 2 skipped / 0 failed（carrier=shared-runner 与声明一致）；同指纹 `54eb1bdb` |
| integration（系统内） | 已执行 | systest andops 29/29 pass（同指纹 `54eb1bdb`） |
| e2e | 已执行(fail) | 整包 fail——演练步 `entry-contract` 红（`pass=230 fail=7 skip=0`）：**已知缺陷 F-131 在册复现**（测试面 `:1098` unset EV_ROOT 后组 (17) 未重新钉入沙箱 → 入口对合成分支 fail-closed 拒跑；根因定位见今晨轮报告 `20261121-104500`）。本轮分支未触 deploy 面、失败非本轮合并引入；失败不阻断收口，去向 = F-131（待修，`entry-contract` 组沙箱钉入修复） |

### T2 执行事实（追加，2026-11-21 23:10）

- 序列按 `verification-pipeline.md` 偏序：`check` → `test --layer unit`（andops / cli 异步，`--async` 取句柄 → `wait --job`（显式 `--branch master`，F-99 口径）→ `test --collect` 收证即删 Job）→ `test --layer static`（shell-syntax rc=0，异步三件）→ `build` → `up` → `test --layer systest`（异步三件）→ `test --layer e2e`（**入口拒绝 `--async`**：整项目一份语义同步执行，exit 0 但 summary 判 fail）。判定只读 `summary.json`，未以 wait 退出码作结论。
- 一轮一个证据目录：全部入口调用经同一显式 `EV_ROOT=/root/.andops/worktrees/andops/master-t2-20261121-223138/dev-notes/governance/20261121-223138/evidence` + `EV_LATEST=.` 驱动；四层证据 + 静态检查指纹同为 `54eb1bdbc591034a1db847ab702683e415eff0aff1787cd3bae7b523ff1af5af`（= `9988edd9` 树）。
- e2e 取证：整包 fail 后经同一入口动词复跑一次取全量输出定位（新增 `runs/20261121-225851-54eb1bd/e2e/summary.json`，与首跑同判 fail）；另按只读取证直跑契约脚本确认红项分布（pass=230 fail=7，全落 F-131 所述组 (17)），未产生新的层证据。
- 收证回传：`evidence/runs/` 原始件 22 件（runs 13 + 层 summary/report 9）回传入库，逐件 sha256 与目标机相等（副本唯一性成立；`.handle` 认领件不入库）；回传后目标机隔离树 `git status --porcelain -uall` = 0 行。
- T2 隔离树回收：移出证据 + `git restore` 两件工具生成构建产物（`cli/dist/commands.js` / `cli/dist/opencode.js`，cli 测试轮重建，不承载人工改动，判据② 生成物例外）+ 白名单 9 目录 336 件（tracked=0，判据① 例外）→ `worktree remove` rc=0（无 `--force`），注册消失；`andops-master` ns 由 e2e 演练 recycle 连带回收（kubectl 复核 NotFound）。

### T2 豁免（独立人工确认）

> 未落行即视为「未豁免、按 profile 全跑」。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| - | - | - | - |

### T2 证据门禁

> T2 证据入库前复跑门禁；未落行即视为「未复跑、证据不得入库」。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`；复跑时刻 2026-11-21 23:08（仓库根，无参） |
| `check_norms.py` | rc=0 | 复跑形态 `python skills/_shared/tests/check_norms.py .` → errors=0 / warnings=0；**注**：标准 §8.3 写的 `check_norms.py norms` 形态实测 rc=1（参数错位，F-63 在册），本条以规范体系根 `.` 为准并留痕，与今晨轮 `20261121-104500` 同口径 |

## 生命周期对象清单

> C 表（唯一运行清单，权威 = `lifecycle-object-contract.md` §四）：源 `dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/lifecycle.json`（qualify 建 13 行 + admit 增 5 行 / 更新 10 行）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| source-1 | source | D:/code/andops/.agents/worktrees/reclaim-and-fingerprint-scope | ephemeral | repo | qualify | promoted | promote | - | 随 merge f6f0e668（--no-ff，形态 ok）入 master | null | null | null |
| feature-branch-1 | feature-branch | feature/reclaim-and-fingerprint-scope | ephemeral | repo | qualify | reclaimed | reclaim | - | 本地 --unset-upstream + branch -d rc=0（was 839057fc）；远端 push --delete rc=0 + ls-remote 复核消失 | null | null | null |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/reclaim-and-fingerprint-scope | ephemeral | machine | qualify | reclaimed | reclaim | - | 通道 2 白名单 9 目录 337 件 tracked=0（判据① 例外 F-64）；worktree remove rc=0 无 --force；空壳父目录已删 | null | null | null |
| k8s-ns-1 | k8s-ns | andops-feature-reclaim-and-fingerprint-scope | ephemeral | machine | qualify | reclaimed | reclaim | - | 入口 recycle rc=0：已回收=1（删除并复核消失） | null | null | null |
| job-1 | job | andops-unit-andops-1795188653 | ephemeral | machine | qualify | reclaimed | collect | - | unit/andops pass（538/538，指纹 901f4ce）；收证后即删 Job | null | null | null |
| job-2 | job | andops-unit-cli-1795188728 | ephemeral | machine | qualify | reclaimed | collect | - | unit/cli pass（115+2skip，指纹 901f4ce）；收证后即删 Job | null | null | null |
| job-3 | job | andops-static-shell-syntax-1795188874 | ephemeral | machine | qualify | reclaimed | collect | - | static/shell-syntax rc=0；收证后即删 Job | null | null | null |
| test-evidence-1 | test-evidence | dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/test-reports/ | durable | repo | qualify | promoted | promote | - | 随 merge f6f0e668 入 master | null | null | null |
| commit-1 | commit | 6ed96a3801a96060b1ab790bc6a555bbba33baf7 | ephemeral | repo | qualify | promoted | promote | - | 分支最终尖端 839057fc 并入 master（6ed96a38 为撤出轮前中间尖端） | null | null | null |
| active-change-1 | active-change | defer-fingerprint-exclude-face | ephemeral | repo | qualify | archived | archive | - | archive/2026-11-21-defer-fingerprint-exclude-face（skip_specs） | null | null | null |
| active-change-2 | active-change | upgrade-session-delete-channel | ephemeral | repo | qualify | archived | archive | - | archive/2026-11-21-upgrade-session-delete-channel（skip_specs） | null | null | null |
| active-change-3 | active-change | converge-unclean-target-worktree-reclaim | ephemeral | repo | qualify | archived | archive | - | archive/2026-11-21-converge-unclean-target-worktree-reclaim（skip_specs） | null | null | null |
| report-qualify | report | dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/test-reports/qualify-report.md | durable | repo | qualify | promoted | promote | - | 随 merge f6f0e668 入 master | null | null | null |
| remote-ref-1 | remote-ref | origin/feature/reclaim-and-fingerprint-scope | ephemeral | repo | admit | reclaimed | reclaim | - | push origin --delete rc=0；尖端 839057fc 留痕（远端删除不可回滚） | null | null | null |
| session-1 | session | session-ab45186e-9ced-47d8-b75e-c47e95a2da4d | ephemeral | host | admit | archived | archive-session | - | archive_session 已归档（wait_cleanup_ms=30000）；检出清理 unknown（分支始终保留） | null | null | null |
| session-2 | session | session-663e6b84-fbfd-4c29-a0e2-f926dc64f091 | ephemeral | host | admit | blocked | archive-session | delete-session | 归档拒绝（session/not-found：归档域无此会话，cache 幽灵记录 F-95 同族在册）→ 按宿主归档域判「不存在」，工作树删除前置据此满足 | blocked-host | null | null |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/reclaim-and-fingerprint-scope | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 2 白名单 6 目录 85 件 tracked=0；worktree remove rc=0；前置 = 会话已归档或不存在 | null | null | null |
| master-commit-1 | master-commit | f6f0e668afb3324ec5eea74d88ef260d5357aafa | durable | repo | admit | kept | promote | - | 两父 f33f3600 + 839057fc；merge_form --before verdict=ok | null | null | null |
| k8s-ns-2 | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | T2 up 建 ns；e2e 演练 recycle 连带回收，kubectl 复核 NotFound | null | null | null |
| t2-worktree-1 | target-worktree | /root/.andops/worktrees/andops/master-t2-20261121-223138 | ephemeral | machine | admit | reclaimed | reclaim | - | detached @ origin/master 9988edd9；证据回传 22 件逐件 sha256 相等后移出；白名单 9 目录 336 件 tracked=0；worktree remove rc=0 无 --force | null | null | null |
| report-admit-1 | report | dev-notes/governance/20261121-223138/report.md | durable | repo | admit | created | report | - | 本报告（T1 骨架 + T2 追加） | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| - | - | - | - | - |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.20-reclaim-and-fingerprint-scope | mixed（命中面=code） | 无（code 面无独立审计能力） | 不适用（无 audit 面，判据 gate-rubric §三 code 行：本轮 diff 仅 skills/ + .dsh 副本 + openspec 工作台 + dev-notes，无 norms / articles / 设计文档面改动） | - |

- 页脚声明 `mixed`，按命中面路由：merge-base `b18e6d33`..feature 的 diff 命中面仅 code → 无可调用审计面；`norm` / `article` / `design` 面均未命中。

## 实施发现（带去向）

| 发现 | 来源 | 去向 |
|------|------|------|
| 目标机基线落后使乙档 `-d` 判据失效（`branch -d` 对「已并入本地 master」的 ref 拒绝），须裁决「回收前刷新目标机基线」或「乙档判据改对本地 master + SHA 留痕」 | `drill-reclaim.md` §四.1（qualify 轮移交 admit 归口） | 本轮登记 `F-141`（and-workitem-register，独立提交） |
| 治理报告对象清单消费时须逐条复验（快照过期属常态） | `drill-reclaim.md` §四.2 | 无新缺口：本轮已逐条复验（目标机 3 棵树 / 2 条 ref 均幂等命中「已不存在」），消费纪律既有 |
| 一树多 change 与 `AGENTS-openspec.md` §六互斥（批次派发形态） | `drill-reclaim.md` §四.4 | 已在册 `F-115`，不重复登记 |
| 会话 cache 幽灵记录（归档域 not-found） | 本轮 C 表 session-2 | 已在册 `F-95` 同族，交 discard / tidy 兜底 |

## 异常

| 停止点 | 原因 |
|--------|------|
| - | - |

## 图例

- 短把手：M = `D:\code\andops`（master worktree 完整路径）。

**最后更新**：2026-11-21
**版本**：1.1（T2 追加：集成验证四行填实 + T2 执行事实 + 证据门禁 + C 表两行；T1 判定未改写）
