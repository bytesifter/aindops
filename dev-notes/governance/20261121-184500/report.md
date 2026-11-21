# 集成收口报告 20261121-184500

- 时间：2026-11-21 18:45:00
- 应用：andops
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 1 个分支（4 个 change：`ledger-event-store` / `ledger-query-dispatch` / `repo-volume-budget` / `exempt-legacy-iterations-from-triad-gate`）；无未合并对象。
- 门禁以**人工授权例外（P2）**通过：master 引擎报 6 条**考古层三件套假红**（依据 `AGENTS-docs.md` §1.8「历史迭代目录……不进门禁解析」），分支自带引擎 `allowed=true / reasons=0`；例外由用户逐次授权，见「门禁例外（人工授权）」。
- 归档 4 个 change（`repo-volume-budget` 2 项任务按人判 archive 结转）；台账冲突按方案 A 取分支版（事件流投影），并恢复 master 侧 `F-132` / `D-29` 两条事件。
- 需要你处理：无合并阻塞；T2 预期 e2e 仍因 F-131（组 (17) 沙箱）红，照实记账。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| `feature/ledger-systemization` | `2026.11.20-ledger-systemization` | `ledger-event-store` / `ledger-query-dispatch` / `repo-volume-budget` / `exempt-legacy-iterations-from-triad-gate` | unit `needed`（andops + cli）；systest / e2e `not_needed`（各带非空理由，人确认） | **分支自带引擎**：迭代=ok / R=ok / D=ok / T=ok / 互引=ok；**master 引擎**：R/D/T=missing / 互引=ok（缺项全部来自 2 个考古目录） | 过（**人工授权例外 P2**：分支引擎 `allowed=true`、`reasons=[]`；master 引擎 `allowed=false`、6 条已知假红；归档前 `openspec list` 4 个 change 全 Complete，`repo-volume-budget` 11/13 其中 2 项人判结转） | 已合并（`--no-ff`，`61bbff10`，形态 ok；两父 `ace81527` + `e4230f05`；2 个台账文件冲突按方案 A 取分支版） | 成功（合并前已推 origin；合并后远端分支已删，尖端 `e4230f05`） |

- 门禁判据：迭代解析 + 计划表态（` ```test-stances ` 段）+ 三件套齐备与互引（`docs_triad`）+ 迭代 ↔ change 双向一致（`iteration_binding`）+ G3 测试完整性（计划承诺 → 证据兑现），机械面由 `worktree_merge_check.py` 确定性输出、语义面由 AI 复核。证据寻址：`evidence_source={unit/andops, unit/cli}`，指纹 `0fac1709…` 与树一致；`checks/shell-syntax.json` rc=0 同指纹。
- 三件套的 6 条缺件**不是本迭代缺陷**：两条 reason 组分别指向 `2026-10-24-upgrade-buildkit-and-realign-gc-policy` 与 `2026-11-07-recast-worktree-audit-report-for-human-reading`——前-三件套时代的存量目录，因本迭代 `repo-volume-budget` 的「raw 外置」正当删除其 `test-reports/**/raw/*` 而进入引擎的「路径触及」判定面。铁律「考古不做」+ §1.8「不进门禁解析」⇒ 该 6 条为规范依据下的假红。
- `machine_pinning`（advisory）：本分支 `items=[]`、`exempted_changes=[]`。

### 门禁例外（人工授权，P2）

| 项 | 值 |
|---|---|
| 例外类型 | 机械门禁未过（master 引擎 6 条）而合并 |
| master 引擎判定 | `allowed=false`；`reasons` = 2 个考古目录各缺 `requirements` / `design` / `test-plan` 共 6 条；`docs_triad.requirements/design/test-plan=missing`、`cross_refs=ok` |
| 分支自带引擎判定 | `allowed=true`、`reasons=[]`、`docs_triad` 全 `ok`（由本分支 change `exempt-legacy-iterations-from-triad-gate` 的历史层过滤生效；该 change 随本次合并同批入主干） |
| 判定基座 | 规范依据 `norms/AGENTS-docs.md` §1.8「历史迭代目录（考古收敛产物）……**不进门禁解析**」「与活迭代同构但三件套不造」+「义务随迭代建立、向前生效，存量不追溯」 |
| 授权人 / 时间 | 用户（本会话，2026-11-21 18:3x 明确选择方案 P2） |
| 已知风险 | 打开「分支可自带引擎自我放行」先例；后续每轮须逐次授权，[禁止] 视为默认通道 |
| 机械面处理 | [禁止] 改写机械结论；本表如实并列两个引擎结果，例外记录于本小节与「异常」，不改 `reasons` 文本 |

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| `2026.11.20-ledger-systemization` | requirements 11 项（R-1..R-11）→ design 10 决策 → unit 层通过标准（pytest 全绿 + 两组 checker + 契约守卫）；`test-plan.md` 已补 R-1..R-11 互引 | 对齐 | 三方逐项可追；`cross_refs=ok` 经机械面确认；systest / e2e 的 `not_needed` 各带非空理由且与 `per_layer` 一致 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| `ledger-event-store` | 过（人工授权例外 P2；unit needed / systest+e2e not_needed） | 已归档为 `2026-11-21-ledger-event-store` | 不适用（`.openspec.yaml` 声明 `skip_specs`，零 delta） | 是（T1 结构提交） |
| `ledger-query-dispatch` | 同上 | 已归档为 `2026-11-21-ledger-query-dispatch` | 不适用（`skip_specs`） | 是 |
| `repo-volume-budget` | 同上；**tasks 11/13，2 项经人判按 archive 结转** | 已归档为 `2026-11-21-repo-volume-budget`（`openspec archive` 提示 2 项未完成，`--yes` 依人判放行） | 不适用（`skip_specs`） | 是 |
| `exempt-legacy-iterations-from-triad-gate` | 同上 | 已归档为 `2026-11-21-exempt-legacy-iterations-from-triad-gate` | 不适用（`skip_specs`） | 是 |

- 归档资格在合并**之后**重新求值：4 个 change 关联分支已合并 master，归档前 `openspec list` 报 `✓ Complete`（`repo-volume-budget` 记 `11/13`），`openspec validate --strict` 全部 valid。
- `repo-volume-budget` 的 2 项未完成任务属「外部触发点」（`repo-volume-budget` 4.4 / 5.2），按迭代验证报告的人判口径 archive 结转，结转依据留在 `dev-notes/feature/2026.11.20-ledger-systemization/test-reports/qualify-report.md`。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `Merge branch 'feature/ledger-systemization'` | 成功 | 合并节点 `61bbff10`（两父）；2 个台账文件冲突按方案 A 取分支版 |
| M | `integrate: ledger-systemization master 收口` | 成功 | T1 结构提交：4 个归档移动 + 迭代 `lifecycle.json` admit 更新 |
| M | `docs(admit): 集成收口报告骨架 20261121-184500` | 成功 | T1 报告骨架提交；T2 只填空与追加 |
| M | `docs(ledger): restore F-132 D-29 events` / `docs(ledger): close <编号…>` | 成功 | 台账归口（独立提交，见「台账去向复核」） |

- 收口判定：提交仅限本次运行产物（合并节点、4 个归档移动、`lifecycle.json`、本报告骨架）；`HEAD` 领先 `origin/master` → 发布。
- 冲突处理留痕：`dev-notes/issues.md` / `dev-notes/backlog.md` 两处内容冲突，**方案 A**（取分支版事件流投影）经用户确认后执行；master 侧的 `F-132` / `D-29` 两行改由台账单写者通道以事件补录恢复（见「台账去向复核」）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(待 T2) | — |
| unit | 未执行(待 T2) | — |
| integration（系统内） | 未执行(待 T2) | — |
| e2e | 未执行(待 T2) | — |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行；T2 覆盖按 `delivery` 全层（不继承任何 feature 计划的 `not_needed`）。环境层适用性：`<声明面根>/andops.yaml` 的 `env=auto` → 适用；入口未暴露 `warm` → 预热记「不适用」。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| — | 无（按 `delivery` 全层执行） | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | 未执行(待 T2) | — |
| `check_norms.py` | 未执行(待 T2) | — |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `skills/_shared/references/lifecycle-object-contract.md` §四）：本迭代 `dev-notes/feature/2026.11.20-ledger-systemization/lifecycle.json` 的 admit 阶段实例行（qualify 阶段未建 C，本轮由 admit 建）。T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| src-1 | source | 2026.11.20-ledger-systemization（三件套 + 证据 + 台账事件面） | ephemeral | repo | admit | promoted | promote | None | 合并提交 61bbff102c31a5e65eb5b439bccd2c45e822b2db（--no-ff，两父 ace815271968440fc4717d988c5d26a4458999a0 + e4230f05e96e9e9e132ee6febab89c4714388133），`worktree_merge_form` verdict=ok | None | None | None |
| commit-1 | commit | e4230f05e96e9e9e132ee6febab89c4714388133 | ephemeral | repo | admit | promoted | merge | None | 分支尖端 e4230f05e96e9e9e132ee6febab89c4714388133 经 merge 61bbff102c31a5e65eb5b439bccd2c45e822b2db 入 master | None | None | None |
| branch-1 | feature-branch | feature/ledger-systemization | ephemeral | repo | admit | reclaimed | reclaim | None | 本地分支已 `git branch --unset-upstream` + `git branch -d`（已并入 master，`-d` 把关）；尖端留在上方 commit-1 行 | None | None | None |
| remote-ref-1 | remote-ref | origin/feature/ledger-systemization | ephemeral | repo | admit | reclaimed | reclaim | None | `git push origin --delete feature/ledger-systemization` → [deleted]；`ls-remote --heads` 无该 ref；尖端 e4230f05e96e9e9e132ee6febab89c4714388133（还原唯一线索） | None | None | None |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/ledger-systemization | ephemeral | repo | admit | reclaimed | reclaim | None | `git worktree remove` rc=0（无 --force）→ 注册消失 + 目录不存在；判据① 例外：`skills/*/__pycache__` 4 目录 16 件、`.pytest_cache` 5 件，tracked=0 | None | None | None |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/ledger-systemization | ephemeral | machine | admit | reclaimed | reclaim | None | 目标机 `git -C ~/.andops/repos/andops.git worktree remove` rc=0（无 --force）→ 复查 DIR_GONE + 注册消失；判据① 例外：`cli/node_modules` 248 件、`__pycache__` 7 目录 84 件、`.pytest_cache` 4 件，tracked=0 | None | None | None |
| k8s-ns-1 | k8s-ns | andops-feature-ledger-systemization | ephemeral | machine | admit | reclaimed | reclaim | None | 入口 `recycle --env test --branch feature/ledger-systemization --json` → `{"state":"reclaimed","reason":"删除并复核消失"}`（rc=0）；复核 `kubectl get job -A` 无残留 | None | None | None |
| image-tag-1 | image-tag | 无（零工作负载） | ephemeral | machine | admit | not_applicable | None | None | 空镜像清单：registry 无本分支应用镜像 tag；`recycle` 镜像候选为空集，免采快照 | None | None | None |
| evidence-1 | test-evidence | dev-notes/feature/2026.11.20-ledger-systemization/test-reports/ | durable | repo | admit | promoted | promote | None | `latest/unit/{andops,cli}/summary.json` + `latest/checks/shell-syntax.json`，指纹 `0fac1709…` 与树一致；runs 批次回传入库 | None | None | None |
| session-1 | session | session-e25c25ca-0d24-4939-af5f-6df7e6492d28 | ephemeral | host | admit | archived | archive-session | None | `archive_session`（wait_cleanup_ms=30000）返回「已归档」；`cleanup=unknown（分支始终保留）」——cleanup 只陈述状态，不作工作树已删的证据 | None | None | None |
| master-commit-1 | master-commit | 61bbff102c31a5e65eb5b439bccd2c45e822b2db | durable | repo | admit | created | merge | None | 合并提交（两父 ace815271968440fc4717d988c5d26a4458999a0 + e4230f05e96e9e9e132ee6febab89c4714388133），postmerge verdict=ok | None | None | None |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.20-ledger-systemization/ | durable | repo | admit | promoted | promote | None | 三件套 + 证据面 + lifecycle.json 随 merge 61bbff102c31a5e65eb5b439bccd2c45e822b2db 入 master | None | None | None |
| report-admit-1 | report | dev-notes/governance/20261121-184500/report.md | durable | repo | admit | created | report | None | 本轮集成收口报告（T1 骨架 → T2 填空与追加；含 P2 人工授权例外记录） | None | None | None |
| active-change-1 | active-change | ledger-event-store | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-ledger-event-store/`（`openspec validate --strict` valid，`.openspec.yaml` skip_specs） | None | None | None |
| active-change-2 | active-change | ledger-query-dispatch | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-ledger-query-dispatch/`（`openspec validate --strict` valid，`.openspec.yaml` skip_specs） | None | None | None |
| active-change-3 | active-change | repo-volume-budget | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-repo-volume-budget/`（`openspec validate --strict` valid，`.openspec.yaml` skip_specs） | None | None | None |
| active-change-4 | active-change | exempt-legacy-iterations-from-triad-gate | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-exempt-legacy-iterations-from-triad-gate/`（`openspec validate --strict` valid，`.openspec.yaml` skip_specs） | None | None | None |
| archived-change-1 | archived-change | 2026-11-21-ledger-event-store | durable | repo | admit | created | archive | None | 随 T1 结构提交入库 | None | None | None |
| archived-change-2 | archived-change | 2026-11-21-ledger-query-dispatch | durable | repo | admit | created | archive | None | 随 T1 结构提交入库 | None | None | None |
| archived-change-3 | archived-change | 2026-11-21-repo-volume-budget | durable | repo | admit | created | archive | None | 随 T1 结构提交入库 | None | None | None |
| archived-change-4 | archived-change | 2026-11-21-exempt-legacy-iterations-from-triad-gate | durable | repo | admit | created | archive | None | 随 T1 结构提交入库 | None | None | None |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 无（本轮唯一对象经人工授权例外合并，6 条假红记录见「门禁例外（人工授权）」） |

## 内容面审计

> 迭代页脚 `**内容面**：mixed` → 命中 norm 面（code 面无 audit 面）。准入时刻实跑结论如下。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| `2026.11.20-ledger-systemization` | mixed（命中 norm 面；code 面无 audit 面） | `and-norm-audit`（准入时刻实跑：确定性检查器 + 八维度语义） | 不通过：确证 4 项 + 待人工确认 3 项 + 信息·通用 5 项（确定性 `check_norms.py .` rc=0 / errors=0 / warnings=0） | 本报告本节 |

### 确证 findings（记账 + 台账去向，不阻断合并）

| 维度 | 位置 | 事实 | 依据 | 去向 |
|------|------|------|------|------|
| ③ 边界与重复 | `norms/AGENTS-docs.md:141` ↔ `skills/_shared/references/ledger-contract.md:23`、`:54`；`skills/and-workitem-register/references/ledger-standards.md:93`、`:97`、`:110` | 规范仍写台账「可由 admit / tidy / discard / 台账四 skill 直接更新」「committer = skill」「生命周期写在文件自身」；新契约与标准改为「两本 md 是 render 的只读投影」「[禁止] 直接编辑」「committer = ledger CLI」「事实 = 事件流」——同主题两处口径相反，norm 侧未回写 | 根 `AGENTS.md` §六.7（主题单一权威） | 台账登记（F-133 起，见「台账去向复核」） |
| ③ 边界与重复 | `norms/AGENTS-docs.md:140`、`:141`、`:157`；`norms/agents-defaults.yaml:128-161`（`layout.dev_notes` 无 `ledger/`、`raw/`）；`dev-notes/ledger/events/events-2026-11.jsonl`、`dev-notes/raw/manifest.jsonl` 实存；`dev-notes/README.md:16` | 本迭代新增两个 `dev-notes/` 顶层落点并被契约定为固定面，但 §1.8 顶层动作分类学只允许 `feature/analysis/governance/host` + `README.md`、常驻页白名单两处，且 norm 自述布局权威在 `layout.dev_notes`——两处均未声明 | 根 `AGENTS.md` §六.5（默认值集中在 `agents-defaults.yaml`）+ `AGENTS-docs.md` §1.8 | 台账登记（同上，同源合并） |
| ③ 边界与重复 | `skills/and-env-tidy/references/governance-standards.md:68` ↔ `norms/AGENTS-deploy.md:264` | 随包标准逐句复述规范红线（瘦身只作用于增长面 / [禁止] 历史重写），而 norm 同句自述「正文唯一权威…[禁止] 复述测量口径」——红线本身两处并存 | 根 `AGENTS.md` §二 + `norms/AGENTS-skill.md` §四:40 + §六.7 | 台账登记 |
| ⑦ 语言政策 | `norms/AGENTS-priority.md:61` | 新增行用方括号模态 `[可]`，不在三档 `[必须]`/`[禁止]`/`[推荐]` 内；`norms/` 全仓仅此一处（本迭代引入） | 根 `AGENTS.md` §六.3（模态标记统一三档） | 台账登记（同上节 ③ 合并为一条规范面 finding） |

- 处置依据：`gate-rubric.md` §三 `content_face` 的失败含义 = 「调而不记 / 结论不足」；本节已实跑并留痕，故内容面判 `pass`，findings 记账并给去向（沿用 `dev-notes/governance/20261120-181126/report.md` 先例）。
- 待人工确认 3 条（不阻断）：`AGENTS-deploy.md:264` 的跨层承载引用是否可读作纯导航注记；`AGENTS-deploy.md` / `AGENTS-priority.md` 页脚未随本迭代递增（§六.2 未明文要求随改递增）；`AGENTS-priority.md:61` 写入 `lineage.count` 字段名是否属「代码 / 数据不进规范」的边界。
- 信息·通用项（非不合规）：`raw-evidence-contract.md` 的 `../../norms/…` 少一级（检查器经 basename 兜底判绿，建议归一）；volume 段与 `AGENTS-test.md` §3.2 留档闭集主题不同无冲突；`raw-evidence-contract.md` 与 §3.2 不同主题无重复；`dev-notes/README.md:39` 仍称 `**分支**` 为身份权威（非规范成员，属派生文档漂移）；`check_norms.py` 的 `SKILL_STANDARDS` 未纳新契约。

## 异常

| 停止点 | 原因 |
|--------|------|
| 合并冲突（2 文件） | `dev-notes/issues.md` / `dev-notes/backlog.md` 内容冲突：分支把两本台账改为事件流投影，master 侧另有 F-132 / D-29 两行直编追加；按方案 A（取分支版 + 事件补录恢复两条）解决，用户确认后执行 |
| 门禁例外（P2） | master 引擎 6 条考古三件套假红而合并；授权基座与风险见「门禁例外（人工授权）」；[禁止] 视为默认通道 |
| 归档（`repo-volume-budget`） | tasks 11/13，2 项外部触发点未勾；依人判 archive 结转，`openspec archive` 以 `--yes` 放行并留提示 |
| C 表 schema | 本迭代 qualify 阶段未建 `lifecycle.json`；admit 按契约 A 表补建并从 `lifetime=ephemeral` 起（避免把 A 表带注解形态写入实例），`check_lifecycle_object_list.py` 复跑 OK（15 个实例文件） |
| 会话归档 | `archive_session` 返回「已归档」，`cleanup=unknown（分支始终保留）」；按契约只陈述状态，不作工作树已删证据 |

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径仅此一处）。
