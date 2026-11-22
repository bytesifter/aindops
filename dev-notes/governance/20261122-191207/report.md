# 集成收口报告 20261122-191207

- 时间：2026-11-22 19:12:07
- 应用：andops
- 执行入口：M（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1
- entry_fingerprint：master worktree `D:\code\andops`，`git branch --show-current` = master，HEAD = ecf0a8fb60f61f2a20cb2cd3d654d25cd065d155

## 要点（先看这里）

- 本轮合并 1 个分支（3 个 change：adopt-ring-three-parts / converge-docs-taxonomy / add-product-philosophy）；未合并 0 个。
- 归档 3 个 change；收口结构提交与骨架提交已提交并推送（另加分支远端回收、会话归档、工作树与本地分支回收）。
- 需要你处理：目标机 101 的迭代工作树未收敛（git 拒绝删除，见「异常」），交 `and-feature-discard` 乙档；两面内容审计为黄，findings 已带去向；T2 e2e 演练步失败（`entry-contract` 17 组，合并前基线同样 230/7 → 既有缺陷，需独立迭代修复）。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/docs-restructure | 2026.11.22-docs-restructure | adopt-ring-three-parts / converge-docs-taxonomy / add-product-philosophy | unit=needed；systest=not_needed（无服务行为与系统内交互变化）；e2e=not_needed（deploy/ 零改动） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, ecf0a8fb，形态 ok) | 成功（准出时已推送；合并后远端分支已删，尖端 2aa18de7） |

- 门禁判据：迭代解析（分支 → `2026.11.22-docs-restructure`，页脚身份锚）+ 计划表态（`test-plan.md` 的 ` ```test-stances `）+ 三件套齐备与互引（`docs_triad` 确定性输出）+ 迭代 ↔ change 双向一致（`iteration_binding`：carried = declared = 3，orphans / undeclared 空）+ G3 测试完整性（unit 证据兑现，systest / e2e 按计划表态豁免证据义务）。机械结论 `allowed=true`、`reasons=[]`，语义面由 `and-feature-assess` 复判 `recommended_disposition=allow`。
- 任务完整性（仅报数）：12/12、11/11、25/25 全部完成，incomplete=0，无人工判放行事项。
- 证据寻址：`dev-notes/feature/2026.11.22-docs-restructure/test-reports/latest/**`，`code_fingerprint` = f28af3c8（scheme b04fd26ff859），与待判树一致；`evidence_source` = unit/andops、unit/cli 均落该迭代。
- `machine_pinning`：条目数 0，`exempted_changes` 空（advisory，不进未合并原因）。
- `pure_doc`：未声明（diff 触及 `norms/`、`cli/`、`openspec/`，不满足纯文档白名单）→ 从严按三件套与计划表态判。
- 合并形态：`worktree_merge_form.py` 预检 `pending`，合并后 `--before` 复核 `ok`（first_parent=88a81929，second_parent=2aa18de7，merge_sha=ecf0a8fb）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.22-docs-restructure | 全覆盖 | 对齐 | R-1..R-6 经 D1-D6 与关键取舍覆盖并落到 needed 层通过标准（`requirements.md:7-12`、`design.md:14-27`、`test-plan.md:9,26-31`）；`and-feature-assess` findings 全 pass（判据 `gate-rubric.md` §三） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| converge-docs-taxonomy | 过(unit=needed；systest/e2e=not_needed) | 已归档 | 本仓无主 spec（specsUpdated=false） | 是 |
| adopt-ring-three-parts | 过(unit=needed；systest/e2e=not_needed) | 已归档 | 本仓无主 spec（specsUpdated=false） | 是 |
| add-product-philosophy | 过(unit=needed；systest/e2e=not_needed) | 已归档 | 本仓无主 spec（specsUpdated=false） | 是 |

- 归档资格在合并**之后**复判：关联分支已合并 master、change tasks 全部完成 → 三者在 `openspec/changes/archive/2026-11-22-<change>/` 落位；`openspec archive -y --json` 三次 rc=0。
- 归档组任务 = `openspec archive` 通过即达成。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: docs-restructure master 收口` | 成功 | T1 结构提交：归档产物 + C 实例表（lifecycle.json admit 更新）随此提交入库；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261122-191207` | 成功 | T1 报告骨架提交：本报告 + 两面内容审计报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限本次运行产物（归档产物 + lifecycle.json + 报告与审计报告）；HEAD 领先 `origin/master` → 发布；两者解耦，in-progress change 不门控。
- 台账关闭归口：按承接反查本迭代（`承接:` 迭代段 = `2026.11.22-docs-restructure`）在 `dev-notes/issues.md` / `backlog.md` 与事件流中均无匹配行 → 本步跳过、不阻断收口。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check --json` overall=pass；`build` 零镜像幂等成功、`up` 幂等建 ns andops-master |
| unit | 已执行 | andops 669/669 pass（0 skip）；cli 117 用例 115 pass / 2 skip（平台原因）/ 0 fail；carrier=shared-runner |
| integration（系统内） | 已执行 | systest/andops 29/29 pass |
| e2e | 已执行 | **fail**：1 例演练整包失败，失败步 `entry-contract`（跑 230 通过 / 7 失败，全在 17 组同名句柄探测）；**合并前基线 88a81929 同样 230/7 → 既有缺陷，非本轮引入**，记账并交台账 |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，按 profile `delivery` 全层；T2 不继承 feature 计划的 `not_needed`。
- 隔离与序列：本轮独立 detached 工作树 `~/.andops/worktrees/andops/master-t2-20261122-191207` @ `origin/master`（74d83264）；入口未暴露 `down` → 环境隔离步记「竞争环境」（该轮耗时不可作基线）；ensure-ready（`check --json` overall=pass）→ unit（先于构建）→ build → up → systest → e2e。
- 证据根：全部层经同一显式 `EV_ROOT=dev-notes/governance/20261122-191207/evidence`、`EV_LATEST=.` 驱动（一轮一目录）；长动作走「`--async` 取句柄 → `wait --job` → `test --collect --job`」三件顺序，判定只读 `summary.json`，不以 wait 退出码作结论。
- 收证回传：21 件原始件已回传入本轮档案袋 `evidence/`，逐件 sha256 相等（21/21）；隔离树 `git status --porcelain -uall` 清理后为空；`cli/dist/{commands,opencode}.js` 两个修改件系 `npm run build`（tsc）生成的编译产物（`cli/package.json` 的 test 前置 build），不承载人工改动，按 `safety-redlines.md` §三 判据②例外恢复至 HEAD。
- 失败处置：e2e 失败不阻断收口（`integration-standards.md` §8.3），失败现场证据 `summary.json` / `report.md` 如实入库，驱动新迭代。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| - | 未豁免，按 profile 全跑 | - | - |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-11-22 22:14 复跑（master worktree） |
| `check_norms.py` | rc=0（仓库根口径 `check_norms.py .`） | 同刻复跑，errors=0 / warnings=0；按标准文档形态 `check_norms.py norms` 返回 rc=1，经核实为**取根错位假红**（argparse `norm_root` = 含根 AGENTS.md 的仓库根），非真红 |

## 生命周期对象清单

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| src-1 | source | docs/ + norms/AGENTS-docs.md + cli 文案 | durable | repo | admit | promoted | promote | - | 并入 master @ ecf0a8fb | null | null | null |
| commit-1 | commit | 2aa18de7 | durable | repo | admit | promoted | merge | - | 尖端合入 master（merge_sha ecf0a8fb） | null | null | null |
| branch-1 | feature-branch | feature/docs-restructure | ephemeral | repo | admit | reclaimed | reclaim | - | 本地分支已删（`branch -d`，删前摘 upstream） | null | null | null |
| remote-ref-1 | remote-ref | origin/feature/docs-restructure | ephemeral | repo | admit | reclaimed | reclaim | - | 远端已删，尖端 2aa18de75b8f21e925dc3ba853a00c7775960512 | null | null | null |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/docs-restructure | ephemeral | repo | admit | reclaimed | reclaim | - | 会话归档后 `worktree remove`；path=whitelist（忽略目录 4/5/5/3 件） | null | null | null |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/docs-restructure | ephemeral | machine | admit | blocked | reclaim | delete | git 拒绝删除（修改件 2 + 未跟踪证据件 + 忽略目录） | blocked-human | null | null |
| k8s-ns-1 | k8s-ns | andops-feature-docs-restructure | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 recycle：已回收并复核消失 | null | null | null |
| image-tag-1 | image-tag | 无（零工作负载） | ephemeral | machine | admit | not_applicable | - | - | 空镜像清单 | null | null | null |
| test-evidence-1 | test-evidence | dev-notes/feature/2026.11.22-docs-restructure/test-reports/ | durable | repo | admit | kept | promote | - | 随合并入 master | null | null | null |
| report-1 | report | .../test-reports/qualify-report.md | durable | repo | admit | kept | promote | - | 随合并入 master | null | null | null |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.22-docs-restructure/ | durable | repo | admit | kept | promote | - | 三件套 + lifecycle.json | null | null | null |
| session-1 | session | session-2a57a00e-6632-47a8-874b-1e8943757b7e | ephemeral | host | admit | archived | archive-session | delete-session | `archive_session` 直驱（wait 30000）返回已归档；检出清理 retained | null | null | null |
| change-1 | active-change | adopt-ring-three-parts | ephemeral | repo | admit | archived | archive | - | archive/2026-11-22-adopt-ring-three-parts | null | null | null |
| change-2 | active-change | converge-docs-taxonomy | ephemeral | repo | admit | archived | archive | - | archive/2026-11-22-converge-docs-taxonomy | null | null | null |
| change-3 | active-change | add-product-philosophy | ephemeral | repo | admit | archived | archive | - | archive/2026-11-22-add-product-philosophy | null | null | null |
| report-2 | report | dev-notes/analysis/20261122-admit-norm-audit-docs-restructure.md | durable | repo | admit | kept | report | - | 内容面 norm 审计（黄） | null | null | null |
| report-3 | report | dev-notes/analysis/20261122-admit-design-audit-docs-restructure.md | durable | repo | admit | kept | report | - | 内容面 design 审计（黄） | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| - | - | - | - | 无 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.22-docs-restructure | mixed（design + norm） | and-design-audit | 黄：迁移三落点位置关全绿；不合规 4 条（技术方案 5 篇缺「决策摘要」与章节锚引用、`dev-notes/host/windows-frontdoor/` 目录名非 hostname、架构必备业务/数据篇缺失〔存量 F-41③〕）；声明面滞后 2 条（config.yaml context、agents-defaults layout.docs） | dev-notes/analysis/20261122-admit-design-audit-docs-restructure.md |
| 2026.11.22-docs-restructure | mixed（design + norm） | and-norm-audit | 黄：检查器（仓库根口径）rc=0 / 0 error；八维 4 过 / 2 待确认 / 2 不通过；确证 3 条（仅 1 条本轮引入：`agents-defaults.yaml` layout.docs 未含 `reference/`） | dev-notes/analysis/20261122-admit-norm-audit-docs-restructure.md |

- 内容面路由：迭代页脚 `**内容面**` = `mixed`，按命中面逐个调用 design / norm 两面；结论已写入本小节，findings 去向见「异常」与下方说明段。
- 运行注记：`check_norms.py norms` 取根错位会全假红，正确口径为仓库根（`check_norms.py .`，rc=0）。

## 异常

| 停止点 | 原因 |
|--------|------|
| 回收（目标机工作树） | 目标机 101 `/root/.andops/worktrees/andops/feature/docs-restructure` 存在修改件与未跟踪证据件，`git worktree remove` 拒绝；按标准不 `--force` → 记未收敛，交 `and-feature-discard` **乙档**（批量授权 + 尖端 SHA 2aa18de7 已在报告） |
| 内容面审计（norm，本轮引入） | `norms/agents-defaults.yaml` 的 `layout.docs` 未同步 `AGENTS-docs.md` 新增的 `reference/` 落点 → 交 `and-workitem-register` 登记、`and-workitem-grade` 定级（本轮不夹带修复） |
| 内容面审计（存量） | design 4 条不合规 + 声明面滞后 2 条、norm 存量 2 条（defaults 页脚注释旧恒等式、`AGENTS-docs.md` L129 ↔ L143 矛盾）→ 同上交台账登记 |
| 集成验证（e2e） | `entry-contract` 演练步 17 组同名句柄探测 7 项失败；**合并前基线 88a81929 复跑同样 230/7**，判定为既有缺陷、非本轮引入 → 不阻断收口，交 `and-workitem-register` 登记并驱动新迭代 |

## 更正（T2 追加面）

| 时刻 | 更正内容 | 原因 |
|------|---------|------|
| 2026-11-22 22:16 | T2 隔离树 `master-t2-20261122-191207` 与对照基线树 `t2-baseline-88a81929` 均已按 `safety-redlines.md` §三 终态四项核查删除（注册与目录均消失） | T1 骨架未含 T2 隔离树对象，按 §4.2 C 表补记 `target-worktree-2` 行 |
| 2026-11-22 22:35 | 「要点」第 3 条追加 T2 e2e 失败摘要（既有缺陷 F-131，基线复跑同值）；「异常」表追加 e2e 与台账登记两行 | T2 验证结论晚于 T1 骨架产生，按追加面补记，不改写 T1 已记录的合并 / 归档 / 收口判定 |

## 台账登记（T2 追加）

> 准入时刻两面对计 findings 与 T2 失败项按「实施发现必带去向」逐条落台账（`dev-notes/issues.md`，经 `ledger.py append` 唯一写入口）；已登记条目在此汇总，供下一轮取数。

| 编号 | 领域 | 来源 finding | 评分 / 优先级 | 状态 | 去向（拟立） |
|---|---|---|---|---|---|
| F-152 | 规范 | docs 布局声明面未随本轮迁移更新（`agents-defaults.yaml` `layout.docs` 缺 `reference/`；`openspec/config.yaml` context 参照系滞后） | 40 / P2 | 待修 | `align-docs-layout-declaration` |
| F-153 | 规范 | 迭代身份旧恒等式三处残留（defaults 注释 / `AGENTS-docs.md` L129 ↔ L143 / `AGENTS-test.md` L102） | 45 / P2 | 待修 | `purge-legacy-iteration-identity` |
| F-154 | 规范 | 技术方案五篇缺「决策摘要」+ 未以章节锚引用上游架构文档 | 38 / P2 | 待修 | `conform-technical-doc-obligations` |
| F-155 | 规范 | host 落点 `windows-frontdoor` 目录名非 `<hostname>` | 38 / P2 | 待修 | `align-host-doc-落点` |
| F-131 | 入口 | T2 e2e 组 17 同名句柄契约 7 红（既有缺陷，本轮合并前基线 88a81929 同样 230/7） | 62 / P1 | 待修 | `pin-contract-test17-evidence-sandbox`（既有登记，本轮仅复核引用） |
| F-40 / F-41 | 规范 | business 层未入层归属表；technical 平铺 / 环境敏感文档 / 架构数据类 | 存量 | 待修 | 既有登记，本轮不重复建号 |

- 关闭归口：本迭代无承接行（`承接:` 迭代段 = `2026.11.22-docs-restructure` 反查 0 命中）→ 关闭步骤跳过。
- 复核：`check_issue_ledger.py` rc=0、`check_demand_backlog.py` rc=0（2026-11-22 22:35 于 master worktree）。

## 图例

- 短把手：M = `D:\code\andops`（master worktree）

## 说明段（人读面）

- 本轮是纯文档 / 模型 / 规范落点改造，无代码行为变更；门禁机械面全绿，unit 证据（669 + 117 用例）由 `shared-runner` carrer 在目标机 ns 内取证，指纹 f28af3c8 与待判树一致。
- 两面审计均为「黄」而非「红」：norm 面检查器 14 项无发现、引用 / 元数据 / 语言 / 时效维度过关；design 面迁移落点（契约 → `docs/reference/contracts/`、技术方案 → `docs/technical/<topic>/README.md`、新增概念文档）全部命中规范定义。黄的主要来源是本轮引入的 `agents-defaults.yaml` 同步缺口与存量文档义务缺口，均按「记账 + 给去向」处置，不阻断收口。
- 目标机工作树的脏现场来自 qualify 阶段在目标机取证（证据件已在分支提交、随合并入 master），按安全地板不强制删除；其回收由 `and-feature-discard` 经授权执行，删除后 C 表 `blocked` 行按 `lifecycle-object-contract.md` §4.3 推进为 `deleted`。
