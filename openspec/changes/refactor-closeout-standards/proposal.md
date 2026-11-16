# Proposal

## Why

qualify 与 admit 两份标准各自把同一批判定又写了一遍：三件套齐备、`iteration_binding`、G3、计划表态、部署、证据、回收、内容面路由。重复文本随版本演化产生漂移（F-30 的 T1/T2 两套豁免语义、F-42 的内容面误判都是这类漂移的产物），也让 skill 标准越过 `AGENTS-skill.md` §四「不复述规范正文」的边界。

同时有几处已确认的收口链缺口：admit 以 `--dir master` 读计划 / 证据会把任何未合并分支判成「无计划、无证据」（F-31）；T2 共享 master worktree 与并行 admit 会话互相干扰（F-43）；T2 证据提交前不复跑门禁，可能把红树证据入库（F-44）；验证报告模板缺「内容面审计」节（F-7）与若干固定字段（F-6）。W1 已落会话归档交接、W2 已落 duplicate mode，W3 负责把两份标准收敛到「编排层」，并把这些缺口收口。

## What Changes

- **两份标准收敛为编排**：`verify-standards.md` / `integration-standards.md` 只保留入口、步骤序列、停止纪律、报告角色、profile 映射；三件套 / `iteration_binding` / G3 / 计划表态 / 部署 / 证据 / 回收 / 安全红线的规则正文一律指针到 `gate-rubric.md` / `verification-pipeline.md` / `reclaim-contract.md` / `safety-redlines.md` / `AGENTS-test.md` / `AGENTS-deploy.md` / `worktree_merge_check.py` docstring。
- **豁免通道单一化（F-30）**：计划表态是**证据义务**的唯一豁免通道，T1 消费；T2 是**集成覆盖**，默认不继承计划 waiver；T2 要跳层必须有独立的人工确认记录，不把计划当欠账。
- **admit 门禁读面（F-31）**：门禁读取显式 `--dir <feature worktree>`；master 只做合并 / 归档 / 收口，不再以 `--dir master` 读未合并分支的计划与证据。
- **T2 隔离（F-43）**：每轮 admit 用独立 detached worktree（`master-t2-<时间戳>` @ `origin/master`），不复用共享 master worktree；结束后按既有回收规则移除。
- **T2 证据提交前复跑门禁（F-44）**：证据入库前至少复跑 `check_issue_ledger.py` / `check_norms.py`，红则先修正再提交；不允许「先入库后变红」。
- **模板收口（F-6 / F-7）**：本 change 补 `qualify-report.md` 的「内容面审计」节与 F-6 固定字段与结构。原计划的 W2 前序不成立（`duplicate` mode 仍在独立迭代），故该节由本 change 直接落（`consistency-report.md` 引用、`profile`、可复核 CRITICAL 数、小节编号）。
- **docs 投影**：`delivery.md` 的 S3/S6 缝补「门禁读 feature worktree / T2 隔离 / 计划 waiver 与 T2 覆盖分离」；`assessment.md` 补 content face / profile；`reclaim.md` 与 W1 的 5+1 一致；`AGENTS-skill.md` 的 `and-*` 归类清单按现值核对（[禁止] 写死计数——F-40 的计数漂移正是写死所致）。
- **BREAKING**：T2 不再继承计划 `not_needed` 作为 waiver；admit 门禁 `--dir` 必须指向 feature worktree。下游若依赖旧语义，需按新标准调整。

## Capabilities

### New Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

不适用（同上）。

## Impact

| 面 | 触点 |
|---|---|
| qualify 标准 | `skills/and-feature-qualify/SKILL.md`、`references/verify-standards.md` |
| admit 标准 | `skills/and-feature-admit/SKILL.md`、`references/integration-standards.md` |
| 判定 | `skills/_shared/references/gate-rubric.md`（content face / profile / waiver 指针） |
| 模板 | `skills/_shared/templates/qualify-report.md`（F-6 字段 + 内容面节，均由本 change 落）、`skills/_shared/templates/integration-report.md`（T2 豁免 / 证据门禁行） |
| docs | `docs/architecture/lines/delivery.md`、`docs/technical/assessment.md`、`docs/architecture/contracts/reclaim.md`、`docs/user-guide/operator.md` |
| 规范 | `norms/AGENTS-skill.md`（`and-*` 归类清单按现值核对，[禁止] 写死计数） |
| 测试 | 新增 standards 一致性断言 + 全量 checker / pytest |

**依赖**：会话交接（5 件回收 + 1 件交接）已由 master 的 `lifecycle-object-contract.md` / `reclaim-contract.md` 落盘，本 change 只引用不复述；`duplicate` 内容面口径仍在独立迭代，本 change 不消费。**风险**：去重时删掉细节导致读者断链；以「每条指针可达 + 关键义务仍在本文件」的测试兜住。T2 隔离增加一次 worktree 建删成本，换来 F-43 的隔离性。
