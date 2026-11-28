# 验证报告 feature/closeout-gate-shortcut

- 时间：2026-11-27 20:10:00
- 分支：feature/closeout-gate-shortcut
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：verify-standards v(main)
- 代码指纹：ac83e5a5f4d4e602882dec80946980806036957e504b3a0bcae188da6e8a10fe（口径 aeba16f6acd1）

## 要点（先看这里）

- 本轮验证：11 步全执行、无阻塞；门禁 `allowed=true`，三层全 `pass` + 静态检查 `pass`，`and-feature-assess` 建议 `allow`（1 条 advisory）。
- 证据：3 层产出（unit 2 单位 `andops` 789 / `cli` 119、systest `andops` 29、e2e 1）+ `checks/shell-syntax` rc=0，均绑新指纹 `ac83e5a5`。
- 需要你处理 / 异常：`cli` 单元首轮（旧指纹 `bcd9eef1`）2 例失败、重跑通过，与 F-170 flaky 特征一致（已记偏差与实施发现）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判：本批三条 change 的收口期任务留待 admit) | `completeness` 报数 13/17、12/16、12/17；剩余项全为 bootstrap 留痕、master 侧复核、归档关闭等收口期义务，apply 阶段不可勾 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值 4/4 ok；R-1..R-7 与 test-plan 互引已建立 |
| 形态声明 / 复核结果 | 未声明（非纯文档迭代） | `pure_doc.declared=null`、`review=not_declared`；本轮 diff 含 `skills/` 与 `norms/`，不适用纯文档豁免 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored 8 件；`check_skill_copy_sync.py` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`，解析时间 2026-11-27 18:12） | §九 机器声明面入参口径 |
| 机器名硬编码自查 | 命中 1 条（0 条 dated） | `machine_pinning`：`openspec/changes/skip-tests-for-non-program/proposal.md:7` advisory；条目≠违规，判据 §九 三态口径 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `a77b9d7b` 三 change 落地；`0fc59d5b` 三件套 + C 表 |
| 2. 同步主干 | 执行 | `git merge origin/master` → `e773b5e6`（主干 6 提交，仅 `dev-notes/` 面，无冲突） |
| 3. 冲突解决 | 不适用 | 合并零冲突 |
| 4. 一致性核对 | 执行（0 条可复核 CRITICAL） | `openspec validate --all` 3/3 passed；无 `<file>:<lines>` 证据的 CRITICAL |
| 5. 推送 | 执行 | `origin/feature/closeout-gate-shortcut = 0fc59d5b`（证据提交后再次推送） |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/closeout-gate-shortcut` 重置到 `0fc59d5b` |
| 7. 单元测试 | 执行 | `andops` 789 pass / `cli` 119 pass（首轮 2 fail，重跑 pass）；`invalid_skips=0` |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功；`up` ns `andops-feature-closeout-gate-shortcut`（零工作负载） |
| 9. 系统内 / 端到端 | 执行 | systest `andops` 29 pass；e2e 全动词演练 pass（build→up→check→smoke→recycle×2→entry-contract） |
| 10. 证据 | 执行 | 三层 + `checks/shell-syntax` 落 `test-reports/latest/`，`runs/` 原始件回传（25 件 / 332K→本轮 25 件） |
| 11. 提交并推送 | 执行 | 证据与报告随分支提交推送 |

## 偏差记账

1. **取证时点前移又重做**：首轮三层测试在合并主干**之前**执行（指纹 `bcd9eef1`）；合并 `origin/master` 后因 `dev-notes/analysis/` 与 `ledger/events/` 不在指纹排除面，指纹变为 `ac83e5a5`，旧证据作废，全层重跑。记录为事实，不掩盖首轮结论。
2. **`cli` 单元首轮失败**：旧指纹 `bcd9eef1` 下 119 例中 2 失败；同指纹重跑 `runner_rc=0`（117 passed / 0 failed / 2 skipped）。两次执行指纹相同、结果不同 → 与 F-170（shared-runner 并发下 Node spawn 间歇失败）特征一致；未定位根因，按已知问题记账。
3. **偏序偏差**：首轮 `build` / `up` 先于 unit 提交（`verification-pipeline` 的「unit 先于构建」偏序）；零工作负载项目 `build` 为幂等空操作，实际无覆盖影响。重跑轮仍按入口惯用序列（build → up → 测试）。
4. **e2e 同步执行**：入口明确 `[禁止] e2e --async`，故未走异步三件顺序，按同步形态收证。
5. **三件套来源**：`/and-iteration-draft` 派生草案；分层表态为主观确认点，经人裁「三层全 needed」后写入。

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.27-closeout-gate-shortcut | R-1~R-7 → D1~D9 → unit/systest/e2e 三层通过标准全覆盖 | 对齐 | 每条 R 均可指认到至少一条 D 决策与其验证层；R-3 的 A/B 取舍由 D4 裁决并留否决理由；R-4 的指纹原语由 D5 承载 |

## 内容面审计

- 迭代页脚 `**内容面**` = `code`：按 `closeout-orchestration.md` §三，`code` 面无独立审计面，本轮机器判定按「不适用（无 audit 面）」记，[禁止] 调而不记；结论：**不适用（无 audit 面）**。
- 附带跑：`check_norms` / `check_skill_contracts` / `check_skill_copy_sync` / `check_core_snapshot` / `check_report_schema --type qualify` 均 rc=0。

## 实施发现 + 去向 / 待登记清单

1. **F-170 复发（cli 单元 flaky）**：去向 = 既有台账行 F-170（`diagnose-cli-runner-spawn-flaky`）；本轮新增一组同指纹两态证据（fail 2 → pass 0），可直接作为复算锚。
2. **F-108 前置未闭**：`gate.paths` 的面清单以当前声明为准，F-108（norms 迁移逻辑清点）未落地；去向 = F-108 关闭时复核一次面清单（`add-closeout-entry-eligibility` 的 tasks 7.1）。
3. **`check_stray_files.py` 未纳入门禁规则文件集**：它已是门禁行为组成部分但不在 `BOOTSTRAP_RULE_FILES`，改它不触发 bootstrap。去向 = 待登记决策项（拟立 change 名待定）。
4. **散落件阻断为一阶 advisory**：`stray_files` 违规只进 `notes`，阻断形态未启用（需「准出前提交面闭合」前提）。去向 = `wire-temp-hygiene-into-closeout-gate` 的后续轮次或新 change。
5. **lifecycle 实例表存量红**：`check_lifecycle_object_list.py` 对本仓其他迭代（`2026.11.25-evidence-reclaim-chain`）报存量不合规，本迭代文件通过；去向 = 既有 F-159 同类处置。

## 三件套内容指纹（optional）

| 文件 | sha256 |
|------|--------|
| requirements.md | 68d292723a209bd4188e329d7e56f28d38008f68806c896a4589671ba1973fe7 |
| design.md | e3ee3e1dbc274a6a1a5792a12f8752e64307ffdbb57f98be8258e831ffc1edc5 |
| test-plan.md | 4ee167ad71773ff557ed9c350cdb143ce4d0924a1d27ebbe6741875053e11583 |
