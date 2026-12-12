# 集成收口报告 20261212-225116

- 时间：2026-12-12 22:51:16
- 应用：andops（projectID 经 `deploy/project.yaml` namespace=aindops；宿主 dsh 侧 projectID 空）
- 执行入口：M @ `master`（checkout master；G1 `allowed=true`，本会话 `2ba0fe3c-97c7-45cf-9437-4cf2d675c290`；盘点 as_of 2026-12-12 22:46:12）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md 3.3
- 触发面加载清单（check_trigger_load.py）：expected 0 / declared 0 / missing 0（本轮触碰面 = dev-notes/governance/20261212-225116/report.md，无触发型规范命中）

## 要点（先看这里）

- 本轮合并 0 个分支；未合并 1 个（feature/iterate-audit-capability，双 change 同分支，未合并原因 = 证据过期，非代码缺陷）
- 归档 0 个 change；收口提交 = 集成收口报告骨架（已推送；master 本轮唯一增量即本报告）
- 需要你处理：按「未合并（原因）」区的 reverify 指引回 `aind-feature-qualify` 重收证据（unit aindops+cli + checks 7 件）后重跑 /aind-feature-admit

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/iterate-audit-capability | 2026.12.12-iterate-audit-capability | iterate-audit-capability | unit needed（aindops+cli）；systest/e2e not_needed（理由非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 未过（证据过期 8 项，见「未合并（原因）」） | 未合并 | 未执行（未合并；远端分支保留至合并后删除） |
| feature/iterate-audit-capability | 2026.12.12-iterate-audit-capability | harden-audit-capability | unit needed（aindops+cli）；systest/e2e not_needed（理由非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 未过（证据过期 8 项，见「未合并（原因）」） | 未合并 | 未执行（未合并；远端分支保留至合并后删除） |

- 门禁判据：迭代解析 + 计划表态（`test-plan.md` 的 ` ```test-stances ` 表态段）+ 三件套齐备与互引 + 迭代↔change 双向一致 + G3 测试完整性，由 `worktree_merge_check.py` 确定性输出（`--dir` 指向 feature worktree、`--branch feature/iterate-audit-capability`、profile delivery）+ AI 层语义判定。纯文档豁免：未声明（`pure_doc.review=not_declared`），不适用。
- 引擎判定实况：`iteration_binding=ok`（携带 {iterate, harden} = 声明集，无孤儿 / 未声明）；`lifecycle_instance=ok`；`docs_triad` 四项全 ok；`task_completeness` 未取（两 change 任务已全勾，13/13 + 22/22，归档阶段口径）；`evidence_source = {}`（本轮无采信证据面，reasons 来自指纹不符判定）；`stray_files=ok`（0 件）；`ledger_conflict=[]`（台账写产物不经 feature 分支承载）；`bootstrap.required=false`。
- 对象资格：`eligibility.state=eligible`（携带 2 个活跃 change；diff 含实质程序面，**不适用** evidence-refresh 轻路径——轻路径仅限「diff 非空但全落证据 / 文书面」，本轮 diff 含 skills/norms 实质改动，判据 `skills/_shared/worktree_merge_check.py` ELIGIBILITY_STATES 段）。
- machine_pinning 摘要（advisory）：条目 0；dated 分布无；`exempted_changes` 无。
- AI 层语义复核（叠加于机械判定，不推翻）：证据本身有效且自洽——`latest/unit/aindops/summary.json` status=pass（994/994，2026-12-12T22:21:46，carrier shared-runner）、7 件 checks rc=0，指纹均 `189a834…`；矛盾唯一在指纹面：qualify 收证（22:21 / 22:28）之后提交 `b3a83081`（runs 按龄外置）改动了指纹覆盖面内路径（`dev-notes/governance/20261211-213711/evidence/runs/…`），树指纹推进为 `bebc335…`，即「收证后提交 → 自我过期」。声称对树核对（S3）：分支已推送 ✓（`origin/feature/iterate-audit-capability` @ b3a83081 与本地一致）、unit 计数 ✓（summary.json 在场）、runs 回传件 ✓（runs/ 两批次在树）。systest/e2e 豁免语义留痕达成（`test-plan.md` 表态段理由非空，e2e 另带会话用户确认 2026-12-12），引擎 notes 项不构成未合并原因。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.12-iterate-audit-capability | 全覆盖（qualify 轮已判，转录）：R-1→§2.1/§3.1/§3.2 词族坐标；R-2→五格解阻断言；R-3→沉淀标记；R-4→tree_view 六边形态四判定；R-5→锚归属+F-210；R-6→引擎精度四件+主题解析；R-7→偏离对拍；R-8→编排四件；R-9→时间炸弹 | 对齐 | qualify 轮逐 R 项核对两 change tasks/design 与 HEAD 实现闭环（consistency-report.md + verify-apply.md）；本轮门禁拦截于机械证据面（指纹），语义对齐未被推翻 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| iterate-audit-capability | 未过（unit needed；证据过期） | 未归档（归档资格须合并后复判；未合并→不归档） | 未合并 | 否（未合并） |
| harden-audit-capability | 未过（unit needed；证据过期） | 未归档（同上） | 未合并 | 否（未合并） |

- 两 change 仍在 `openspec/changes/` 活跃面；归档资格待重验合并后的 admit 轮复判。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | （无——本轮无合并 / 归档，无收口结构提交） | - | 归档产物不存在，结构提交不适用 |
| M | `docs(admit): 集成收口报告骨架 20261212-225116` | 成功（af2ca2aa..HEAD 已推送 origin/master） | T1 报告骨架提交；范围仅本报告路径（未纳 `.dsh/.aindops-manifest.json` 滞留改动，见「实施发现与去向」#2） |
| M | `docs(admit): T2 结论追加（无合并对象，集成验证不适用） 20261212-225116` | 成功 | T2 阶段提交（追加面：集成验证四行填空 + T2 结论追加行 + 本表落行；[禁止] 改写 T1 判定，占位第三态填空除外） |

- 收口判定：提交仅限本次运行产物（报告骨架）；HEAD 领先 `origin/master`（+1）→ 发布（push）；in-progress change 不门控。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(不适用) | 本轮无合并对象（门禁未过）；master 程序面零增量 |
| unit | 未执行(不适用) | 同上 |
| integration（系统内） | 未执行(不适用) | 同上 |
| e2e | 未执行(不适用) | 同上 |

- 本仓部署域为零工作负载声明（`deploy/project.yaml`：空镜像清单，ns 内 Job 跑分层测试）；T2 覆盖强度按 profile delivery，不继承 feature 计划 `not_needed`。
- **T2 结论（追加，2026-12-12 22:53）**：T1 四行的 `未执行(待 T2)` 为模板占位第三态，本轮按「T2 验证后填空」填为 `未执行(不适用)`——T2 的验证靶是本轮合并内容，本轮门禁未过、无合并对象，master 相对上一推送的唯一增量是本治理报告（非程序面）；目标机供给与三层重测无从谈起。重验合并后的 admit 轮将按 profile delivery 全层执行 T2。

### T2 豁免（独立人工确认）

> 未落行即视为「未豁免、按 profile 全跑」。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

### T2 证据门禁

> 复跑时刻 2026-12-12 22:52（M；本轮 T2 阶段提交虽无证据文件入库，仍按 F-44 全量复跑留痕）。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | OK |
| `check_norms.py .` | rc=0 | errors=0；warnings=12（存量 advisory） |
| `check_core_snapshot.py` | rc=0 | OK（权威对拍；快照 19 件） |

## 生命周期对象清单

> C 表渲染源 = `dev-notes/feature/2026.12.12-iterate-audit-capability/lifecycle.json`（feature 分支侧，qualify 终态）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| feat-commit-engine | commit | ac648b63 | ephemeral | repo | qualify | created | commit | test | 树视图引擎二轮 + checker_map + C5 三源同值 | null | null | null |
| iteration-docs | iteration-docs | dev-notes/feature/2026.12.12-iterate-audit-capability/ | durable | repo | qualify | created | null | gate | README 身份锚 + 三件套 | null | null | null |
| audit-report-r1 | report | dev-notes/analysis/2026.12.11-project-audit/README.md | durable | repo | qualify | created | collect | report | 25 格判定 + 五态对账 + 待登记清单 | null | null | null |
| test-evidence-latest | test-evidence | dev-notes/feature/2026.12.12-iterate-audit-capability/test-reports/latest/ | durable | repo | qualify | created | collect | report | checks 十件 + unit 双单位 pass + runs 回传 blob 相等 | null | null | null |
| remote-ref | remote-ref | origin/feature/iterate-audit-capability | ephemeral | repo | qualify | active | push | merge | 已推送（push rc=0） | null | null | null |

- 节尾说明：本轮 admit 仅执行 `gate`（未过 → 未合并），`merge` / `archive` / `reclaim` / `handoff` 均未触发，C 无 admit 侧推进；`lifecycle.json` 位于 feature 分支迭代目录，admit [禁止] 写 feature 面（待合并后 admit 轮随收口提交更新）。gate 未过对 `remote-ref` / `iteration-docs` 的 next_action 影响（回到 gate 重验）将在重验后轮落库。本地工作树 / 目标机 / ns / 会话对象本轮一概不动（回收以合并为前置）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/iterate-audit-capability | 2026.12.12-iterate-audit-capability | iterate-audit-capability | unit needed（aindops+cli）；systest/e2e not_needed | 证据过期（G3）：unit 证据与 7 项 checks 指纹不符（189a834≠bebc335），明细 8 条见节尾 |
| feature/iterate-audit-capability | 2026.12.12-iterate-audit-capability | harden-audit-capability | unit needed（aindops+cli）；systest/e2e not_needed | 证据过期（G3）：同上（同分支同迭代共因） |

- 引擎 reasons 原样（8 条）：
  1. `unit/aindops 证据缺失（计划承诺未兑现）：未在迭代 test-reports 的 latest/ 内找到代码指纹前 7 位为 bebc335 的证据（已扫描 1 个证据根目录）`
  2. `checks/shell-syntax：证据代码指纹或口径与当前不一致（已扫描 1 个证据根目录），视同未执行（重跑即愈）`
  3. `checks/check-norms：…（同上）`
  4. `checks/check-norm-map：…（同上）`
  5. `checks/check-core-snapshot：…（同上）`
  6. `checks/check-skill-contracts：…（同上）`
  7. `checks/check-docs：…（同上）`
  8. `checks/check-skill-copy-sync：…（同上）`
- 引擎 reverify 重验指引块（原样透传，回 `aind-feature-qualify` 重验的交接基座；字段语义权威 = `skills/_shared/worktree_merge_check.py` docstring「输出」段）：

```json
{
  "expected_fingerprint": "bebc3356ed36764971da987635b3ae7a5394a77db15114ba70f953f29a35d212",
  "needed_layers": {
    "unit": [
      "aindops",
      "cli"
    ]
  },
  "machine_pointer": "115",
  "master_ahead_commits": 0
}
```

- 交接说明：根因是「收证（22:21 / 22:28）之后提交 b3a83081（runs 按龄外置）改动指纹面」——重验时 [推荐] 先在分支尖端重收 unit×2 + checks×7（`machine_pointer=115`，主干落后 0 无需同步），证据与尖端指纹一致后再提交推送，避免再次自我过期。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.12-iterate-audit-capability | norm + implementation（mixed 路由，页脚声明） | aind-project-audit | qualify 轮：pass（四 face 收敛形态：N 面由 check_norms+词族断言、I 面由 29 单测+实跑对照、跨源由 C5 互检）；本轮准入时刻未重跑——机械门禁已拦截、对象回 qualify 重验，重验轮将随证据刷新重产结论，由下轮 admit 在其准入时刻消费 | dev-notes/feature/2026.12.12-iterate-audit-capability/test-reports/qualify-report.md §内容面审计（feature 分支侧） |

- 节尾说明：本轮未合并，内容面审计结论不改变本轮结局；对即将变化的树（重验将再提交证据）预跑审计只会产出到期即废的结论，故本轮记「路由 + 上游结论 + 重验后重产」，不构成「调而不记」。

## 异常

| 停止点 | 原因 |
|--------|------|
| 无 | 本轮无目标塌停止点；门禁未过属「记账 + 继续」，未合并对象已按交接基座透传 |

## 实施发现与去向

| # | 发现 | 去向 |
|---|------|------|
| 1 | G3 指纹面卷入证据 / 文档路径 → 「收证后提交」必自我过期（本轮实锤：b3a83081 runs 外置提交触发 8 项 stale，重跑即愈但每轮重验成本高） | `aind-workitem-register` 候选（指纹面口径收窄，或 qualify 固化「先提交非证据改动、后收证」序列） |
| 2 | master 滞留 `.dsh/.aindops-manifest.json` 未提交改动（工具生成物，跨会话滞留；非本轮产物，未纳入收口提交） | `aind-workitem-register` 候选 / `aind-env-fix` 复核 |
| 3 | G1 引擎会话 id 形态差异：盘点引擎出裸 UUID，宿主为 `session-` 前缀形态，首跑以带前缀 id 查询误拒「无法定位当前会话 worktree 目录」（换裸 UUID 后 allowed） | `aind-workitem-register` 候选（引擎 id 归一化或 SKILL 文档明示传参形态） |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
