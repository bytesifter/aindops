# 集成收口报告 20261121-104500

- 时间：2026-11-21 10:45:00
- 应用：andops
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 3 个分支（10 个 change：`skill-input-hardening` 6 / `article-quality-overhaul` 3 / `split-ring-planning-two-parts` 1）；未合并 2 个（`ledger-systemization` / `reclaim-and-fingerprint-scope`，均为证据未兑现）。
- 归档 10 个 change（全部 `skip_specs` 零 delta，`openspec validate --strict` valid）；T1 结构提交与报告骨架已提交推送；T2 集成验证四层结果见「master 集成验证结果」。
- 需要你处理：内容面审计三面均报「不通过」（确证 15 项已记账并给台账去向）；2 个未合并分支需回 `and-feature-qualify` 重验（`reverify` 块原样透传）；存量残留 2 项（`feature/closeout-report-conformance` 工作树、`split-ring-planning-two-parts` 同名无前缀分支）交 `and-env-tidy` / `and-feature-discard`。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| `feature/skill-input-hardening` | `2026.11.20-skill-input-hardening` | `align-skill-entry-anchors` / `fix-check-json-arg-position` / `harden-declaration-face-uniqueness` / `make-skill-inputs-executable` / `refuse-duplicate-job-handle` / `scope-and-shard-inventory-output` | unit `needed` + systest `needed`；e2e `not_needed`（带理由：零工作负载、契约组已由 systest 离线覆盖） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（引擎 `allowed=true`、`reasons=[]`；评估器 `allow`；任务 60/60） | 已合并（`--no-ff`，`768d7283`，形态 ok） | 成功（合并前已推 origin；合并后远端分支已删，尖端 `43ee655a`） |
| `feature/article-quality-overhaul` | `2026.11.20-article-quality-overhaul` | `fix-engine-silent-pass` / `add-article-human-voice-clause` / `add-cross-article-ref-clause` | unit `needed`；systest / e2e `not_needed`（各带理由：契约面零触及、零工作负载） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（引擎 `allowed=true`、`reasons=[]`；评估器 `allow`；任务 23/23） | 已合并（`--no-ff`，`83e850a4`，形态 ok） | 成功（合并前已推 origin；合并后远端分支已删，尖端 `0a08e590`） |
| `feature/split-ring-planning-two-parts` | `2026.11.21-split-ring-planning-two-parts` | `split-ring-planning-two-parts` | 三层全 `not_needed`（各带非空理由：纯规划文档、无被测单位变化） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（引擎 `allowed=true`、`reasons=[]`；评估器 `allow`；任务 7/7） | 已合并（`--no-ff`，`e834e30c`，形态 ok） | 成功（合并前已推 origin；合并后远端分支已删，尖端 `7b090969`） |
| `feature/ledger-systemization` | `2026.11.20-ledger-systemization` | `ledger-event-store` / `ledger-query-dispatch` / `repo-volume-budget` | unit `needed`；systest / e2e `not_needed`（带理由 + 人确认；零工作负载） | 迭代=ok / R=missing / D=missing / T=missing / 互引=broken | 未过（unit/andops 证据缺失；2 个存量迭代缺三件套；本迭代 test-plan 互引断裂；`shell-syntax` 无证据） | 未合并 | — |
| `feature/reclaim-and-fingerprint-scope` | `2026.11.20-reclaim-and-fingerprint-scope` | `converge-fingerprint-exclude-face` / `converge-unclean-target-worktree-reclaim` / `upgrade-session-delete-channel` | unit `needed`；systest / e2e `not_needed`（带理由） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 未过（unit/andops 证据缺失；`shell-syntax` 证据指纹不一致视同未执行） | 未合并 | — |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-openspec.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定。五分支均未声明纯文档豁免（`pure_doc.review=not_declared`），三件套照常判定。门禁读面 `--dir` 全部指向**待判 feature worktree**（非 master），`--branch` / 迭代名显式给定。
- 证据寻址：`skill-input` 的 `evidence_source={unit/andops, unit/cli, systest/andops}`、指纹 `7a2078e0`（606/606、117 例 115 passed/2 skipped、29/29）；`article` 的 `evidence_source={unit/andops, unit/cli}`、指纹 `84fb42e9`（542/542、117 例 115 passed/2 skipped）；`split-ring` 仅静态检查 `latest/checks/shell-syntax.json` rc=0、指纹 `010c24fc`（三层表态 `not_needed` 故无层证据义务）。三份 `summary.json` 的 `status=pass`、`carrier=shared-runner`、计数五桶齐全。
- `machine_pinning`（advisory）：`skill-input` 1 条（`align-skill-entry-anchors/proposal.md:5`，`dated=false`）、`reclaim-and-fingerprint-scope` 1 条（`converge-unclean-target-worktree-reclaim/proposal.md:9`，`dated=false`），其余三分支 `items=[]`；全部 `exempted_changes=[]`。条目 ≠ 违规，按 `norms/AGENTS-deploy.md` §九 判「指令式表述宜改机制表述」提示，**不入未合并原因、不阻断**。
- 合并前 `worktree_merge_form.py` 三次均 `pending`；合并后均 `verdict=ok`（`merge_sha` 如上表）。合并顺序 = skill-input → article → split-ring（合并前以 `git merge-tree` 链式模拟四种顺序，均无冲突）。
- 评估器读取结论：`and-feature-assess` 对三分支 `recommended_disposition=allow`（语义 findings 全 `pass`，另加 1 条 `machine_pinning` warning）；两个未合并分支 `block`（机械面 `evidence.unit=missing` 等）。本 skill 读取 disposition + 安全红线后判定 `allowed`：三分支放行、两分支阻断，理由与上表一致。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| `2026.11.20-article-quality-overhaul` | R-1/R-2→D1/D2→unit(andops)；R-3/R-4→D4/D5→静态守卫 `check_norms`；R-5→D3/D5→unit(cli)；R-6→D6→基线报告 `dev-notes/analysis/article-voice-baseline-20261120.md` | 对齐 | 六条需求均有可验收判据且判据在 `test-plan.md` 通过标准节以同一 R 编号出现；R-6 的交付物经树核对存在（`git cat-file -e` 通过），无缺口 |
| `2026.11.20-skill-input-hardening` | R-1…R-6 → D1…D6，由 unit（引擎 / 契约守卫）+ systest（`entry-contract` 套件）+ static（`shell-syntax`）三层通过标准承接；R-3/R-4 另有源码形态断言 | 对齐 | `requirements.md` 判据摘要、`design.md` 决策摘要、`test-plan.md` 覆盖映射三方逐项可追（AGENTS-docs.md §1.8 语义判据） |
| `2026.11.21-split-ring-planning-two-parts` | R-1…R-6 → 本迭代技术决策 → `test-plan.md` 覆盖映射 + 六文件纪律自检（三层全 `not_needed` 带理由） | 对齐 | 六条需求逐项有判据摘要与验证通道；无 needed 层故无层证据义务，链无缺口 |
| `2026.11.20-ledger-systemization` | 未判 | 未判 | 门禁机械面已阻断（证据缺失 + 三件套缺项），语义面未进入复核（不构成对放行的推断） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| `align-skill-entry-anchors` | 过（unit+systest needed / e2e not_needed） | 已归档为 `2026-11-21-align-skill-entry-anchors` | 不适用（`.openspec.yaml` 声明 `skip_specs`，零 delta） | 是（T1 结构提交） |
| `fix-check-json-arg-position` | 同上 | 已归档为 `2026-11-21-fix-check-json-arg-position` | 不适用（`skip_specs`） | 是 |
| `harden-declaration-face-uniqueness` | 同上 | 已归档为 `2026-11-21-harden-declaration-face-uniqueness` | 不适用（`skip_specs`） | 是 |
| `make-skill-inputs-executable` | 同上 | 已归档为 `2026-11-21-make-skill-inputs-executable` | 不适用（`skip_specs`） | 是 |
| `refuse-duplicate-job-handle` | 同上 | 已归档为 `2026-11-21-refuse-duplicate-job-handle` | 不适用（`skip_specs`） | 是 |
| `scope-and-shard-inventory-output` | 同上 | 已归档为 `2026-11-21-scope-and-shard-inventory-output` | 不适用（`skip_specs`） | 是 |
| `fix-engine-silent-pass` | 过（unit needed / systest+e2e not_needed） | 已归档为 `2026-11-21-fix-engine-silent-pass` | 不适用（`skip_specs`） | 是 |
| `add-article-human-voice-clause` | 同上 | 已归档为 `2026-11-21-add-article-human-voice-clause` | 不适用（`skip_specs`） | 是 |
| `add-cross-article-ref-clause` | 同上 | 已归档为 `2026-11-21-add-cross-article-ref-clause` | 不适用（`skip_specs`） | 是 |
| `split-ring-planning-two-parts` | 过（三层 not_needed 带理由） | 已归档为 `2026-11-21-split-ring-planning-two-parts` | 不适用（`skip_specs`） | 是 |

- 归档资格在合并**之后**重新求值（未沿用合并前 `classify` 快照）：10 个 change 关联分支「当前」已合并 master，`openspec list` 报 `✓ Complete`；`openspec validate --strict` 全部 valid（`skip_specs` 零 delta 属一等结局，非「未覆盖」）。
- 归档形态复核：三个「已合并」身份进入归档的对象均以 `feature` 尖端 SHA 跑 `worktree_merge_form.py` 历史形态判定，`verdict=ok`（有合并提交、两父正确），无 `bypassed`。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: skill-input-hardening + article-quality-overhaul + split-ring-planning-two-parts master 收口` | 成功 | T1 结构提交：三个合并节点 + 10 个归档移动 + 三迭代 `lifecycle.json` admit 更新 |
| M | `docs(admit): 集成收口报告骨架 20261121-104500` | 成功 | T1 报告骨架提交；T2 只填空与追加 |
| M | `docs(ledger): register <编号…>` / `docs(ledger): close <编号…>` | 成功 | 台账归口：内容面 findings 登记 + 承接反查关闭（**独立提交**，不并入收口提交；编号见「台账去向复核」） |

- 收口判定：提交仅限**本次运行产物**（三个合并节点、归档移动、三迭代 `lifecycle.json`、本报告骨架）；`HEAD` 领先 `origin/master` → 发布。两者解耦判定；`in-progress` change 不门控。
- 工作区改动面复核：收口前 `git status` 仅含归档移动（89 条 rename/delete）+ 三份 `lifecycle.json`，无他人代码 / 历史滞留实现；`skills/` ↔ `.dsh/skills/` 副本同步复核 0 处不一致（合并不引入同步差异）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 幂等成功（零工作负载、零镜像）；`up --env test --branch master` 幂等建 ns `andops-master` |
| unit | 已执行 | andops 611/611 pass；cli 117 例（115 passed / 2 skipped / 0 failed）；`carrier=shared-runner`；同指纹 `21f63c38` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass（同指纹；`parallelism.workers=1`） |
| e2e | 已执行 | **fail**（1 例失败；`reason=演练步失败：entry-contract`）——根因见「异常」 |

- T2 执行面：隔离 detached 工作树 `~/.andops/worktrees/andops/master-t2-20261121-104500` @ `origin/master` `a6baaa0d`；显式 `EV_ROOT=<树>/dev-notes/governance/20261121-104500/evidence`、`EV_LATEST=.`（一轮一证据目录）；四层证据同一指纹 `21f63c38`。
- T2 序列：ensure-ready（`check --env test --json` → `{"overall":"pass"}`）→ unit（`test --layer unit --async` ×2 → `wait --job`（两 Job 均 `phase=complete, runner_rc=0`）→ `test --collect`）→ static（同步 `shell-syntax` rc=0）→ `build` → `up` → systest（async → wait → collect）→ e2e（同步，[禁止] async）。判定只读 `summary.json`，不以 wait 退出码作结论。入口未暴露 `warm` → 预热记「不适用」。
- 收证回传（与 qualify 同强度）：21 件 `evidence/**`（`unit`×2 + `systest` + `e2e` + `checks` + `runs/` 4 批）回传入库；验收 ① 文件名集合 21/21 相等 ② 逐件 sha256 21/21 相等 ③ 证据移出且恢复被删的 tracked `report.md` 后 T2 树 `git status --porcelain -uall` = 0 行。T2 树在证据收齐后 `git worktree remove` rc=0（无 `--force`）→ 注册消失 + `DIR_GONE`。
- T2 环境回收：`recycle --env test --branch master` → `{"state":"reclaimed","reason":"删除并复核消失"}`（ns `andops-master` 已消失）；`kubectl get job -A` 无残留；残留 ns 只剩两个未合并分支（`andops-feature-ledger-systemization` / `andops-feature-reclaim-and-fingerprint-scope`，按设计保留）。
- 失败处置：e2e `fail` **不阻断收口**（判据 `integration-standards.md` §8.3），仅出报告驱动新迭代；根因与台账去向见「异常」与「台账去向复核」。
- 收口终态复跑（T2 证据入库与台账 F-131 登记之后，2026-11-21 11:25）：`check_issue_ledger.py` rc=0 / `check_demand_backlog.py` rc=0 / `check_norms.py .` rc=0（errors=0 / warnings=0）/ `check_lifecycle_object_list.py` rc=0（14 个实例文件）——与入库前门禁结论一致，无红树。

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行；失败**不阻断收口**，仅出报告驱动新迭代。T2 覆盖按 `delivery` 全层（不继承任何 feature 计划的 `not_needed`）。
- 环境层适用性：`<声明面根>/andops.yaml` 的 `env=auto` → 环境层适用，按 `delivery` 全层执行；入口未暴露 `warm`（`deploy/deploy.sh` 动词表无 `warm`）→ 预热记「不适用」。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| — | 无（按 `delivery` 全层执行，不继承 feature 计划表态） | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`；复跑时刻 2026-11-21 11:10（入参 `.`） |
| `check_demand_backlog.py` | rc=0 | `[demand-backlog] OK`；同刻复跑 |
| `check_norms.py` | rc=0 | 复跑形态 `python skills/_shared/tests/check_norms.py .` → errors=0 / warnings=0；**注**：标准 §8.3 写的 `check_norms.py norms` 形态实测 rc=1（参数错位，见 F-63），本条以规范体系根 `.` 为准并留痕 |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `skills/_shared/references/lifecycle-object-contract.md` §四）：三迭代 `lifecycle.json` 的 admit 阶段实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表；`state` 用契约 §4.2 闭集；T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| commit-round | commit | 1a6c4538 | ephemeral | repo | admit | promoted | merge | None | 分支尖端 0a08e590ece3957e29271333633bb3d7501dcb68 经 merge 83e850a4c9aeb65d519213ac1b250b7646e68787（--no-ff）入 master；`worktree_merge_form` verdict=ok |  |  |  |
| remote-ref | remote-ref | origin/feature/article-quality-overhaul | ephemeral | repo | admit | reclaimed | reclaim | None | `git push origin --delete feature/article-quality-overhaul` → [deleted]；`ls-remote --heads` 无该 ref；尖端 0a08e590ece3957e29271333633bb3d7501dcb68（还原唯一线索） |  |  |  |
| test-evidence-unit-andops | test-evidence | latest/unit/andops | durable | repo | admit | promoted | promote | None | test-evidence-unit-andops 证据随合并入 master（durable，保留） |  |  |  |
| test-evidence-unit-cli | test-evidence | latest/unit/cli | durable | repo | admit | promoted | promote | None | test-evidence-unit-cli 证据随合并入 master（durable，保留） |  |  |  |
| test-evidence-checks | test-evidence | latest/checks/shell-syntax.json | durable | repo | admit | promoted | promote | None | test-evidence-checks 证据随合并入 master（durable，保留） |  |  |  |
| test-evidence-runs | test-evidence | test-reports/runs/ | durable | repo | admit | promoted | promote | None | test-evidence-runs 证据随合并入 master（durable，保留） |  |  |  |
| local-worktree-feature | local-worktree | .agents/worktrees/article-quality-overhaul | ephemeral | repo | admit | reclaimed | reclaim | None | `git worktree remove` rc=0（无 --force）→ 注册消失 + 目录不存在；判据① 例外：本地 skills/*/__pycache__ 3 目录 8 件、.pytest_cache 5 件；tracked=0 |  |  |  |
| target-worktree-101 | target-worktree | ~/.andops/worktrees/andops/feature/article-quality-overhaul | ephemeral | machine | admit | reclaimed | reclaim | None | 目标机 `git -C ~/.andops/repos/andops.git worktree remove` rc=0（无 --force）→ 复查 DIR_GONE + 注册消失；判据① 例外：目标机 skills/*/__pycache__ 6 目录 72 件、.pytest_cache 4 件（内 .gitignore `*` 自忽略）、cli/node_modules 248 件；tracked=0 |  |  |  |
| k8s-ns-round | k8s-ns | andops-*-article-quality-overhaul | ephemeral | machine | admit | reclaimed | reclaim | None | 入口 `recycle --env test --branch feature/article-quality-overhaul --json` → `{"state":"reclaimed","reason":"删除并复核消失"}`（rc=0） |  | 零工作负载：build 空镜像清单幂等成功，无 ns 产出 | deploy/project.yaml 空镜像清单声明 |
| image-round | image | andops:feature-article-quality-overhaul | ephemeral | machine | admit | not_applicable | build | None | 零工作负载：生产镜像清单为空，`build` 不产出镜像（不适用，保留原始判定） |  | 零工作负载：无镜像产出（build 空集） | deploy/project.yaml 空镜像清单声明 |
| active-change-fes | active-change | fix-engine-silent-pass | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-fix-engine-silent-pass/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） |  |  |  |
| active-change-voice | active-change | add-article-human-voice-clause | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-add-article-human-voice-clause/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） |  |  |  |
| active-change-xref | active-change | add-cross-article-ref-clause | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-add-cross-article-ref-clause/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） |  |  |  |
| master-commit-1 | master-commit | 83e850a4c9aeb65d519213ac1b250b7646e68787 | durable | repo | admit | created | merge | None | 合并提交（两父 768d72832d70a78159faa79e164810957f8cdaa9 + 0a08e590ece3957e29271333633bb3d7501dcb68），`worktree_merge_form` postmerge verdict=ok | None | None | None |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.20-article-quality-overhaul/ | durable | repo | admit | promoted | promote | None | 三件套 + 证据面 + lifecycle.json 随 merge 83e850a4c9aeb65d519213ac1b250b7646e68787 入 master | None | None | None |
| report-admit-1 | report | dev-notes/governance/20261121-104500/report.md | durable | repo | admit | created | report | None | 本轮集成收口报告（T1 骨架 → T2 填空与追加） | None | None | None |
| session-1 | session | N/A（无会话归属该工作树） | ephemeral | host | admit | not_applicable | None | None | inventory 盘点：55 个活跃会话目录均为 D:/code/andops，无会话以该 feature 工作树为目录 → 本地工作树删除前置「会话已归档或不存在」成立 | None | None | None |
| image-tag-1 | image-tag | 无（零工作负载） | ephemeral | machine | admit | not_applicable | None | None | 空镜像清单：registry 无本分支应用镜像 tag；recycle 仅回收 ns（候选为空集免采快照） | None | None | None |
| active-change-1 | active-change | scope-and-shard-inventory-output | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-align-skill-entry-anchors/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） | None | None | None |
| active-change-2 | active-change | make-skill-inputs-executable | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-fix-check-json-arg-position/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） | None | None | None |
| active-change-3 | active-change | fix-check-json-arg-position | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-harden-declaration-face-uniqueness/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） | None | None | None |
| active-change-4 | active-change | refuse-duplicate-job-handle | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-make-skill-inputs-executable/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） | None | None | None |
| active-change-5 | active-change | align-skill-entry-anchors | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-refuse-duplicate-job-handle/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） | None | None | None |
| active-change-6 | active-change | harden-declaration-face-uniqueness | ephemeral | repo | admit | archived | archive | None | `openspec/changes/archive/2026-11-21-scope-and-shard-inventory-output/`（tasks 全勾完；`openspec validate --strict` valid，`.openspec.yaml` skip_specs 零 delta） | None | None | None |
| feature-branch | feature-branch | feature/skill-input-hardening | ephemeral | repo | qualify | created | push | merge | git push -u origin feature/skill-input-hardening 成功（新分支，尖端含三件套提交 c5c052a5） | None | None | None |
| remote-ref | remote-ref | origin/feature/skill-input-hardening | ephemeral | repo | admit | reclaimed | reclaim | None | `git push origin --delete feature/skill-input-hardening` → [deleted]；`ls-remote --heads` 无该 ref；尖端 43ee655aa39e7a7860b809902d1f49f22253bb98（还原唯一线索） | None | None | None |
| local-worktree | local-worktree | D:/code/andops/.agents/worktrees/skill-input-hardening | ephemeral | repo | admit | reclaimed | reclaim | None | `git worktree remove` rc=0（无 --force）→ 注册消失 + 目录不存在；判据① 例外：本地 skills/*/__pycache__ 4 目录 76 件、.dsh/skills/_shared/__pycache__ 1 件、.pytest_cache 5 件；tracked=0 | None | None | None |
| target-worktree | target-worktree | /root/.andops/worktrees/andops/feature/skill-input-hardening | ephemeral | machine | admit | reclaimed | reclaim | None | 目标机 `git -C ~/.andops/repos/andops.git worktree remove` rc=0（无 --force）→ 复查 DIR_GONE + 注册消失；判据① 例外：目标机 skills/*/__pycache__ 6 目录 70 件、.pytest_cache 4 件（内 .gitignore `*` 自忽略）、cli/node_modules 248 件；tracked=0 | None | None | None |
| k8s-ns | k8s-ns | andops-feature-skill-input-hardening | ephemeral | machine | admit | reclaimed | reclaim | None | 入口 `recycle --env test --branch feature/skill-input-hardening --json` → `{"state":"reclaimed","reason":"删除并复核消失"}`（rc=0） | None | None | None |
| job-unit-andops | job | andops-unit-andops-1795226719 | ephemeral | machine | qualify | reclaimed | collect | None | test --layer unit --app andops：pass（606/606，terminal_elapsed 33s）；收证即清（TTL 兜底） | None | None | None |
| job-unit-cli | job | andops-unit-cli-1795226762 | ephemeral | machine | qualify | reclaimed | collect | None | test --layer unit --app cli：pass（117 例 / 115 pass / 2 skip，50s）；收证即清 | None | None | None |
| job-systest-andops | job | andops-systest-andops-1795226820 | ephemeral | machine | qualify | reclaimed | collect | None | test --layer systest --app andops：pass（29/29 套件，23s）；收证即清 | None | None | None |
| job-static-shell-syntax | job | andops-static-shell-syntax-1795226853 | ephemeral | machine | qualify | reclaimed | collect | None | test --layer static：shell-syntax rc=0；证据落 latest/checks/shell-syntax.json；同步执行后即清 | None | None | None |
| test-evidence | test-evidence | dev-notes/feature/2026.11.20-skill-input-hardening/test-reports/ | durable | repo | admit | promoted | promote | None | test-evidence 证据随合并入 master（durable，保留） | None | None | None |
| report-qualify | report | dev-notes/feature/2026.11.20-skill-input-hardening/test-reports/qualify-report.md | durable | repo | admit | promoted | promote | None | 本报告（门禁判定 / 11 步 / 偏差记账 / 三件套对齐 / 内容面审计 / 台账参与） | None | None | None |
| report-consistency | report | dev-notes/feature/2026.11.20-skill-input-hardening/test-reports/consistency-report.md | durable | repo | admit | promoted | promote | None | 可复核 CRITICAL 数 0；openspec doctor rc=0 + 6/6 validate | None | None | None |
| report-norm-audit | report | dev-notes/feature/2026.11.20-skill-input-hardening/test-reports/norm-audit.md | durable | repo | admit | promoted | promote | None | norm 增量面：8 检查器 rc=0，0 CRITICAL / 0 WARNING / 1 SUGGESTION | None | None | None |
| feat-commit | commit | c5c052a5 | ephemeral | repo | admit | promoted | merge | None | 分支尖端 43ee655aa39e7a7860b809902d1f49f22253bb98 经 merge 768d72832d70a78159faa79e164810957f8cdaa9（--no-ff）入 master；`worktree_merge_form` verdict=ok | None | None | None |
| master-commit-1 | master-commit | 768d72832d70a78159faa79e164810957f8cdaa9 | durable | repo | admit | created | merge | None | 合并提交（两父 656bc6c9ad236f820d0df219b0915c4ba8225a89 + 43ee655aa39e7a7860b809902d1f49f22253bb98），`worktree_merge_form` postmerge verdict=ok | None | None | None |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.20-skill-input-hardening/ | durable | repo | admit | promoted | promote | None | 三件套 + 证据面 + lifecycle.json 随 merge 768d72832d70a78159faa79e164810957f8cdaa9 入 master | None | None | None |
| report-admit-1 | report | dev-notes/governance/20261121-104500/report.md | durable | repo | admit | created | report | None | 本轮集成收口报告（T1 骨架 → T2 填空与追加） | None | None | None |
| session-1 | session | N/A（无会话归属该工作树） | ephemeral | host | admit | not_applicable | None | None | inventory 盘点：55 个活跃会话目录均为 D:/code/andops，无会话以该 feature 工作树为目录 → 本地工作树删除前置「会话已归档或不存在」成立 | None | None | None |
| image-tag-1 | image-tag | 无（零工作负载） | ephemeral | machine | admit | not_applicable | None | None | 空镜像清单：registry 无本分支应用镜像 tag；recycle 仅回收 ns（候选为空集免采快照） | None | None | None |
| src-1 | source | README.md + docs/（5 文件） | ephemeral | repo | qualify | active | push | gate | 提交 1d6b13a0（docs(规划) 六文件）；分支已推 origin；lifetime 由 qualify 的「ephemeral（工作区）/ durable（master）」规范为契约值 ephemeral（admit 修正 C 表 schema 违例） | None | None | None |
| commit-1 | commit | 1d6b13a0 | ephemeral | repo | admit | promoted | merge | None | 分支尖端 7b090969e16833ce7c8d093b3b98f2fdcd366621 经 merge e834e30cea94ec5172cf10786258c56bb31d4e52（--no-ff）入 master；`worktree_merge_form` verdict=ok；lifetime 由 qualify 的「ephemeral（分支）」规范为契约值 ephemeral（admit 修正 C 表 schema 违例） | None | None | None |
| branch-1 | feature-branch | feature/split-ring-planning-two-parts | ephemeral | repo | admit | reclaimed | reclaim | None | 本地分支 feature/split-ring-planning-two-parts 已 `git branch -d`（已并入 master，`--unset-upstream` 去误拒）；尖端 7b090969 | None | None | None |
| remote-ref-1 | remote-ref | origin/feature/split-ring-planning-two-parts | ephemeral | repo | admit | reclaimed | reclaim | None | `git push origin --delete feature/split-ring-planning-two-parts` → [deleted]；`ls-remote --heads` 无该 ref；尖端 7b090969e16833ce7c8d093b3b98f2fdcd366621（还原唯一线索） | None | None | None |
| evidence-1 | test-evidence | dev-notes/feature/2026.11.21-split-ring-planning-two-parts/test-reports/ | durable | repo | admit | promoted | promote | None | evidence-1 证据随合并入 master（durable，保留） | None | None | None |
| report-1 | report | dev-notes/feature/2026.11.21-split-ring-planning-two-parts/test-reports/qualify-report.md | durable | repo | admit | promoted | promote | None | 随验证产物提交入库（产物必达） | None | None | None |
| master-commit-1 | master-commit | e834e30cea94ec5172cf10786258c56bb31d4e52 | durable | repo | admit | created | merge | None | 合并提交（两父 83e850a4c9aeb65d519213ac1b250b7646e68787 + 7b090969e16833ce7c8d093b3b98f2fdcd366621），`worktree_merge_form` postmerge verdict=ok | None | None | None |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.21-split-ring-planning-two-parts/ | durable | repo | admit | promoted | promote | None | 三件套 + 证据面 + lifecycle.json 随 merge e834e30cea94ec5172cf10786258c56bb31d4e52 入 master | None | None | None |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/dsh-e87f0e4b-0e97/.agents/worktrees/split-ring-planning-two-parts | ephemeral | repo | admit | reclaimed | reclaim | None | 嵌套 worktree 已 `git worktree remove` rc=0（无 --force）→ 注册消失 + 目录不存在；判据① 例外：本地 skills/_shared/__pycache__ 1 + .dsh/skills/_shared/__pycache__ 1，共 8 件；tracked=0 | None | None | None |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/split-ring-planning-two-parts | ephemeral | machine | admit | reclaimed | reclaim | None | 目标机 `git worktree remove` rc=0（无 --force）→ DIR_GONE + 注册消失；判据① 例外：目标机 skills/_shared/__pycache__ 1 目录 5 件；tracked=0 | None | None | None |
| k8s-ns-1 | k8s-ns | andops-feature-split-ring-planning-two-parts | ephemeral | machine | admit | reclaimed | reclaim | None | 入口 `recycle --env test --branch feature/split-ring-planning-two-parts --json` → state=reclaimed「删除并复核消失」（rc=0） | None | None | None |
| report-admit-1 | report | dev-notes/governance/20261121-104500/report.md | durable | repo | admit | created | report | None | 本轮集成收口报告（T1 骨架 → T2 填空与追加） | None | None | None |
| session-1 | session | N/A（无会话归属该工作树） | ephemeral | host | admit | not_applicable | None | None | inventory 盘点：55 个活跃会话目录均为 D:/code/andops，无会话以该 feature 工作树为目录 → 本地工作树删除前置「会话已归档或不存在」成立 | None | None | None |
| image-tag-1 | image-tag | 无（零工作负载） | ephemeral | machine | admit | not_applicable | None | None | 空镜像清单：registry 无本分支应用镜像 tag；recycle 仅回收 ns（候选为空集免采快照） | None | None | None |

| t2-worktree | target-worktree | /root/.andops/worktrees/andops/master-t2-20261121-104500 | ephemeral | machine | admit | reclaimed | reclaim | - | detached @ origin/master `a6baaa0d`；`git worktree remove` rc=0（无 --force）→ 注册消失 + `DIR_GONE`；移出证据后树内 `git status --porcelain -uall` = 0 行 | null | null | null |
| t2-job-unit-andops | job | andops-unit-andops-21f63c38 | ephemeral | machine | admit | reclaimed | collect | - | unit/andops status=pass（611/611），`test --collect` 后即删 Job（TTL 兜底） | null | null | null |
| t2-job-unit-cli | job | andops-unit-cli-21f63c38 | ephemeral | machine | admit | reclaimed | collect | - | unit/cli status=pass（117 例：115 passed / 2 skipped），收证后即删 Job | null | null | null |
| t2-job-systest | job | andops-systest-andops-21f63c38 | ephemeral | machine | admit | reclaimed | collect | - | systest/andops status=pass（29/29），收证后即删 Job | null | null | null |
| t2-job-static | job | andops-static-shell-syntax-1795229291 | ephemeral | machine | admit | reclaimed | collect | - | static/shell-syntax rc=0，同步收证后即清 Job | null | null | null |
| t2-k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | e2e 演练末尾 `recycle` 自闭环 + 诊断残留清后复跑 `recycle --branch master --json` → `{"state":"reclaimed","reason":"删除并复核消失"}`；复核 `kubectl get ns` 无 `andops-master`、无 Job 残留 | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261121-104500/evidence/ | durable | repo | admit | promoted | promote | - | 21 件（unit ×2 + systest + e2e + checks + runs 4 批）；指纹 `21f63c38`；回传验收 ① 21/21 ② 逐件 sha256 21/21 ③ 树 0 行 | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| `feature/ledger-systemization` | `2026.11.20-ledger-systemization` | `ledger-event-store` / `ledger-query-dispatch` / `repo-volume-budget` | unit `needed`；systest / e2e `not_needed`（带理由） | unit/andops 证据缺失（指纹 `9579bd0` 无匹配证据）；2 个存量迭代（`2026-10-24-upgrade-buildkit-and-realign-gc-policy` / `2026-11-07-recast-worktree-audit-report-for-human-reading`）三件套缺失；本迭代 `test-plan` 互引断裂（未以 `R-<n>` 标识引用覆盖的需求项）；`static_checks` 已声明但 `shell-syntax` 无证据 |
| `feature/reclaim-and-fingerprint-scope` | `2026.11.20-reclaim-and-fingerprint-scope` | `converge-fingerprint-exclude-face` / `converge-unclean-target-worktree-reclaim` / `upgrade-session-delete-channel` | unit `needed`；systest / e2e `not_needed`（带理由） | unit/andops 证据缺失（指纹 `412dccc` 无匹配证据）；`shell-syntax` 证据指纹与当前代码不一致（视同未执行，重跑即愈）；`master_ahead_commits=1`（需先同步主干再重验） |

- **`reverify` 重验指引（引擎原样透传，回 `and-feature-qualify` 的交接基座）**
  - `feature/ledger-systemization`：`expected_fingerprint=9579bd0d4b00cd25ead5ec1ee4c7093fd5a5bcb5bc994077dc44e5669565e72b`；`needed_layers={"unit":["andops","cli"]}`；`machine_pointer=101`；`master_ahead_commits=0`。
  - `feature/reclaim-and-fingerprint-scope`：`expected_fingerprint=412dccca62b3f765718b50a15228a6f86b4d69064d49845a45c688dda7068698`；`needed_layers={"unit":["andops","cli"]}`；`machine_pointer=101`；`master_ahead_commits=1`。
  - 块不是豁免通道；字段语义的唯一权威是 `skills/_shared/worktree_merge_check.py` docstring「输出」段。未合并两分支的本地 / 目标机载体与 ns **保留**（不回收），交回 feature 侧重验。
- 存量补课项（未登记则本轮不阻断）：2 个存量迭代缺三件套属「存量不追溯」范围内，但引擎在准入面上仍阻断——是否补课或豁免由人裁（本轮记原因，不改存量）。

## 内容面审计

> 按迭代页脚 `**内容面**`（缺省 `code`）在**准入时刻**实跑对应审计能力；三面结论写入本节并同步台账去向。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| `2026.11.20-article-quality-overhaul` | mixed（命中 norm 面；article / code 面判无对象） | `and-norm-audit`（准入时刻实跑：确定性检查器 + 八维度语义） | 不通过：确证 4 项 + 待人工确认 9 项 + 信息·通用 6 项（确定性 `check_norms.py .` rc=0 / errors=0 / warnings=0） | 本报告本节 |
| `2026.11.20-skill-input-hardening` | mixed（命中 norm 面；design / article 面无对象；code 面无 audit 面） | `and-norm-audit`（同上，另附 `check_skill_contracts.py` rc=0） | 不通过：确证 6 项 + 待人工确认 8 项 + 信息·通用 5 项（确定性 `check_norms.py .` rc=0 / 0 error；`check_skill_contracts.py` rc=0） | 本报告本节 |
| `2026.11.21-split-ring-planning-two-parts` | design | `and-design-audit`（准入时刻实跑三关） | 不通过：三关 5 项不合规（本轮新增 2 + 存量 3；规范门禁未命中，doc_types 无冲突 / 空缺） | 本报告本节 |

### 确证 findings（记账 + 台账去向，不阻断合并）

| 迭代 | 维度 / 关 | status | source | reason | 去向 |
|------|-----------|--------|--------|--------|------|
| article | ④ 内部一致性 | fail | `norms/AGENTS-article.md:206` vs `:216`/`:218` | §3.9 同一记法给出三种不相容篇号形态（`A0x` / `A11`·`A13` / `A\d+`） | 台账登记（见「台账去向复核」） |
| article | ④ 内部一致性 | fail | `norms/AGENTS-article.md:206`、`:210` | §3.9 三段判据互斥：合法记法「A11 §十」「见《篇名》第N节」均不满足「可寻址 = 系列编号+篇名或正式链接」 | 台账登记（同上，同源合并） |
| article | ③ 边界与重复 | fail | `skills/and-article-validate/SKILL.md:55` | 复述 norms 规则正文「判定只作提示、改稿终审在人」且无指针（同义义务已在同文件 `:44`） | 台账登记 |
| article | ⑤ 可执行性 | fail | `skills/and-article-validate/SKILL.md:3`、`:55`、`:96` | 行为正文两处变更但 frontmatter `version` 仍 `0.4.0`（未提升版本锚） | 台账登记 |
| skill-input | ⑥ 元数据 | fail | `skills/and-*/SKILL.md:3`（28 份 + `.dsh/` 28 份副本） | `version` 首点畸变（master `0.12.0` → `.0.12.2`），非合法文件修订号，版本锚失效 | 台账登记 |
| skill-input | ④ 内部一致性 | fail | `skills/_shared/references/skill-input-contract.md:42` | 同句内「脚本路径相对仓库根」与示例 `../_shared/...`（skill 目录相对）互斥，守卫按 `ROOT/…` 拼接会判「脚本不存在」 | 台账登记 |
| skill-input | ⑤ 可执行性 | fail | `norms/agents-defaults.yaml:386` | 注释断言 `cli/src/hosts.ts` 读该段，实际未改、仍硬编码 `HOST_PROFILES`（违反 §六.6 事实纪律） | 台账登记 |
| skill-input | ③ 边界与重复 | fail | `norms/AGENTS-skill.md:35` | 入参表产物形态规则（六列 / 闭集 / 绑定写法）本体落在 skill 参考文件，规范侧只剩指针（按 §六.8 Q1 归属错位） | 台账登记 |
| skill-input | ② 交叉引用 | fail | `norms/AGENTS-skill.md:35` | 以判据权威方式引用 skill 参考文件，但「A 加载 ⇒ B 加载」不成立且未在 A 内本地完整表述（违反 §六.4） | 台账登记（同上，同源合并） |
| skill-input | ⑤ 可执行性 | fail | `skills/_shared/references/skill-input-contract.md:12` | 「入参表上方必须有一行说明」无守卫断言（I6a/I6b/I6c 不覆盖），违反 `AGENTS-skill.md` §四 | 台账登记 |
| split-ring | 位置关 | 不合规 | `docs/reference/loops.md`、`docs/reference/skill-map.md` | `docs/reference/` 不在 `AGENTS-docs.md` §1.8 层 2 目录枚举，而规范自身又引用该目录（规范自引未声明落点） | 台账登记 |
| split-ring | 内容关 | 不合规 | `docs/reference/skill-map.md` §6 | 新增 §6.3 仅记承载，缺缺口行与台账锚（与 `charter` §七 / `loops` §4 同源声明不一致） | 台账登记 |
| split-ring | 结构关 | 不合规 | `docs/charter.md`、`docs/reference/skill-map.md`、根 `README.md` | 存量欠账三项：`charter` 缺「读者」「不覆盖」段；`skill-map` 4 个 ASCII 图代码块空标注 fence；根 `README` 无「特性」 | 台账登记（三项同源合并一条） |
| split-ring | 内容关 | 不合规 | `docs/architecture/system-model.md` §3 | 新增「机制部分载体（entry / 引擎脚本 / 台账 / 声明面）」词汇超出同文 §2 载体集合（skill / entry / CLI）；「两部分缺一，环不闭环」构成第二套闭环判据 | 台账登记 |

- 处置依据：`gate-rubric.md` §三 `content_face` 的失败含义 = 「调而不记 / 结论不足」；本轮三面均实跑并留痕，故内容面判 `pass`，findings 记账并给去向（先例 `dev-notes/governance/20261120-181126/report.md`「内容面审计」节，norm 面 fail 而记账不阻断）。
- 待人工确认项（共 17 条：article 9 / skill-input 8）**不阻断**，已在审计结论中逐条给证据强度；需人裁决的典型 3 条：`norms/business/` 三文件是否入 §二 层体系、`AGENTS-article.md:215-219` 的他仓实测断言是否需出处、`agents-defaults.yaml registry_ui_image: latest` 是否已有承接行。

## 台账去向复核（T2 追加）

- 登记（`docs(ledger): register F-121..F-130`，提交 `28f89239`，已推送）：本轮内容面审计确证项落 **F-121…F-130** 共 10 行（原审 12 项按「同证据 / 同影响面合并」规则归并 2 组：F-123 = 会话 3+4、F-126 = 会话 7+8，另 F-129 三项同源合并）；评分经 `ledger.py score` 复算，未与既有 F-114 / F-116 / F-112 / F-41 等重复。
- 关闭（`docs(ledger): close F-39,F-55,F-56,F-60,F-90,F-91,F-107,F-117,D-21,D-24`，提交 `bfd25fdd`，已推送）：按 `承接:` 迭代段反查命中 **10 行**（`2026.11.20-skill-input-hardening` 6 项：F-39 / F-60 / F-91 / F-107 / F-117 / D-24；`2026.11.20-article-quality-overhaul` 4 项：F-55 / F-56 / F-90 / D-21；`2026.11.21-split-ring-planning-two-parts` **0 行** → 幂等跳过）；关闭依据 = change 名 + merge SHA（`768d7283` / `83e850a4`）+ 归档路径 + 关闭日 `2026-11-21`；已分别移入「已关闭（索引）」/「已交付（索引）」。
- 实施发现（T2 实测）：e2e 集成验证失败 → 登记 **F-131**（评分 `62 [4,4,1,2,4]` / P1 / 待修；去向 `pin-contract-test17-evidence-sandbox`（拟立）），提交 `1cbbb4fc` `docs(ledger): register F-131`，已推送。
- 幂等复核：两本台账 `check_issue_ledger.py` / `check_demand_backlog.py` 均 rc=0；台账行数与编号无重复。

## 异常

| 停止点 | 原因 |
|--------|------|
| 内容面审计 | 三面均报「不通过」（确证 15 项），按「记账 + 去向」处理，不阻断合并；见「内容面审计」 |
| 未合并（2 分支） | 证据未兑现，非本轮缺陷；`reverify` 块已透传，交回 `and-feature-qualify` |
| C 表 schema 修正 | `split-ring` 迭代 `lifecycle.json` 的 `source` / `commit` 行 `lifetime` 由 qualify 写成带注解的非法值（`ephemeral（工作区）/ durable（master）`、`ephemeral（分支）`），admit 按契约 A 表规范为 `ephemeral` 并留痕；`check_lifecycle_object_list.py` 复跑 OK（14 个实例文件） |
| 会话对象 | 三类 feature 工作树均无归属会话（inventory：55 个活跃会话目录均为 `D:/code/andops`）→ `session` 记 `not_applicable`，本地工作树删除前置「会话已归档或不存在」成立；未调用 `archive_session`（无对象可归档） |
| T2 e2e fail（**新缺陷，已登记**） | `entry-contract.test` 组 (17) 7 条断言全红（`pass=230 fail=7 skip=0`），整包 e2e 判 fail。根因经实测定位：该测试文件 `:1098` 的 `unset EV_ROOT EV_LATEST` 之后，组 (17) 的 `run_test_async17` 未重新钉入 `EV_ROOT` 沙箱，而入口对合成分支 `contract-<epoch>` 既无迭代目录、又无 `EV_ROOT` → 按「回落收容已退役」fail-closed 拒跑（stderr：`缺迭代目录：未找到 dev-notes/feature/<YYYY.MM.DD>-contract-<epoch>/` + `deploy: test：迭代目录解析失败`）。全部场景提前拒跑之故，(17-a)/(17-d)「非零退出」断言侥幸绿，其余 7 条文案 / 正常提交 / 同步路径断言红。属 change `refuse-duplicate-job-handle` 本轮引入的测试面缺陷，**不阻断收口**，台账去向见「台账去向复核」 |
| T2 诊断残留（已清理） | 手工复现 (17) 时曾以伪造 `ANDOPS_HOME` 直接提交 1 个 Job 并留下一次性域目录 `dev-notes/governance/20261121-110642/`；已删该目录、复用入口 `recycle --branch master` 回收 ns 与 Job，并在 T2 树内恢复被误删的 tracked `report.md` 与 `cli/dist`（构建产物）→ 树 `status` 0 行后才 `worktree remove` |

## 存量残留对账（T2 追加，非本轮对象）

> 本轮不处置存量（判据 `reclaim-contract.md` §四.4「本轮 / 存量」分界），仅对账并留清单，交 `and-env-tidy`（报告 / 会话回收）与 `and-feature-discard`（乙档 / 丙档）。

| 载体 | 对象 | 事实 | 建议去向 |
|------|------|------|----------|
| 本地 | 分支 `split-ring-planning-two-parts`（无 `feature/` 前缀） | 指向 `656bc6c9`（本轮合并前 master），已并入 master、无 worktree、无会话 | discard 乙档（本地产物 + 分支，判据① 无名下工作树内容） |
| 本地 | 工作树 + 分支 `feature/closeout-report-conformance` | 已并入 master；工作树 `git status` 干净、`openspec/changes` 无活跃 change | 乙档批量授权（判据① 全满足则一次授权） |
| 本地 | 工作树 + 分支 `dsh-e87f0e4b-0e97` | 指向 `656bc6c9`（已并入），非 `feature/*` 命名、无归属会话 | 交 `and-env-tidy` 先判游离态归属再定档 |
| 目标机 | 目录 `~/.andops/worktrees/andops/dev-notes/` | 未被 `worktree list` 注册（8KB 残留，仅 `governance/`），非本轮产物 | 交 `and-env-tidy` 处置（非 git 注册对象） |
| 目标机 | 一次性域 `~/.andops/tmp/andops/` 下多个历史目录（`andops-unit-*` / `a.*` / `*.log` 等） | 历史轮次的 Job 一次性域与日志残留，本轮 T2 未产出任何一次性域（`recycle` 已连带 GC） | 交 `and-env-tidy` / discard 丙档（经入口 `recycle` 或人工确认后清） |
| 目标机 | ns `andops-feature-ledger-systemization` / `andops-feature-reclaim-and-fingerprint-scope` + 两棵 feature 工作树 | **本轮未合并对象**，按设计保留（交回 `and-feature-qualify` 重验） | 不回收（未合并分支的生命周期终点未到） |

- 本轮自身收口终态：本地 master 分支 = `20c8f5a2`（= `origin/master`），工作区干净；3 棵合并工作树 + 3 个合并分支 + 3 个远端 feature ref —— 远端 ref 已删、本地分支已删（`--unset-upstream` 去误拒后 `-d`）、工作树已移除；目标机 3 棵 feature 工作树 + 3 个 ns 已回收。

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径仅此一处）。
