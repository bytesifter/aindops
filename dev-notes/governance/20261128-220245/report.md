# 集成收口报告 20261128-220245

- 时间：2026-11-28 22:02:45
- 应用：andops（projectID `3381949a6a784e6d7ad92b28025c45963eec03d0`）
- 执行入口：M（`D:/code/andops`，master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：`references/integration-standards.md` v3.3
- 执行入口指纹：branch=`master`；worktree=`D:/code/andops`；host=`LAPTOP-54A5IK37`（Windows）；session=`N/A（dsh 不支持会话映射）`

## 要点（先看这里）

- 本轮合并 2 个分支（`align-declaration-surface` / `session-domain-closeout`），共 7 个 change；未合并 0。
- 归档 7 个 change；台账关闭归口 8 条（F-97 / F-128 / F-152 / F-153 / F-159 / F-160 / F-172 / F-165）；T1 提交与推送后进入 T2。
- 需要你处理 / 异常：session 分支把四处核心契约只改在 `skills/_shared/references/` 快照面，`check_core_snapshot` 红；已按权威方向把快照正文回写 `norms/core/` 并重跑 `sync_core_snapshot.py`（内容不丢、快照重新生成）；101 上仍留上一轮的 deploy / closeout 目标机工作树；session 工作树一个未提交测试微调已 stash 保留。
- T2 追记（22:02 后）：check / build / up 全过；unit andops **799 pass**、cli **120 pass + 2 skip**、systest **29 pass**、e2e **1 pass**、static `shell-syntax` rc=0；全族 fp `f1ca929`；证据 21 件回传 `dev-notes/governance/20261128-220245/evidence/`。会话归档：`session-26650b34-...`（声明面对齐）与 `session-3af38fb9-...`（会话域收尾）已归档，子代理随父继承。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/align-declaration-surface | 2026.11.27-align-declaration-surface | align-docs-layout-declaration, normalize-utf8-bom-guard, purge-legacy-iteration-identity | unit / systest / e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（分支引擎 `allowed=true`；bootstrap required（引擎 + verify-standards）；master 旧引擎因声明制迭代解析失败为假红） | 已合并（`--no-ff`，`8af72cba`，形态 ok） | 成功（随 T1） |
| feature/session-domain-closeout | 2026.11.27-session-domain-closeout | restore-session-delete-ownership, fix-legacy-lifecycle-instances, declare-host-capability-slots, fix-iteration-draft-report-scope | unit / systest / e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（align 引擎 / 合并后 master 新引擎均 `allowed=true`；binding ok） | 已合并（`--no-ff`，`9d759de0`，形态 ok） | 成功（随 T1） |

- 门禁判据：迭代解析 + 计划表态 + 三件套齐备与互引 + 迭代 ↔ change 双向一致 + G3 证据兑现；两条均 `allowed=true`，无 `reasons`。
- 合并前 `worktree_merge_form.py` precheck 均 `pending`；合并后 `--before` 复核均 `ok`（`8af72cba` / `9d759de0`）。
- align 为 gate-changing change（触碰 `worktree_merge_check.py` / `verify-standards.md`）：分支引擎判 `allowed=true`，master 旧引擎判 `allowed=false`（声明制迭代解析失败）——bootstrap 通道；合并后 master 引擎对 session 复评 `allowed=true`，证明修复随 align 落地。
- 报告落点冲突 F-165 已在分支侧修复（两条报告按迭代改名，`align-declaration-surface` / `session-domain-closeout` 各自独立目录）；`git merge-tree` 对两条均 0 冲突。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.27-align-declaration-surface | 3 change 的 R 项均落技术决策与 needed 层通过标准 | 对齐 | 四层证据 pass，fp `7e30041`；准出报告链覆盖逐条锚定 |
| 2026.11.27-session-domain-closeout | 4 change 的 R 项均落技术决策与 needed 层通过标准 | 对齐 | 四层证据 pass，fp `80b7395`；准出报告链覆盖逐条锚定 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| align-docs-layout-declaration | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-align-docs-layout-declaration`） | 不适用（`skip_specs: true`） | 是 |
| normalize-utf8-bom-guard | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-normalize-utf8-bom-guard`） | 不适用（`skip_specs: true`） | 是 |
| purge-legacy-iteration-identity | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-purge-legacy-iteration-identity`） | 不适用（`skip_specs: true`） | 是 |
| restore-session-delete-ownership | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-restore-session-delete-ownership`） | 不适用（`skip_specs: true`） | 是 |
| fix-legacy-lifecycle-instances | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-fix-legacy-lifecycle-instances`） | 不适用（`skip_specs: true`） | 是 |
| declare-host-capability-slots | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-declare-host-capability-slots`） | 不适用（`skip_specs: true`） | 是 |
| fix-iteration-draft-report-scope | 过(unit/systest/e2e needed) | 已归档（`2026-11-28-fix-iteration-draft-report-scope`） | 不适用（`skip_specs: true`） | 是 |

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: align-declaration-surface + session-domain-closeout 收口` | 成功（随 T1 发布） | T1 结构提交：7 个归档目录 + 2 个 lifecycle admit 更新 + 核心快照漂移修正（`norms/core` 四件 + 快照重生成）；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261128-220245` | 成功（随 T1 发布） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |
| M | `push origin master` | 成功 | HEAD 领先 `origin/master` → 发布 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261128-220245` | 成功（T2 发布） | T2 证据提交：21 件回传 + 报告填空；只追加，不改 T1 判定 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 2 个 lifecycle 实例 + 报告骨架 + 核心快照漂移修正）；无超范围改动。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 目标机 115（`10.126.126.1`），隔离树 `~/.andops/worktrees/andops/master-t2-20261128-220600`（detached @ `1c31ea87`）；`check --json` overall=pass；`build` 零清单幂等；`up --env test --branch master` 确保 ns `andops-master` |
| unit | 已执行 | andops **799 pass**；cli **120 pass + 2 skip**；同 fp `f1ca929`；carrier=shared-runner |
| integration（系统内） | 已执行 | andops **29 pass**；同 fp `f1ca929` |
| e2e | 已执行 | 整包 **1 pass**（build → up → check → smoke → recycle ×2 → 入口契约）；同 fp `f1ca929` |
| static | 已执行 | `shell-syntax` rc=0；同 fp `f1ca929` |

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

- 未落行 = 未豁免，按 delivery 全层执行。

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 8 条 close（F 册）；投影 ≡ render(events) 对拍通过 |
| `check_demand_backlog.py` | rc=0 | 本轮无 D 册关闭；库结构通过 |
| `check_norms.py` | rc=0 | errors=0 / warnings=11（既有跨层引用 advisory） |
| `check_core_snapshot.py` | rc=0（修正后） | 首跑红：四件核心契约快照与权威不一致；已回写 `norms/core` + `sync_core_snapshot.py` 重生成 |
| `check_skill_copy_sync.py` | rc=0 | 0 处不一致（1 个宿主镜像） |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表；`state` 用 §4.2 闭集。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| local-wt-align-declaration-surface | local-worktree | D:/code/andops/.agents/worktrees/align-declaration-surface | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 8af72cba84ac2736491e93a88fff6fdd8d371c30; 本地/远端分支、115 目标工作树与 ns 已回收 | null | null | null |
| fb-align-declaration-surface | feature-branch | feature/align-declaration-surface | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 8af72cba84ac2736491e93a88fff6fdd8d371c30; 本地/远端分支、115 目标工作树与 ns 已回收 | null | null | null |
| remote-ref-align-declaration-surface | remote-ref | origin/feature/align-declaration-surface | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 8af72cba84ac2736491e93a88fff6fdd8d371c30; 本地/远端分支、115 目标工作树与 ns 已回收 | null | null | null |
| target-wt-align-declaration-surface | target-worktree | 115:/root/.andops/worktrees/andops/feature/align-declaration-surface | ephemeral | machine | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 8af72cba84ac2736491e93a88fff6fdd8d371c30; 本地/远端分支、115 目标工作树与 ns 已回收 | null | null | null |
| ev-align-declaration-surface | test-evidence | dev-notes/feature/2026.11.27-align-declaration-surface/test-reports | durable | repo | admit | promoted | promote | report | 随合并入 master；T2 证据另落本轮报告 | null | null | null |
| ns-align-declaration-surface | k8s-ns | 115:andops-feature-align-declaration-surface | ephemeral | machine | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 8af72cba84ac2736491e93a88fff6fdd8d371c30; 本地/远端分支、115 目标工作树与 ns 已回收 | null | null | null |
| chg-align-docs-layout-declaration | active-change | align-docs-layout-declaration | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-align-docs-layout-declaration | null | null | null |
| chg-normalize-utf8-bom-guard | active-change | normalize-utf8-bom-guard | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-normalize-utf8-bom-guard | null | null | null |
| chg-purge-legacy-iteration-identity | active-change | purge-legacy-iteration-identity | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-purge-legacy-iteration-identity | null | null | null |
| chg-restore-delete | active-change | restore-session-delete-ownership | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-restore-session-delete-ownership | null | null | null |
| chg-legacy-instances | active-change | fix-legacy-lifecycle-instances | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-fix-legacy-lifecycle-instances | null | null | null |
| chg-host-slots | active-change | declare-host-capability-slots | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-declare-host-capability-slots | null | null | null |
| chg-iteration-draft | active-change | fix-iteration-draft-report-scope | ephemeral | repo | admit | archived | archive | report | openspec/changes/archive/2026-11-28-fix-iteration-draft-report-scope | null | null | null |
| ev-unit | report | test-reports/latest/unit（合并后重取：andops 794 / cli 120+2 skipped） | durable | repo | admit | kept | report | report | 随合并入 master；报告冻结 | null | null | null |
| ev-systest | report | test-reports/latest/systest/andops（合并后重取） | durable | repo | admit | kept | report | report | 随合并入 master；报告冻结 | null | null | null |
| ev-e2e | report | test-reports/latest/e2e（合并后重取） | durable | repo | admit | kept | report | report | 随合并入 master；报告冻结 | null | null | null |
| ev-shell-syntax | report | test-reports/latest/checks/shell-syntax.json（合并后重取） | durable | repo | admit | kept | report | report | 随合并入 master；报告冻结 | null | null | null |
| br-feature | feature-branch | feature/session-domain-closeout | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 9d759de0e49a445b29ba9a6d8d4348a95da8cb8e; 本地/远端分支、115 目标工作树与 ns 已回收 | null | null | null |
| rp-qualify | report | test-reports/qualify-report.md | durable | repo | admit | kept | report | report | 随合并入 master；报告冻结 | null | null | null |
| local-wt-session-domain-closeout | local-worktree | .agents/worktrees/session-domain-closeout | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 9d759de0e49a445b29ba9a6d8d4348a95da8cb8e; 已回收（.handle 0 字节标记经 git clean 白名单清理后 worktree remove rc=0；ns 经入口 recycle） | null | null | null |
| remote-ref-session-domain-closeout | remote-ref | origin/feature/session-domain-closeout | ephemeral | repo | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 9d759de0e49a445b29ba9a6d8d4348a95da8cb8e; 已回收（.handle 0 字节标记经 git clean 白名单清理后 worktree remove rc=0；ns 经入口 recycle） | null | null | null |
| target-wt-session-domain-closeout | target-worktree | 115:/root/.andops/worktrees/andops/feature/session-domain-closeout | ephemeral | machine | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 9d759de0e49a445b29ba9a6d8d4348a95da8cb8e; 已回收（.handle 0 字节标记经 git clean 白名单清理后 worktree remove rc=0；ns 经入口 recycle） | null | null | null |
| ns-session-domain-closeout | k8s-ns | 115:andops-feature-session-domain-closeout | ephemeral | machine | admit | reclaimed | reclaim | report | admit 20261128-220245: merge 9d759de0e49a445b29ba9a6d8d4348a95da8cb8e; 已回收（.handle 0 字节标记经 git clean 白名单清理后 worktree remove rc=0；ns 经入口 recycle） | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 本轮无未合并对象 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.27-align-declaration-surface | mixed | and-norm-audit（限定本轮改动面） | pass（`check_norms` errors=0；11 条既有 advisory） | `test-reports/norm-audit.md` |
| 2026.11.27-session-domain-closeout | mixed | and-norm-audit（限定本轮改动面） | pass（`check_norms` errors=0；11 条既有 advisory） | `test-reports/norm-audit.md` |

## 异常

| 停止点 | 原因 |
|--------|------|
| 门禁（align） | master 旧引擎对声明制迭代解析失败（0 证据根）→ 假红；按 bootstrap 用分支引擎判 `allowed=true`，合并后 master 引擎复评 session 通过，证明修复落地 |
| T2 证据门禁（core 快照） | session 分支只改了 `skills/_shared/references/` 四件快照（host-boundary / inventory-contract / lifecycle-object-contract / safety-redlines），未同步 `norms/core` 权威 → `check_core_snapshot` 红；已把快照正文回写 `norms/core` 并重跑 `sync_core_snapshot.py`（19 件重生成）+ `local_copy_sync.py`；checker 复绿 |
| 回收（101 历史残留） | 上一轮 deploy / closeout 目标机工作树仍在 101；本轮两条迭代目标机为 115，已回收 115 目标树/ns；101 仍不可达，交 `and-feature-discard` 兜底 |
| 回收（session 本地工作树） | 本地树含一处未提交测试微调（`test_worktree_merge_check.py` 的 eligibility 前置）；已 `git stash` 保留后移除工作树，stash 可恢复 |
| 会话归档 | 已归档 top-level `session-26650b34-...`（声明面对齐）与 `session-3af38fb9-...`（会话域收尾），`archivedSessionIds` 复核命中；align 子代理 `b326f11b` / `faf6dd38` 随父归档继承（不单列）；本轮入口会话不可自归档 |
| 集成验证（T2） | 已执行：check / build / up / unit / systest / e2e / static 全绿，无未就绪；证据 21 件回传 |

## 图例

- 短把手：M = `D:/code/andops`（完整路径只在图例出现一次）。
