# 验证报告 feature/governance-trust

- 时间：2026-11-16 23:22:00
- 分支：feature/governance-trust
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.9
- 代码指纹：037d5b02ddd0007b0e6db777d4c32e51995a3feb9a90072b100685835afed9ca

## 要点（先看这里）

- 本轮验证：**全链绿**——前置门禁过，11 步中 8 步执行、3 步按计划表态不适用；unit 两单位与 static 检查全 pass，无阻塞。
- 证据：**unit 2 单位**（andops 513/513、cli 117 cases 115 passed / 2 skipped / 0 failed）+ **static 1 项**（shell-syntax rc=0），均落迭代 `test-reports/latest/`，`runs/` 原始件已回传（指纹一致）。
- 需要你处理：无阻塞。两处既有缺口记入「实施发现」（入口页脚解析 F-02 复现、分支命名幽灵条目），均带去向。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（3/3） | `--completeness-only`：fix-governance-dataplane-failopen 12/12、close-target-worktree-reclaim 11/11、add-governance-trust-triad 6/6。另：携带集口径出现 `governance-trust` 幽灵条目（undecidable 0/0，来源 = 分支命名启发式）；人判结论 = **分支名产物，非真实 change**，不阻断（详见偏差记账） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok；R=ok / D=ok / T=ok / 互引=ok | 入口按 README 页脚 `**分支**` 命中本次迭代；`docs_triad` 四值全 `ok`（语义对齐见下节） |
| 形态声明 / 复核结果 | 未声明（not_declared） | 页脚无 `**形态**`，三件套义务照旧从严 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`：mirrored 0 / removed 0（0 处不一致）；`check_skill_copy_sync rc=0` |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 机器声明面指针，解析时间 2026-11-16 23:05 |
| 机器名硬编码自查 | 无命中（items=[]，0 条 dated） | 修前 3 条 advisory（`248`/`72`/`101` + 「目标机」误命中）；已改为 `machines/active` 机制表述，复跑为空；advisory 非阻断 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 工作树已提交（HEAD 前含 `237c9366` 页脚兼容提交；工作区干净） |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → merge commit `b491d7f6`（带入 master 的 backlog/issues 提交） |
| 3. 冲突解决 | 不适用 | 无冲突（合并自动完成） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；明细 `test-reports/consistency-report.md`（3 changes 逐条 design↔实现核对） |
| 5. 推送 | 执行 | `origin/feature/governance-trust` → `f8ec3268`（先推后拉，供目标机 fetch） |
| 6. 检出 | 执行 | 目标机 base clone fetch + `git worktree add ~/.andops/worktrees/andops/feature/governance-trust feature/governance-trust`；HEAD `f8ec3268` |
| 7. 单元测试 | 执行 | andops：513 cases / 513 passed / 0 failed；cli：117 cases / 115 passed / 2 skipped / 0 failed；句柄 `andops-unit-{andops,cli}-037d5b02` |
| 8. 构建/部署 | 不适用 | 零工作负载项目、计划仅激活 unit；无镜像与运行时产物需 build/up（`env: auto` 但无产物） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest not_needed` / `e2e not_needed`（各带理由）→ 不计证据义务、不记 not_executed |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}/{summary.json,report.md}` + `latest/checks/shell-syntax.json`；`runs/` 3 批次闭集回传（232739 / 232812 / 233013，指纹 037d5b02 一致）；旧指纹批次（8c05c320 / 9b79500d）保留为历史留档，不参与本轮门禁；目标机工作树 `git status --porcelain -uall` 为空 |
| 11. 提交并推送 | 执行 | 证据提交 `f8ec3268` 并推送；本轮报告与一致性报告随本提交入库 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | —（`timing.terminal_elapsed` 为 null：submit_at 缺失，入口本轮未记起点） | 240（parallelism.target_seconds） | — | 无（字段缺失不阻断，见 templates 填写规则） |
| systest | — | — | — | 不适用（声明 not_needed） |
| static | — | — | — | 无（一次性检查） |
| e2e | — | — | — | 不适用（声明 not_needed） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 指纹漂移（取证期间） | 取证链经历两次指纹漂移：首轮 8c05c320 → `lifecycle.json` 入库后 9b79500d → C 表对齐提交后 037d5b02；每次漂移后重取 unit×2 + static，最终以 037d5b02 冻结 | `norms/AGENTS-test.md` §3.2（改任一字即失效须重跑）；`FINGERPRINT_EXCLUDES` 不含迭代 `lifecycle.json`（只剔 `test-reports` / `governance` / `archive` / `docs` / `articles`）——自指陷阱的结构成因，记入实施发现 |
| 步骤 6 检出（首次） | 入口拒跑：迭代 README 缺 `**分支**` 页脚 → `iter_dir` 判「页脚缺失」fail-closed | F-02 既有缺口（入口仍以页脚分支为匹配键，声明制未落到执行面）；处置 = README 补兼容页脚一行并复跑（steps 6 第二次成功） |
| 门禁判定 · change 完整性 | 携带集出现 `governance-trust`（unknown 0/0 → undecidable） | 分支命名启发式 `named_change()` 把 `feature/<迭代名>` 当 change；实际 3 条 change 全 complete。人判：非真实 change，不阻断；去向见「实施发现」 |
| 步骤 8 / 9 | 未执行 build/up 与环境层 | 计划表态豁免（`not_needed` 带理由）+ 零工作负载；**不属**「激活而未跑」，故不记 `not_executed` |
| 阶段耗时 | unit 耗时字段为 null | 入口 evidence 的 `timing.submit_at` 未产出；字段可选、不阻断 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.16-governance-trust | 全覆盖：R-1…R-10 → design D1…D10 → unit 层通过标准（含 R↔判据映射表覆盖 10 条） | 对齐 | test-plan「R ↔ 判据映射」逐行覆盖 R-1…R-10；design 决策摘要与两条 change 的 design 决策一一对应；unit 通过标准给出可判定命令与守卫清单（systest / e2e 豁免带理由） |

## 内容面审计

> 迭代页脚 `**内容面**：mixed`；按 `closeout-orchestration.md` §三 逐个调用命中面。

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| code | 不适用（无 audit 面） | 不适用 | 本轮代码改动按 `norms/AGENTS-code.md` 既有纪律；机器面由一致性核对（CRITICAL 0）与 unit 513 用例覆盖 |
| norm | 不适用（本轮未改 `norms/`） | 不适用 | 改的是 `skills/**/references/**`（skill 私有标准）与 `docs/technical/`，不属于 `norms/AGENTS-*.md` 审计面；守卫 `check_norms rc=0` |
| design | 不适用（本轮未改设计文档体系） | 不适用 | 未新增/改 `docs/architecture/**` 或愿景/技术方案类文档；`check_docs rc=0` |
| article | 不适用（无文章产物） | 不适用 | `articles/` 未改 |

## 实施发现 + 去向 / 待登记清单

| # | 发现 | 证据 | 去向 |
|---|------|------|------|
| 1 | 入口迭代解析仍以 README 页脚 `**分支**` 为匹配键（声明制未落到执行面） | 本轮首次 `test --layer static` 被拒：`iter_dir` 判「页脚：缺失」；`deploy/deploy.sh:271-300` | **F-02 复现**（已存在，P1 55）→ 归 `align-entry-iteration-parse`（拟立）；本轮以 README 兼容页脚绕行，未改入口 |
| 2 | 完成度核对把「迭代命名分支」当 change（幽灵条目 `governance-trust`，unknown 0/0） | `worktree_branch_changes.py:71-74`（`named_change` 只看 `feature/` 前缀）；`worktree_branch_changes.collect` 输出 verdict=undecidable | 拟立 `fix-completeness-named-phantom`（F 候选，待 master 登记；本轮以「非真实 change」人判放行并留痕） |
| 3 | 三件套无生产者（本迭代由脚手架 change 补） | `institute-iteration-doc-triad` 原判 + 本轮实况（propose/apply 后仍缺件） | 已作为「三件套自动起草」延伸想法记入 `add-governance-trust-triad` proposal / design；交 master 侧登记 D 候选（与 D-01/D-02 同源） |
| 4 | 迭代 `lifecycle.json` 不在指纹排除面：C 表每次对齐都会使既有证据失效（本轮实测两次漂移、两轮重取证） | `skills/_shared/worktree_merge_check.py:297`（`FINGERPRINT_EXCLUDES` 仅 `test-reports` / `governance` / `archive` / `docs` / `articles`）；本迭代 `test-reports/latest/*` 指纹 037d5b02 与旧 8c05c320 / 9b79500d 批次并存 | 拟立 `exclude-iteration-lifecycle-from-fingerprint`（F 候选；判据：证据绑定「被测代码」而非「台账对齐」，与 `AGENTS-test.md` §3.2 自指防堵一致） |


## 评估器结论（and-feature-assess）

| gate | status | 来源 | 理由 |
|------|--------|------|------|
| triad_chain | pass | 本报告「三件套语义对齐结论」 | R-1…R-10 → D1…D10 → unit 通过标准全覆盖 |
| evidence_shape | pass | `latest/unit/{andops,cli}/summary.json` + `latest/checks/shell-syntax.json` | summary + report 齐备、零失败、指纹 9b79500d 一致 |
| task_judgment | pass | `worktree_merge_check --completeness-only` | 3 条 change complete；幽灵条目人判非真实 change |
| content_face | pass | 本报告「内容面审计」 | code 面无 audit 面；norm / design / article 未命中，守卫 rc=0 |
| waiver | pass | `test-plan.md` test-stances | systest / e2e not_needed 带非空理由；未与 not_executed 混用 |

**recommended_disposition：allow**（评估器不出 gate；放行结论由本 skill 计算并留痕于本报告「要点」）
## 图例

- 短把手：`2026.11.16-governance-trust` = 当前分支对应的迭代目录；`fix-governance-dataplane-failopen` / `close-target-worktree-reclaim` / `add-governance-trust-triad` = 本分支携带的三条 change。
- 指纹：`037d5b02…` = 被测代码树指纹（`skills/_shared/worktree_merge_check.py:code_fingerprint`），证据寻址以它为准。
