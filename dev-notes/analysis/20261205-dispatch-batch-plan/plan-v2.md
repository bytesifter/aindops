# 派发批次计划 v2（全量覆盖：55 条 / 9 批 / 5 波）

> 状态：**计划（未执行）**——无台账写入、无建树、无会话迁入。
> 本文件是 `report.md`（v1 四批草案，19 条）的**扩批执行版**；v1 保留为初版对照，选批以本文件为准。

## 入口指纹

- branch：`master`（`git branch --show-current`）
- worktree：`D:\code\andops`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI 127.0.0.1:6323）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`，判据 `base-definition.md` §七

## 一、v1 → v2 差异

| 项 | v1（四批草案） | v2（本文件） |
|---|---|---|
| 覆盖 | 19 条 / 62 候选 | **55 条 / 62 候选**（89%） |
| 批次 | 4 批（3–7 条/批） | **9 批**（2–9 条/批，按文件归属重分） |
| 波次 | 3 波 | **5 波**（同波两批零共用文件，可真并行） |
| 未入批 | 43 条 | **7 条**（均有明确处置，本轮不派发） |

**为什么批次变多**：v1 只挑「主题内零冲突」的高分项；把余下 36 条塞回 4 批，会让四批之间互踩四个热点文件（`worktree_inventory.py` / `ledger.py` / `docs/reference/skill-map.md` / `shared/templates/`），并行迭代会在合并时反复冲突。v2 按**文件归属**重分为 9 批，使同一波内两批文件集不交——并行度与覆盖率同时保住。

**若想少开迭代**：按波合并即 5 个迭代（§六），代价是单批更大、单次验证面更宽。

## 二、批次总表

| 批 | 主题 | 条 | 分 | 波次 | 文件归属（热点） |
|---|---|---|---|---|---|
| A | 盘点引擎与度量 | 9 | 493 | 波 1 | `worktree_inventory.py`、`scripts/ledger.py`、`scripts/volume_report.py`、`norms/agents-defaults.yaml`（volume）、`aind-worktree-audit/` |
| B | 会话生命周期与声明面 | 6 | 322 | 波 1 | `lifecycle-object-contract.md`、`aind-env-tidy/`、`dsh/andops.yaml`（含 localenv 键）、`skill-map.md`、`templates/governance-report.md` |
| C | 交付链与台账 | 7 | 341 | 波 2 | `ledger.py`、`worktree_merge_check.py`、`retired-names.yaml`、`aind-workitem-*` / `aind-feature-*` SKILL |
| D | 规范注入与准入判据 | 5 | 255 | 波 2 | 根 `AGENTS.md`、`AGENTS-docs.md`、`templates/`、`check_report_schema.py` |
| E | 部署入口与验证证据 | 8 | 394 | 波 3 | `deploy/`、`AGENTS-deploy.md`、`verification-pipeline.md`、`merge_check.py`、报告 schema |
| F | 文档合规存量 | 7 | 257 | 波 3 | `AGENTS-docs.md`、`docs/`（charter / README / skill-map / technical / user-guide） |
| G | 规范正文卫生 | 7 | 259 | 波 4 | `AGENTS-skill.md`、`AGENTS-priority.md`、`check_norms.py`、`norms_resolver.py`、`agents-defaults.yaml`（priority） |
| H | 产品与文章口径 | 4 | 163 | 波 4 | `docs/charter.md`、`compatibility.md`、28 份 `SKILL.md`（description）、`AGENTS-article.md`、`articles/` |
| I | 尾部收尾 | 2 | 83 | 波 5 | 全 `norms/` 相对链接、`cli/package.json`、`AGENTS-code.md` |

合计 **55 条 / 2567 分**。

## 三、批次明细

### 批 A｜盘点引擎与度量（9 条 / 493 分 · 波 1）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| F-187 | 70 | **P0** | `fix-target-face-probe-path` | 目标机 repo 路径按 namespace 派生错位 + ssh 面板恒 rc=0 吞失败 |
| F-95 | 63 | P1 | `fix-worktree-session-attribution` | worktree↔会话归属漏判复发（重派） |
| D-47 | 61 | P1 | `unify-andops-home-root` | 目标机双根收敛与入口默认根（行内要求与 F-187 同批） |
| F-137 | 56 | P1 | `volume-runs-budget-trim` | `runs` 分项超体积预算（软线） |
| D-46 | 52 | P1 | `derive-loop-ops-metrics` | 运营环观测面 V0（四类指标只读派生） |
| F-185 | 51 | P1 | `summarize-engine-output` | 三引擎全量输出无摘要 |
| D-44 | 51 | P1 | `derive-context-cost-ledger` | 会话日志派生可复算的上下文成本账 |
| D-10 | 49 | P2 | `converge-audit-value-board` | 盘点 skill 收敛为「在途价值看板」单产品 |
| F-180 | 40 | P2 | `stale-sample-machine-capability` | stale 真机样本能力缺口（样本机 / 混沌注入授权面） |

触碰路径集（初判）：`skills/_shared/worktree_inventory.py`、`skills/_shared/scripts/ledger.py`、`skills/_shared/scripts/volume_report.py`、`skills/_shared/dsh_sessions.py`、`skills/_shared/references/raw-evidence-contract.md`、`norms/agents-defaults.yaml`（`volume` 段）、`skills/aind-worktree-audit/SKILL.md` + `references/audit-standards.md`、`docs/architecture/lines/environment.md`、`skills/_shared/iteration_metrics.py`、`deploy/deploy.sh`（D-47 入口默认根）、`norms/flow/AGENTS-deploy.md`、`skills/aind-machine-provision/`（F-180）；技能文件含 `.dsh/skills/` 镜像。

批内重叠：`worktree_inventory.py`（F-187 / F-95 / F-185 / D-46 / D-44）、`AGENTS-deploy.md`（D-47 / F-180）→ 同树串行提交。

### 批 B｜会话生命周期与声明面（6 条 / 322 分 · 波 1）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| D-19 | 60 | P1 | `add-session-reclaim-trigger` | 会话回收无独立触发面（重派） |
| F-151 | 58 | P1 | `model-child-session-lifecycle` | A 表遗漏 child session（重派） |
| F-103 | 57 | P1 | `align-localenv-declaration-key` | localenv 声明面键三处不一致、项目声明被静默忽略 |
| F-138 | 55 | P1 | `tidy-child-session-channel` | 12 条子会话 `archive_session` 返 not-found |
| D-22 | 54 | P1 | `add-iteration-abandon-skill` | B 表缺 abandon 动作 / skill-map 缺槽位 |
| F-70 | 38 | P2 | `add-stash-lifecycle-object` | A 表 26 类无 `stash` |

触碰路径集（初判）：`skills/_shared/references/lifecycle-object-contract.md`、`skills/_shared/references/inventory-contract.md`、`skills/_shared/tests/check_lifecycle_object_list.py`、`skills/_shared/templates/governance-report.md`（F-70 契约小节）、`skills/aind-env-tidy/SKILL.md`、`skills/aind-env-tidy/references/governance-standards.md`、`dsh/andops.yaml`（`idle_days` 与 localenv 键）、`skills/_shared/localenv/scripts/lib/config.ps1`、`skills/aind-localenv-clean/SKILL.md`、`docs/reference/skill-map.md`；技能文件含 `.dsh/skills/` 镜像。

批内重叠：`aind-env-tidy/SKILL.md`（D-19 / F-138）、`lifecycle-object-contract.md`（F-151 / D-22 / F-70）、`dsh/andops.yaml`（D-19 / F-103）。

### 批 C｜交付链与台账（7 条 / 341 分 · 波 2）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| F-186 | 65 | P1 | `deembed-ledger-doc-header-names` | 投影头写死 skill 名，改名类 change 无合法路径 |
| D-38 | 52 | P1 | `streamline-dispatch-batch-plan` | 派发直出可并行批次计划 |
| D-39 | 52 | P1 | `add-worktree-switch-skill` | 独立切树 skill |
| F-174 | 49 | P2 | `dedupe-fingerprint-excludes` | `fingerprint.excludes` 重复项导致 scheme 分叉 |
| F-179 | 48 | P2 | `wire-stray-shellclean-into-closeout` | 已落地工具未接入收口套件 |
| F-182 | 45 | P2 | `fix-shell-clean-path-attribute` | `worktree_shell_clean.py --repo` 路径崩溃 |
| F-181 | 30 | P2 | `document-capability-boundary` | 登记 / 定级能力域边界判据未落档 |

触碰路径集（初判）：`skills/_shared/scripts/ledger.py`、`norms/core/retired-names.yaml`、`skills/_shared/worktree_merge_check.py`、`skills/_shared/worktree_shell_clean.py`、`skills/_shared/tests/check_stray_files.py`、`skills/aind-workitem-dispatch/SKILL.md`、`skills/aind-feature-qualify/SKILL.md`、`skills/aind-feature-admit/SKILL.md`、`skills/aind-workitem-register/SKILL.md`、`skills/aind-workitem-grade/SKILL.md`、`skills/aind-workitem-register/references/ledger-standards.md`、`docs/reference/skill-map.md`、新建切树 skill 目录；技能文件含 `.dsh/skills/` 镜像。

### 批 D｜规范注入与准入判据（5 条 / 255 分 · 波 2）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| D-41 | 54 | P1 | `separate-templates-from-norms` | 模板回归纯骨架，判据收敛规范单源 |
| D-35 | 52 | P1 | `add-trigger-mechanical-signals` | 触发层条件加载补机械信号 |
| F-164 | 52 | P1 | `define-openspec-admission-criteria` | openspec 准入判据只有正向面、无「何时不用」 |
| D-34 | 51 | P1 | `audit-norm-meta-injection` | §六 十条元规则按 Q2 阶梯下沉 |
| D-36 | 46 | P2 | `slim-norm-loading-granularity` | 规范加载面 1758 行 / 47.2KB 粒度裁决 |

触碰路径集（初判）：根 `AGENTS.md`、`norms/core/AGENTS-docs.md`、`norms/flow/AGENTS-workbench.md`、`openspec/config.yaml`、`skills/_shared/templates/{governance-report,worktree-audit-report,README}.md`、`skills/_shared/tests/check_report_schema.py`。

### 批 E｜部署入口与验证证据（8 条 / 394 分 · 波 3）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| D-23 | 63 | P1 | `ci-cd-service-orchestrator` | deploy 入口收敛为独立 CI/CD 服务（重写 `deploy.sh`） |
| F-170 | 54 | P1 | `diagnose-cli-runner-spawn-flaky` | unit/cli runner 同指纹三轮瞬态 flaky |
| F-167 | 52 | P1 | `bind-inspector-regression-to-layer-root` | systest 证据与计划通过标准断裂 |
| F-168 | 52 | P1 | `complete-e2e-evidence-and-plan-alignment` | e2e 证据与计划表态错位 |
| F-177 | 50 | P1 | `align-governance-report-schema-headers` | governance 模板模式 11 条漂移 |
| D-28 | 45 | P2 | `move-app-compile-into-k8s` | 应用编译收敛为 k8s 内 Job |
| F-166 | 43 | P2 | `verify-report-counts-against-summary` | qualify 报告计数写反 |
| F-58 | 35 | P2 | `scope-machine-pinning-to-spec` | 机器取值口径只覆盖 change 工件、未覆盖 spec |

触碰路径集（初判）：`deploy/deploy.sh`、`deploy/README.md`、`norms/flow/AGENTS-deploy.md`、`skills/_shared/references/verification-pipeline.md`、`skills/_shared/worktree_merge_check.py`、`skills/_shared/tests/check_report_schema.py`、`skills/_shared/templates/governance-report.md`、`skills/aind-feature-qualify/references/verify-standards.md`、`cli/test/`。

### 批 F｜文档合规存量（7 条 / 257 分 · 波 3）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| F-14 | 43 | P2 | `complete-content-face-routing` | 内容面路由缺两份审计 skill |
| F-154 | 38 | P2 | `conform-technical-doc-obligations` | 技术方案五篇缺决策摘要与章节级引用 |
| F-155 | 38 | P2 | `align-host-doc-落点` | host 落点目录名不合规 |
| F-42 | 36 | P2 | `converge-content-face-design-routing` | 准出侧 `design-audit.md` 判 N/A 误用先例 |
| F-129 | 35 | P2 | `clear-doc-conformance-debts` | charter 缺读者 / 不覆盖、skill-map 无语言标注 |
| F-110 | 35 | P2 | `align-product-tag-naming` | tag 命名与规范文本不符 |
| F-111 | 32 | P2 | `align-product-tag-naming` | host 文档页脚版本错标 |

触碰路径集（初判）：`norms/core/AGENTS-docs.md`、`docs/charter.md`、`docs/README.md`、`docs/reference/skill-map.md`、`docs/technical/*/README.md`、`docs/user-guide/windows-nginx-frontdoor.md`、`docs/architecture/compatibility.md`、`skills/aind-feature-qualify/SKILL.md`、`skills/aind-feature-admit/SKILL.md`。

### 批 G｜规范正文卫生（7 条 / 259 分 · 波 4）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| D-30 | 52 | P1 | `reassess-host-port-aaif` | host 端口对照 AAIF 标准化重估 |
| F-146 | 46 | P2 | `generalize-skill-count-assertion` | 计数断言硬编码路径与措辞耦合 |
| F-113 | 37 | P2 | `align-priority-pick-n-wording` | 取数上限措辞与「无硬上限」矛盾 |
| F-88 | 36 | P2 | `disambiguate-carrier-term` | 「carrier」同名两义 |
| F-112 | 33 | P2 | `clarify-skill-file-version-format` | skill 文件版本格式分派未落 |
| F-106 | 32 | P2 | `align-norm-counts-and-examples` | 改名后正文残留旧事实 |
| F-169 | 23 | P2 | `fix-norms-resolver-docstring-tiers` | `norms_resolver.py` docstring 旧层名 |

触碰路径集（初判）：`norms/core/AGENTS-skill.md`、`norms/flow/AGENTS-priority.md`、`norms/core/AGENTS-test.md`、`norms/agents-defaults.yaml`（`priority` 段）、`skills/_shared/tests/check_norms.py`、`skills/_shared/norms_resolver.py`、`docs/reference/mode-matrix.md`、`docs/technical/mode-system.md`、`docs/architecture/compatibility.md`。

### 批 H｜产品与文章口径（4 条 / 163 分 · 波 4）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| D-48 | 42 | P2 | `add-repo-pin-declaration-clause` | 文章增全文级仓库定位声明条款 |
| D-43 | 41 | P2 | `reanchor-product-name` | 产品名与展开式重裁 |
| D-45 | 41 | P2 | `budget-own-skill-surface` | 28 份 `SKILL.md` 加载面预算与 checker |
| F-188 | 39 | P2 | `decouple-article-thesis-wording` | 文章「题眼」措辞去耦合 |

触碰路径集（初判）：`norms/team/AGENTS-article.md`、`docs/charter.md`、`README.md`、`docs/architecture/compatibility.md`、`cli/package.json`、`dsh/andops.yaml`、全部 `skills/*/SKILL.md`（description 面）、`articles/`、外部 myagent 仓文章（仅记录）。

### 批 I｜尾部收尾（2 条 / 83 分 · 波 5）

| 编号 | 分 | 档 | 拟立 change | 要点 |
|---|---|---|---|---|
| F-178 | 46 | P2 | `unify-norm-link-base` | 规范正文相对链接基址不统一（全域改写） |
| F-156 | 37 | P2 | `raise-cli-node-baseline` | CLI 自举基线允许已 EOL 的 Node |

触碰路径集：全部 `norms/**/*.md`（链接基址）、`cli/package.json`、`cli/package-lock.json`、`norms/agents-defaults.yaml`（runtime 段）、`norms/team/AGENTS-code.md`。

> 批 I 必须最后执行：`norms/` 全域改写会与波 1–4 的任何规范文件改动冲突。

## 四、波次与并行规则

| 波次 | 并行批 | 条 | 同波零共用依据 |
|---|---|---|---|
| 波 1 | A ∥ B | 15 | A 占引擎（inventory / ledger / volume / audit-skill）+ deploy 默认根；B 占生命周期契约 / tidy / `dsh/andops.yaml` / governance 模板。文件集不交 |
| 波 2 | C ∥ D | 12 | C 占 `ledger.py` / `worktree_merge_check.py` / `retired-names.yaml` / 台账与收口 SKILL；D 占根 `AGENTS.md` / `AGENTS-docs.md` / 模板 / schema。文件集不交 |
| 波 3 | E ∥ F | 15 | E 占 `deploy/` / 验证流水线 / 报告 schema 与模板 / qualify 标准；F 占 `AGENTS-docs.md` / `docs/` / 内容面 SKILL。同 skill 目录不同文件，行级不交 |
| 波 4 | G ∥ H | 11 | G 占 `AGENTS-skill` / `AGENTS-priority` / `check_norms` / `norms_resolver` / mode system；H 占 charter / compatibility / 全部 `SKILL.md` description / article 规范。文件集不交 |
| 波 5 | I | 2 | 全域链接改写 + CLI 基线，须在波 1–4 全部合并后执行 |

跨波串行依据（后波才能动前波文件）：

- `ledger.py`：波 1（F-185）→ 波 2（F-186）
- `docs/reference/skill-map.md`：波 1（B D-22）→ 波 2（C D-39）→ 波 3（F F-129）
- `templates/governance-report.md`：波 1（B F-70）→ 波 2（D D-41）→ 波 3（E F-177）
- `AGENTS-docs.md`：波 2（D D-41）→ 波 3（F F-129 / F-154 / F-155）
- `worktree_merge_check.py`：波 2（C F-186 / F-174）→ 波 3（E F-58）
- `deploy.sh` / `AGENTS-deploy.md`：波 1（A D-47）→ 波 3（E D-23 / D-28 / F-58）
- `aind-feature-qualify` / `aind-feature-admit` SKILL：波 2（C F-179 / D-39）→ 波 3（F F-14）
- `norms/` 全域：波 5（I F-178）晚于所有规范改动

**执行约束（不变）**：

1. 一次派发执行 = 一个 `feat_dir`：逐条 `append` dispatch 事件（各自一笔提交）→ `precommit` → push → 建**一棵** worktree → 会话迁入
2. 锁定先于建树；建树失败只记异常，台账行保留
3. 本会话只能迁入一棵树；同波另一批的树建好后由新会话进入（波内两批可同时开）
4. 承接三段：`承接: 2026.12.05-<feat_dir>/<feat_dir>/feature/<feat_dir>`
5. 后波开工前须等前波合并（`aind-feature-admit`），否则共享文件冲突

## 五、未入批 7 条与处置

| 编号 | 分 | 现状 | 处置建议 |
|---|---|---|---|
| F-121 | 52 | stale，承接 change 已归档 | 交 `aind-workitem-close` 关闭 |
| F-142 | 51 | 与 F-137 同对象（`runs` 体积）：F-137 = 预算瘦身、F-142 = 原始件外置 | 两者合并裁决，或 A 批落地后单独立批；**不与 F-137 同批** |
| F-118 | 60 | 记因行（「不另立 change」：计量→D-44 / 预算→D-45 / 引擎输出→F-185） | 随 A 批落地后复核关闭 |
| F-183 | 42 | 记因行（「下轮复核 + 证据档案瘦身」） | 随 A 批（F-137）落地后复核关闭 |
| F-45 | 40 | stale，去向缺拟立名（状态内有 `align-closeout-testplan-prose`） | 先在去向补拟立名（可沿用状态内名），再入 E 批重派 |
| F-06 | 28 | stale，去向缺拟立名（状态内有 `conform-qualify-report`） | 同上 |
| D-08 | 28 | 「未立项（与 F-88 同题合并裁决）」 | 随 G 批 F-88 一并裁决后关闭 |

> 另 11 条暂缓行（F-12 / F-13 / F-16 / F-37 / F-57 / F-72 / F-147 / F-148 / D-03 / D-04 / D-05）仍在弃选面：复议触发点未到，不进任何批。

## 六、等价拆分（若想少开迭代）

按波合并即 5 个迭代：

| 迭代 | 批 | 条 | 分 |
|---|---|---|---|
| 迭代 1 | A + B | 15 | 758 |
| 迭代 2 | C + D | 12 | 596 |
| 迭代 3 | E + F | 15 | 651 |
| 迭代 4 | G + H | 11 | 422 |
| 迭代 5 | I | 2 | 83 |

两种口径差别只在「一次开几个会话 / 一棵树装几条」；台账锁定、承接三段、波次串行规则不变。

## 七、待你确认

- 采用 **9 批（9 棵并行树）** 还是 **5 迭代（按波合并）**？
- 从哪一波开工（建议波 1：A + B，零共用、含唯一 P0）？
- 未入批 7 条处置：F-121 是否交 close；F-142 是否并入 F-137 裁决；F-45 / F-06 是否补名后重派。
