# 派发批次计划（2026-12-05）

> 状态：**计划（未执行）**——本轮只做取数与批次草案，无台账写入、无建树、无会话迁入。
> 选批由人裁定（`aind-workitem-dispatch` 第 2 步人门）；人选定后才进入「锁定 → 建树 → 迁入」。

## 入口指纹

- branch：`master`（`git branch --show-current`）
- worktree：`D:\code\andops`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI 127.0.0.1:6323）
- session：`N/A（dsh 不支持当前会话自身 id 映射——宿主多会话同 dir，无法唯一指认）`，判据 `base-definition.md` §七

## 一、取数事实

命令：`ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md`（F / D / M 三册同跑，T 册不参与）。

| 项 | 值 |
|---|---|
| 候选 | **62** 条（P0 1 / P1 26 / P2 30，另 5 条无拟立名不可入批） |
| 弃选 | 11 条（全部为「暂缓未触发复议点」；在途 0 条） |
| 在途 | **0**（台账 8 条 `已派发` / `已立项` 行的承接载体全部失效） |
| 推荐批次 | `recommended_batch=3`（仅提示位，非截断） |
| 里程碑 | M 册开放表为空，无阶段可派 |

- `parallel` 判定 = **`undeclared`**：在途批次 0 → `conflicts`=0、`batch_conflicts`=0，无跨批可比对象；21 条候选自身触碰路径不可派生（`source=none`）。
  → 本计划的「触碰路径集」为**人工初判**（按证据原文点名文件 + 仓内实名校正），非引擎派生；权威以各 change `proposal.md` 的「触碰路径」小节为准。

## 二、失效承接处置（取数前置）

| 类别 | 编号 | change | 建议 |
|---|---|---|---|
| stale · change 已归档 | F-121 | `align-series-ref-notation-closed-set` | 交 `aind-workitem-close` 关闭 |
| stale · change 未归档 | F-95、D-19、F-151 | `fix-worktree-session-attribution` / `add-session-reclaim-trigger` / `model-child-session-lifecycle` | **重派**（批 A / 批 B 已纳入） |
| stale · 去向缺拟立名 | F-45、F-06 | `align-closeout-testplan-prose` / `conform-qualify-report` | 先定名再重派，本轮不入批 |
| legacy · change 已归档 | F-08、F-09 | `closeout-chain-gaps` | 交 `aind-workitem-close`（存量一次性收尾） |

## 三、批次草案（4 批 / 19 条 / 合计 993 分）

### 批 A｜盘点引擎与目标机点位（4 条 / 245 分）

含唯一 P0；D-47 行内明写「与 F-187 同批裁决衔接」，三条同属盘点引擎与目标机根。

| 编号 | 分 | 档 | 拟立 change | 一句话 |
|---|---|---|---|---|
| F-187 | 70 | **P0** | `fix-target-face-probe-path` | 目标机 repo 路径按 namespace 派生错位 + ssh 面板恒 rc=0 吞失败 |
| D-47 | 61 | P1 | `unify-andops-home-root` | 目标机双根收敛（`~/.andops` 1.5G 与 `~/.aindops` 19M）与入口默认根 |
| F-95 | 63 | P1 | `fix-worktree-session-attribution` | worktree↔会话归属漏判复发，幽灵会话逐轮累积（重派） |
| F-185 | 51 | P1 | `summarize-engine-output` | 三引擎全量输出无摘要，单次调用 133.6KB |

触碰路径集（初判）：`skills/_shared/worktree_inventory.py`、`skills/_shared/scripts/ledger/ledger.py`（query stdout）、`skills/_shared/scripts/volume_report.py`、`skills/_shared/dsh_sessions.py`（F-95 推定）、`deploy/deploy.sh`（D-47 入口默认根）、`norms/flow/AGENTS-deploy.md`；技能文件含 `.dsh/skills/` 镜像。

批内重叠：`worktree_inventory.py`（F-187 / F-95 / F-185 共用）→ 同一树内串行提交，不存在跨批竞争。

### 批 B｜会话生命周期与回收通道（5 条 / 265 分）

F-151 行内要求「模型先行、通道后置」，与 F-138 同批；D-22 / F-70 补 A 表对象与 B 表动作。

| 编号 | 分 | 档 | 拟立 change | 一句话 |
|---|---|---|---|---|
| D-19 | 60 | P1 | `add-session-reclaim-trigger` | 会话回收无独立触发面（tidy 快照式判定）（重派） |
| F-151 | 58 | P1 | `model-child-session-lifecycle` | 生命周期对象模型遗漏 child session（重派） |
| F-138 | 55 | P1 | `tidy-child-session-channel` | 宿主 `archive_session` 对 12 条子会话返 not-found |
| D-22 | 54 | P1 | `add-iteration-abandon-skill` | 在途迭代无「主动废弃」入口（B 表缺 abandon） |
| F-70 | 38 | P2 | `add-stash-lifecycle-object` | A 表 26 类无 `stash`，盘点已产出 stashes 数据面 |

触碰路径集（初判）：`skills/_shared/references/lifecycle-object-contract.md`、`skills/_shared/references/inventory-contract.md`、`skills/_shared/tests/check_lifecycle_object_list.py`、`skills/_shared/templates/governance-report.md`、`skills/aind-env-tidy/SKILL.md`、`skills/aind-env-tidy/references/governance-standards.md`、`dsh/andops.yaml`（`idle_days` 口径）、`docs/reference/skill-map.md`；技能文件含 `.dsh/skills/` 镜像。

批内重叠：`aind-env-tidy/SKILL.md`（D-19 / F-138）、`lifecycle-object-contract.md`（F-151 / D-22 / F-70）→ 同树串行提交。

### 批 C｜台账与派发链（3 条 / 169 分）

三条都改「台账 / 派发 / 切树」这一条链的接口与义务。

| 编号 | 分 | 档 | 拟立 change | 一句话 |
|---|---|---|---|---|
| F-186 | 65 | P1 | `deembed-ledger-doc-header-names` | 投影头写死 skill 名，改名类 change 无合法路径（改则准入红、不改则旧名守卫红） |
| D-38 | 52 | P1 | `streamline-dispatch-batch-plan` | 派发直出可并行批次计划（本 skill 取数面扩展 + 固定落点） |
| D-39 | 52 | P1 | `add-worktree-switch-skill` | 独立切树 skill（不再依赖派发第 6 步） |

触碰路径集（初判）：`skills/_shared/scripts/ledger/ledger.py`（`doc_header` 两处常量）、`norms/core/retired-names.yaml`（扫描面）、`skills/_shared/worktree_merge_check.py`（台账资格判定）、`skills/aind-workitem-dispatch/SKILL.md`、`skills/aind-feature-qualify/SKILL.md`、`docs/reference/skill-map.md`（D-39 新 skill 登记）、新建 `skills/<switch-skill>/`；技能文件含 `.dsh/skills/` 镜像。

### 批 D｜规范注入与文档合规（7 条 / 314 分）

四条规范面裁决（元规则注入档位 / 加载粒度 / 触发信号 / 模板与规范分离）+ 三条文档存量欠账，全部落在根 `AGENTS.md` 与 `norms/`、`docs/`、模板目录。

| 编号 | 分 | 档 | 拟立 change | 一句话 |
|---|---|---|---|---|
| D-41 | 54 | P1 | `separate-templates-from-norms` | 模板回归纯骨架，结构权威 / 契约小节 / 判据收敛到规范单源 |
| D-35 | 52 | P1 | `add-trigger-mechanical-signals` | 触发层条件加载补机械信号（路径触碰 / checker 审计项 / 宿主 hook 三选） |
| D-34 | 51 | P1 | `audit-norm-meta-injection` | 根 `AGENTS.md` §六 十条元规则按 Q2 阶梯下沉 |
| D-36 | 46 | P2 | `slim-norm-loading-granularity` | 规范侧加载面 1758 行 / 47.2KB 的粒度裁决 |
| F-154 | 38 | P2 | `conform-technical-doc-obligations` | 技术方案五篇缺「决策摘要」与章节级上游引用 |
| F-155 | 38 | P2 | `align-host-doc-落点` | host 落点目录名不合规（`windows-frontdoor` 非主机名） |
| F-129 | 35 | P2 | `clear-doc-conformance-debts` | docs 存量三项欠账（charter 缺读者/不覆盖、skill-map 无语言标注） |

触碰路径集（初判）：根 `AGENTS.md`、`norms/core/AGENTS-docs.md`、`skills/_shared/templates/{governance-report,worktree-audit-report,README}.md`、`skills/_shared/tests/check_report_schema.py`、`docs/charter.md`、`docs/README.md`、`docs/reference/skill-map.md`、`docs/technical/*/README.md`、`docs/user-guide/windows-nginx-frontdoor.md`、`norms/agents-defaults.yaml`（F-155 落点规则）。

批内重叠：`norms/core/AGENTS-docs.md`（D-41 / F-129 / F-154 / F-155）、`docs/reference/skill-map.md`（F-129）→ 同树串行提交。

## 四、批间冲突与波次建议

批间重叠（初判路径集对拍）：

| 批对 | 共用文件 | 结论 |
|---|---|---|
| A ↔ B | 无 | **可并行** |
| A ↔ C | `skills/_shared/scripts/ledger/ledger.py`（F-185 / F-186） | 需串行（C 在 A 合并后） |
| A ↔ D | 无 | 可并行 |
| B ↔ C | `docs/reference/skill-map.md`（D-22 / D-39） | 需串行 |
| B ↔ D | `docs/reference/skill-map.md`（D-22 / F-129）、`skills/_shared/templates/governance-report.md`（F-70 / D-41） | 需串行 |
| C ↔ D | `docs/reference/skill-map.md`（D-39 / F-129） | 需串行（一处行级冲突，可 rebase 解） |

**波次建议**（按「共用文件归属」切分，使同波零共用）：

| 波次 | 批次 | 理由 |
|---|---|---|
| 波 1 | **A ∥ B** | 零共用：A 占引擎（inventory / ledger / volume）+ deploy 默认根；B 占生命周期契约 / tidy / `dsh/andops.yaml` / skill-map |
| 波 2 | **C ∥ D** | 与波 1 隔离（A 先合并后 C 才动 `ledger.py`；B 先合并后 D 才动 skill-map / 模板）；C↔D 仅 `docs/reference/skill-map.md` 一处，D 侧为 F-129 的 ASCII 图修正、C 侧为 D-39 新 skill 登记，行级 rebase 可解 |
| 波 3 | 其余高价值项（见 §五） | 与波 1/2 的引擎面串行 |

## 五、未入批的高价值项（波 3 候选）

| 编号 | 分 | 拟立 / 现状 | 未入批理由 |
|---|---|---|---|
| D-23 | 63 | `ci-cd-service-orchestrator` | 要重写 `deploy/deploy.sh` 与 `AGENTS-deploy.md`，与批 A 同文件 → A 合并后再立批（服务形态 / 入口版本归属 / per-ns 单写者三项裁决） |
| F-103 | 57 | `align-localenv-declaration-key` | 触 `dsh/andops.yaml`，与批 B 的 D-19 同文件 |
| F-137 | 56 | `volume-runs-budget-trim` | 与 F-142 为**同一对象**（runs 体积预算超线，重复登记）→ 先合并裁决或只取其一；并触 `norms/agents-defaults.yaml`（批 D 的 F-155 亦触） |
| F-142 | 51 | `relocate-runs-volume` | 同上（重复登记） |
| F-170 | 54 | `diagnose-cli-runner-spawn-flaky` | 独立主题（unit/cli runner 瞬态 flaky），可与波 3 任意批同批 |
| F-164 / F-167 / F-168 | 52 | openspec 准入判据 / systest 与 e2e 证据对齐 | 三条同为「准出证据与计划对齐」主题，可单独组一小批 |
| D-30 / D-46 / D-44 / D-10 | 52–49 | host 端口 AAIF / 运营度量 / 成本账 / 审计看板 | 能力型需求，各有独立方案裁决面 |
| F-177 / F-174 / F-146 / F-182 / F-179 | 50–48 | 报告 schema / fingerprint 去重 / 计数断言 / shell clean 缺陷 / 工具接线 | 工具卫生小批候选 |

不入批（需先定名 5 条）：F-118、F-183、F-45、F-06、D-08。

## 六、执行约束与待确认

执行约束（选定批次后逐步满足）：

1. **一次派发执行 = 一个 `feat_dir`**：台账锁定（逐条 `append` dispatch 事件）→ `precommit` → push → 建**一棵** worktree → 会话迁入；多批即多次执行，每批各自提交、各自建树。
2. **锁定先于建树**：台账提交已推送 = 锁定成功；建树失败只记异常，台账行保留。
3. **本会话只能迁入一棵树**：并行迭代的其余树建好后，由你在新会话进入该目录（或用后续 D-39「独立切树 skill」复用）。
4. **承接三段**：`承接: 2026.12.05-<feat_dir>/<feat_dir>/feature/<feat_dir>`（批次日期取今日默认，可改）。
5. **跨波共享文件**（`ledger.py` / `skill-map.md` / `governance-report.md` 模板）按波次顺序合并，后波以 rebase 解行级冲突。

待你确认：

- **选哪几批**（可只选 1 批，也可一次选 2 批开启并行）；选定后我逐批执行锁定 + 建树。
- **失效承接收尾**：F-121、F-08、F-09 是否随后交 `aind-workitem-close` 关闭（本 skill 不关闭台账）。
- 批次日期 / `feat_dir` 命名：默认用上表名，可改名。

## 附录：可入批候选全量（57 条，按总分降序）

| 编号 | 总分 | 档 | 状态 | 拟立 change |
|---|---|---|---|---|
| F-187 | 70 | P0 | 待修 | `fix-target-face-probe-path` |
| F-186 | 65 | P1 | 待修 | `deembed-ledger-doc-header-names` |
| D-23 | 63 | P1 | 待立项 | `ci-cd-service-orchestrator` |
| F-95 | 63 | P1 | 已派发(fix-worktree-session-attribution) | `fix-worktree-session-attribution` |
| D-47 | 61 | P1 | 待立项 | `unify-andops-home-root` |
| D-19 | 60 | P1 | 已立项(add-session-reclaim-trigger) | `add-session-reclaim-trigger` |
| F-151 | 58 | P1 | 已派发(model-child-session-lifecycle) | `model-child-session-lifecycle` |
| F-103 | 57 | P1 | 待修 | `align-localenv-declaration-key` |
| F-137 | 56 | P1 | 待修 | `volume-runs-budget-trim` |
| F-138 | 55 | P1 | 待修 | `tidy-child-session-channel` |
| D-22 | 54 | P1 | 待立项 | `add-iteration-abandon-skill` |
| D-41 | 54 | P1 | 待立项 | `separate-templates-from-norms` |
| F-170 | 54 | P1 | 待修 | `diagnose-cli-runner-spawn-flaky` |
| D-30 | 52 | P1 | 待立项 | `reassess-host-port-aaif` |
| D-35 | 52 | P1 | 待立项 | `add-trigger-mechanical-signals` |
| D-38 | 52 | P1 | 待立项 | `streamline-dispatch-batch-plan` |
| D-39 | 52 | P1 | 待立项 | `add-worktree-switch-skill` |
| D-46 | 52 | P1 | 待立项 | `derive-loop-ops-metrics` |
| F-121 | 52 | P1 | 已派发(align-series-ref-notation-closed-set) | `align-series-ref-notation-closed-set` |
| F-164 | 52 | P1 | 待修 | `define-openspec-admission-criteria` |
| F-167 | 52 | P1 | 待修 | `bind-inspector-regression-to-layer-root` |
| F-168 | 52 | P1 | 待修 | `complete-e2e-evidence-and-plan-alignment` |
| D-34 | 51 | P1 | 待立项 | `audit-norm-meta-injection` |
| D-44 | 51 | P1 | 待立项 | `derive-context-cost-ledger` |
| F-142 | 51 | P1 | 待修 | `relocate-runs-volume` |
| F-185 | 51 | P1 | 待修 | `summarize-engine-output` |
| F-177 | 50 | P1 | 待修 | `align-governance-report-schema-headers` |
| D-10 | 49 | P2 | 待立项 | `converge-audit-value-board` |
| F-174 | 49 | P2 | 待修 | `dedupe-fingerprint-excludes` |
| F-179 | 48 | P2 | 待修 | `wire-stray-shellclean-into-closeout` |
| D-36 | 46 | P2 | 待立项 | `slim-norm-loading-granularity` |
| F-146 | 46 | P2 | 待修 | `generalize-skill-count-assertion` |
| F-178 | 46 | P2 | 待修 | `unify-norm-link-base` |
| D-28 | 45 | P2 | 待立项 | `move-app-compile-into-k8s` |
| F-182 | 45 | P2 | 待修 | `fix-shell-clean-path-attribute` |
| F-14 | 43 | P2 | 待修 | `complete-content-face-routing` |
| F-166 | 43 | P2 | 待修 | `verify-report-counts-against-summary` |
| D-48 | 42 | P2 | 待立项 | `add-repo-pin-declaration-clause` |
| D-43 | 41 | P2 | 待立项 | `reanchor-product-name` |
| D-45 | 41 | P2 | 待立项 | `budget-own-skill-surface` |
| F-180 | 40 | P2 | 待修 | `stale-sample-machine-capability` |
| F-188 | 39 | P2 | 待修 | `decouple-article-thesis-wording` |
| F-154 | 38 | P2 | 待修 | `conform-technical-doc-obligations` |
| F-155 | 38 | P2 | 待修 | `align-host-doc-落点` |
| F-70 | 38 | P2 | 待修 | `add-stash-lifecycle-object` |
| F-113 | 37 | P2 | 待修 | `align-priority-pick-n-wording` |
| F-156 | 37 | P2 | 待修 | `raise-cli-node-baseline` |
| F-42 | 36 | P2 | 待修 | `converge-content-face-design-routing` |
| F-88 | 36 | P2 | 待修 | `disambiguate-carrier-term` |
| F-110 | 35 | P2 | 待修 | `align-product-tag-naming` |
| F-129 | 35 | P2 | 待修 | `clear-doc-conformance-debts` |
| F-58 | 35 | P2 | 待修 | `scope-machine-pinning-to-spec` |
| F-112 | 33 | P2 | 待修 | `clarify-skill-file-version-format` |
| F-106 | 32 | P2 | 待修 | `align-norm-counts-and-examples` |
| F-111 | 32 | P2 | 待修 | `align-product-tag-naming` |
| F-181 | 30 | P2 | 待修 | `document-capability-boundary` |
| F-169 | 23 | P2 | 待修 | `fix-norms-resolver-docstring-tiers` |
