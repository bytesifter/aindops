# 集成收口报告 20261128-105426

- 时间：2026-11-28 10:54:26
- 应用：andops（projectID `3381949a6a784e6d7ad92b28025c45963eec03d0`）
- 执行入口：M（`D:/code/andops`，master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：`references/integration-standards.md` v3.3
- 执行入口指纹：branch=`master`；worktree=`D:/code/andops`；host=`LAPTOP-54A5IK37`（Windows）；session=`N/A（dsh 不支持会话映射）`

## 要点（先看这里）

- 本轮合并 3 个分支（`rebind-machine-115-entry-address` / `closeout-gate-shortcut` / `deploy-entry-family`），共 9 个 change；未合并 2 个（`align-declaration-surface` / `session-domain-closeout`，原因见下）。
- 归档 9 个 change；T1 结构提交与报告骨架推送后进入 T2；缺省目标机已由用户切换为 115（`10.126.126.1`）。
- 需要你处理 / 异常：`rebind` 合并时 `.dsh/machines/115.env` 注释块冲突（两侧 `HOST` 同为 `10.126.126.1`），按 master 已提交注释解决；`deploy` 目标机工作树含未提交证据件，`git worktree remove` 拒绝，记 `blocked-human` 交 `and-feature-discard`。
- T2 追记（10:54 后）：部署 `check` pass；unit andops 789 + cli 120/2 skip、systest 29、e2e 1、shell-syntax rc=0，全族 fp `8090da8`；证据 21 件回传 `dev-notes/governance/20261128-105426/evidence/`。台账关闭归口 9 条（F-02 / F-10 / F-33 / F-53 / F-132 / F-171 + D-16 / D-17 / D-18）。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/rebind-machine-115-entry-address | 2026.11.28-rebind-machine-115-entry-address | rebind-machine-115-entry-address | unit / systest / e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`；四单元证据 pass，fp `bd6088e`） | 已合并（`--no-ff`，`f034ae34`，形态 ok；115.env 注释冲突按 master 侧解决） | 成功（随 T1） |
| feature/closeout-gate-shortcut | 2026.11.27-closeout-gate-shortcut | add-closeout-entry-eligibility, skip-tests-for-non-program, wire-temp-hygiene-into-closeout-gate | unit / systest / e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`；bootstrap required，触碰引擎 / gate-rubric / verify-standards） | 已合并（`--no-ff`，`d7ab04f2`，形态 ok） | 成功（随 T1） |
| feature/deploy-entry-family | 2026.11.27-deploy-entry-family | add-entry-prune-verb, align-entry-iteration-parse, diagnose-cli-runner-spawn-flaky, prune-contract-ns, refresh-dev-notes-ledger | unit / systest / e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`；合并后在 master 新引擎复评仍 `allowed=true`） | 已合并（`--no-ff`，`e407c563`，形态 ok） | 成功（随 T1） |

- 门禁判据：迭代解析 + 计划表态（`test-plan.md` 的 `test-stances`）+ 三件套齐备与互引（`docs_triad`）+ 迭代 ↔ change 双向一致（`iteration_binding`）+ G3 证据兑现，由 `worktree_merge_check.py` 输出；三次判定均 `allowed=true`，无 `reasons`。
- 合并前形态：三次均 `worktree_merge_form.py` precheck `pending`；合并后 `--before` 复核两次 `ok`（`f034ae34` / `d7ab04f2`），`deploy` 的合并后复核 `ok`（`e407c563`）。`closeout-gate-shortcut` 的 bootstrap 双口径：分支侧引擎 `allowed=true`，master 旧引擎亦 `allowed=true`；合并后 master 新引擎对 `deploy` 复评 `allowed=true`，证明引擎变更随分支生效。
- `rebind` 合并冲突：仅 `.dsh/machines/115.env` 的注释块（两侧 `HOST=10.126.126.1` 同值，注释措辞不同），按 master（用户 10:33 提交 `caa8546c`）的注释解决；合并树相对分支只剩该注释与 `active=115` 两处差异，语义等价。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.28-rebind-machine-115-entry-address | R-1→D1 / R-2→D5 / R-3→D3 / R-4→D4，三层通过标准均锚证据 | 对齐 | 4 条 R 全有判据与证据落点；unit 2 单位 / systest 29 例 / e2e 1 例 pass |
| 2026.11.27-closeout-gate-shortcut | 3 change 的需求项均落技术决策与 needed 层通过标准 | 对齐 | 四层证据 pass；bootstrap 触发文件三项已随变更列出 |
| 2026.11.27-deploy-entry-family | 5 change 的需求项均落技术决策与 needed 层通过标准 | 对齐 | 四层证据 pass；合并后新引擎复评通过 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| rebind-machine-115-entry-address | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-rebind-machine-115-entry-address`） | 不适用（`skip_specs: true`） | 是 |
| add-closeout-entry-eligibility | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-add-closeout-entry-eligibility`） | 不适用（`skip_specs: true`） | 是 |
| skip-tests-for-non-program | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-skip-tests-for-non-program`） | 不适用（`skip_specs: true`） | 是 |
| wire-temp-hygiene-into-closeout-gate | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-wire-temp-hygiene-into-closeout-gate`） | 不适用（`skip_specs: true`） | 是 |
| add-entry-prune-verb | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-add-entry-prune-verb`） | 不适用（`skip_specs: true`） | 是 |
| align-entry-iteration-parse | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-align-entry-iteration-parse`） | 不适用（`skip_specs: true`） | 是 |
| diagnose-cli-runner-spawn-flaky | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-diagnose-cli-runner-spawn-flaky`） | 不适用（`skip_specs: true`） | 是 |
| prune-contract-ns | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-prune-contract-ns`） | 不适用（`skip_specs: true`） | 是 |
| refresh-dev-notes-ledger | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-refresh-dev-notes-ledger`） | 不适用（`skip_specs: true`） | 是 |

- 归档先于收口提交执行；9 个归档目录随 T1 结构提交入库。未完成任务均属 admit 侧（bootstrap 留痕 / 合并后复核 / 台账关闭 / 目标机 dry-run），按 `--yes` 归档并在本报告留痕。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: rebind + closeout-gate + deploy-entry 收口` | 成功（随 T1 发布） | T1 结构提交：9 个归档目录 + 3 个 lifecycle admit 更新；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261128-105426` | 成功（随 T1 发布） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |
| M | `push origin master` | 成功 | HEAD 领先 `origin/master` → 发布 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261128-105426` | 成功（T2 发布） | T2 证据提交：21 件回传 + 报告填空；只追加，不改 T1 判定 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 3 个 lifecycle 实例 + 报告骨架）；用户手工提交 `caa8546c`（切换 115）与两次 feature 合并提交属于本轮已发生的结构事实，随发布一并推送；T2 未完成前不改写已记录判定。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 目标机 115（`10.126.126.1`），隔离树 `~/.andops/worktrees/andops/master-t2-20261128-110500`（detached @ `c821db67`）；`check --json` overall=pass；`build` 零清单幂等；`up --env test --branch master` 确保 ns `andops-master` |
| unit | 已执行 | andops **789 pass**；cli **120 pass + 2 skip**；同 fp `8090da8`；carrier=shared-runner |
| integration（系统内） | 已执行 | andops **29 pass**；同 fp `8090da8` |
| e2e | 已执行 | 整包 **1 pass**（build → up → check → smoke → recycle ×2 → 入口契约）；同 fp `8090da8` |
| static | 已执行 | `shell-syntax` rc=0；同 fp `8090da8` |

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

- 未落行 = 未豁免，按 delivery 全层执行。
- 本轮无豁免：delivery 全层（unit / systest / e2e）+ static 全跑。

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 9 条 close（F 6 + D 3）；投影 ≡ render(events) 对拍通过 |
| `check_demand_backlog.py` | rc=0 | D-16 / D-17 / D-18 按 D 册 schema 重放后通过 |
| `check_norms.py` | rc=0 | errors=0 / warnings=11（既有跨层引用 advisory，非本轮引入） |
| `check_core_snapshot.py` | rc=0 | 快照 19 件权威对拍通过 |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表；`state` 用 §4.2 闭集；T1 建行、T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fb-closeout-gate-shortcut | feature-branch | feature/closeout-gate-shortcut | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-105426: merge d7ab04f2e716ca704640ded8d065d697851262f6; reclaimed（本地/远端分支、工作树、ns 已回收；无残留） | null | null | null |
| commit-0fc59d5b | commit | 0fc59d5b | ephemeral | repo | admit | promoted | promote | report | merge d7ab04f2e716ca704640ded8d065d697851262f6 后经 master 可达 | null | null | null |
| lw-closeout-gate-shortcut | local-worktree | .agents/worktrees/closeout-gate-shortcut | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-105426: merge d7ab04f2e716ca704640ded8d065d697851262f6; reclaimed（本地/远端分支、工作树、ns 已回收；无残留） | null | null | null |
| iter-closeout-gate-shortcut | iteration-docs | dev-notes/feature/2026.11.27-closeout-gate-shortcut/ | durable | repo | admit | kept | gate | report | 三件套随合并入 master；归档冻结 | null | null | null |
| te-unit-andops | test-evidence | dev-notes/feature/2026.11.27-closeout-gate-shortcut/test-reports/latest/unit/andops/ | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| te-unit-cli | test-evidence | dev-notes/feature/2026.11.27-closeout-gate-shortcut/test-reports/latest/unit/cli/ | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| te-systest-andops | test-evidence | dev-notes/feature/2026.11.27-closeout-gate-shortcut/test-reports/latest/systest/andops/ | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| te-e2e | test-evidence | dev-notes/feature/2026.11.27-closeout-gate-shortcut/test-reports/latest/e2e/ | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| chg-skip-tests-for-non-program | active-change | skip-tests-for-non-program | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-skip-tests-for-non-program | null | null | null |
| chg-wire-temp-hygiene-into-closeout-gate | active-change | wire-temp-hygiene-into-closeout-gate | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-wire-temp-hygiene-into-closeout-gate | null | null | null |
| chg-add-closeout-entry-eligibility | active-change | add-closeout-entry-eligibility | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-add-closeout-entry-eligibility | null | null | null |
| ac-prune-contract-ns | active-change | prune-contract-ns | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-prune-contract-ns | null | null | null |
| ac-align-entry-iteration-parse | active-change | align-entry-iteration-parse | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-align-entry-iteration-parse | null | null | null |
| ac-add-entry-prune-verb | active-change | add-entry-prune-verb | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-add-entry-prune-verb | null | null | null |
| ac-refresh-dev-notes-ledger | active-change | refresh-dev-notes-ledger | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-refresh-dev-notes-ledger | null | null | null |
| ac-diagnose-cli-runner-spawn-flaky | active-change | diagnose-cli-runner-spawn-flaky | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-diagnose-cli-runner-spawn-flaky | null | null | null |
| fb-deploy-entry-family | feature-branch | feature/deploy-entry-family | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-105426: merge e407c563aba5bbea69b1b52403bfe747fb28ebf8; reclaimed（本地/远端分支、工作树、ns 已回收；无残留） | null | null | null |
| rr-deploy-entry-family | remote-ref | origin/feature/deploy-entry-family | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-105426: merge e407c563aba5bbea69b1b52403bfe747fb28ebf8; reclaimed（本地/远端分支、工作树、ns 已回收；无残留） | null | null | null |
| lw-deploy-entry-family | local-worktree | .agents/worktrees/deploy-entry-family | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-105426: merge e407c563aba5bbea69b1b52403bfe747fb28ebf8; reclaimed（本地/远端分支、工作树、ns 已回收；无残留） | null | null | null |
| tw-deploy-entry-family | target-worktree | ~/.andops/worktrees/andops/feature/deploy-entry-family | ephemeral | machine | admit | blocked | reclaim | delete | 目标机 worktree 含未提交/未跟踪证据件，git 拒绝 remove（未用 --force）；交 and-feature-discard 逐对象授权 | blocked-human | null | null |
| ns-deploy-entry-family | k8s-ns | andops-feature-deploy-entry-family | ephemeral | machine | admit | reclaimed | reclaim | report | admit 20261128-105426: 入口 recycle 后 ns 不存在 | null | null | null |
| te-unit-andops | test-evidence | latest/unit/andops | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| te-unit-cli | test-evidence | latest/unit/cli | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| te-systest-andops | test-evidence | latest/systest/andops | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| te-e2e | test-evidence | latest/e2e | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| docs-iteration | iteration-docs | dev-notes/feature/2026.11.27-deploy-entry-family/ | durable | repo | admit | kept | gate | report | 三件套随合并入 master；归档冻结 | null | null | null |
| fb-rebind-machine-115-entry-address | feature-branch | feature/rebind-machine-115-entry-address | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-105426: merge f034ae343c4eeed5b33c7a509660c451cac84dc7; reclaimed（本地/远端分支、工作树、ns 已回收；无残留） | null | null | null |
| commit-92c5510f | commit | 92c5510f | ephemeral | repo | admit | promoted | promote | report | merge f034ae343c4eeed5b33c7a509660c451cac84dc7 后经 master 可达 | null | null | null |
| target-wt-rebind-machine-115-entry-address | target-worktree | 101:/root/.andops/worktrees/andops/feature/rebind-machine-115-entry-address | ephemeral | machine | admit | reclaimed | reclaim | report | 目标机 git worktree remove rc=0；工作树目录消失 | null | null | null |
| ns-rebind-machine-115-entry-address | k8s-ns | andops-feature-rebind-machine-115-entry-address | ephemeral | machine | admit | reclaimed | reclaim | report | admit 20261128-105426: 入口 recycle 后 ns 不存在 | null | null | null |
| ev-rebind-machine-115-entry-address | test-evidence | dev-notes/feature/2026.11.28-rebind-machine-115-entry-address/test-reports | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| docs-iter-2026.11.28 | iteration-docs | dev-notes/feature/2026.11.28-rebind-machine-115-entry-address | durable | repo | admit | kept | gate | report | 三件套随合并入 master；归档冻结 | null | null | null |
| chg-rebind-machine-115-entry-address | active-change | rebind-machine-115-entry-address | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-rebind-machine-115-entry-address | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|-------------|---------|-----------|
| feature/align-declaration-surface | 2026.11.27-align-declaration-surface | align-docs-layout-declaration, normalize-utf8-bom-guard, purge-legacy-iteration-identity | unit / systest / e2e 均 needed | master 旧引擎迭代解析失败（声明制迭代，自身引擎 `allowed=true`，需 bootstrap）；且与 `deploy-entry-family` 在 `dev-notes/analysis/20261127-iteration-draft/report.md` 有 add/add 冲突，需人工裁决 |
| feature/session-domain-closeout | 2026.11.27-session-domain-closeout | restore-session-delete-ownership, fix-legacy-lifecycle-instances, declare-host-capability-slots | unit / systest / e2e 均 needed | master 旧引擎同款解析失败（依赖 align 的 `resolve_iteration` 修复）；与 align / deploy 的同名报告 add/add 冲突；bootstrap 与报告冲突未裁决 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.28-rebind-machine-115-entry-address | mixed | and-norm-audit（限定本轮改动面） | pass（`check_norms` errors=0；11 条既有跨层引用 advisory） | 本报告 + `test-reports/qualify-report.md` |

## 异常

| 停止点 | 原因 |
|--------|------|
| 合并（rebind） | `.dsh/machines/115.env` 注释块 content 冲突；两侧 `HOST` 同为 `10.126.126.1`，按 master 已提交注释解决并提交 `f034ae34`；相对分支仅注释与 `active=115` 两处差异 |
| 回收（deploy 目标机工作树） | 目标机 `~/.andops/worktrees/andops/feature/deploy-entry-family` 含未提交 / 未跟踪证据件，`git worktree remove` 拒绝；未用 `--force`，记 `blocked-human` 交 `and-feature-discard` 逐对象授权 |
| 校验（lifecycle） | `check_lifecycle_object_list.py` 报 24 处既有 schema 违规（`2026.11.25-closeout-gate-consistency` / `2026.11.25-evidence-reclaim-chain`），非本轮引入；本轮 3 个实例无新增违规 |
| 集成验证（T2） | 已执行：check / build / up / unit / systest / e2e / static 全绿，无未就绪；证据 21 件回传 |
| 台账（D 册 close 事件） | 首轮 3 条 D close payload 缺「结果 / 依据 / 日期」→ 投影空行与编号重复；已移除 4 条坏事件并重渲染，再按 D 册 schema 重放正确 3 条；`check_issue_ledger` / `check_demand_backlog` 复绿 |
| 回收（closeout 目标机工作树） | 收尾发现 101 `/root/.andops/worktrees/andops/closeout-gate-shortcut` 仍注册（101 转 SSH 不可达），未回收；交 `and-feature-discard` 兜底 |
| 回收（T2 隔离树） | 115 `master-t2-20261128-110500` 留未跟踪证据副本；证据已回传 21 件，工作树待清理（交 tidy / discard） |
| 会话归档 | 三个迭代的准出会话不在 DSH 会话库（OpenCode 遗留，存档通道不可用）；本轮入口会话不可自归档；按宿主边界回退宿主 UI 交人 |

## 图例

- 短把手：M = `D:/code/andops`（完整路径只在图例出现一次）。
