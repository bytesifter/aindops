# 验证报告 workitem-object-model

- 时间：2026-11-24 15:55:00
- 分支：feature/workitem-object-model
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10
- 代码指纹：cdcf1789fee15d795fac6a27955c284b50210c04d6340433cf805772637184a2

## 要点（先看这里）

- 本轮验证：unit / systest 全绿（unit 708 + 115、systest 29），e2e 整包 fail 且原因归既有 F-162（`entry-contract` 演练步），非本轮改动引入。
- 证据：3 层产出（unit×2 单位、systest、e2e）；`latest/` 8 件 + `runs/` 13 件已回传并通过名称集合与逐件 SHA256 对拍。
- 需要你处理 / 异常：`and-feature-assess` = **block**（e2e 已知红 F-162）→ 验证产物已提交未推送，待裁决；另：下游项目缺册即红（建议承接 `seed-ledger-pages-on-update`）、台账重定交接待办未执行（master 侧）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 四条 `--completeness-only` 全 complete（16/16、11/11、13/13、5/5），无 incomplete / undecidable |
| 迭代解析 / 三件套齐备 | R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值 `{requirements: ok, design: ok, test-plan: ok, cross_refs: ok}`；语义结论见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 | `pure_doc.review=not_declared`（迭代页脚无 `**形态**` 行，按 code 面从严） |
| 本地镜像同步 | 已同步 | `python skills/_shared/local_copy_sync.py` 执行，`.dsh/skills` 与 `skills/` 一致（`mirrored` 计数见本节尾注） |
| 环境快照 | 101（解析自 `.dsh/machines/active`，解析时间 2026-11-24 15:26） | 机器声明面 `101.env`（HOST=192.168.56.101）；环境取 `deploy/envs/test.env` |
| 机器名硬编码自查 | 命中 1 条（0 条 dated） | 引擎 `machine_pinning` 1 条 @ `openspec/changes/add-workitem-roadmap-model/design.md:103`；人工复核为台账甄别表引用行、不含机器取值语义（advisory 非阻断，明细见 consistency-report S1） |

本节尾注：本地镜像同步为 `meta` 计数型输出（mirrored/removed），本轮首次同步发生于起草前、末次内容提交后以 `check_skill_copy_sync` 复核（见步骤 11）；C 表存量检查 18 条红全部落在历史实例 `2026.11.22-docs-restructure/lifecycle.json`（既有 F-159），本迭代 `lifecycle.json` 0 findings。

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 5 提交落分支（`a6614f46` / `d0650923` / `87022b40` / `0a0ffa3b` / `4bcf2d67`）；固化前工作树仅 `lifecycle.json` 未跟踪 |
| 2. 同步主干 | 执行 | `git rev-list --count HEAD..master = 0`，master 未前移，无需 merge（冲突步随之不适用） |
| 3. 冲突解决 | 不适用 | 无合并，无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；`openspec validate --changes` 4 passed；明细落 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/workitem-object-model` 初推 @ `4bcf2d67` |
| 6. 检出 | 执行 | 目标机 101 base clone fetch → `worktree add` 于 `~/.andops/worktrees/andops/feature/workitem-object-model` @ `4bcf2d67`，初态干净 |
| 7. 单元测试 | 执行 | andops 708/708 pass（116s）、cli 115/117 pass（2 skipped，123s） |
| 8. 构建/部署 | 执行 | `build` 幂等（零工作负载、零镜像）；`up` 幂等确保 ns `andops-feature-workitem-object-model` |
| 9. 系统内 / 端到端 | 执行 | systest 29/29 pass（38s；首跑单套件偶发红，见偏差记账）；e2e fail（`entry-contract` 演练步，归 F-162） |
| 10. 证据 | 执行 | `latest/` 8 件 + `runs/` 13 件回传；名称集合相等、逐件 SHA256 相等、目标机工作树 `git status` 空（③ 满足） |
| 11. 提交并推送 | 阻塞 | 验证产物 + `lifecycle.json` + static 证据已本地提交（`ef22f2b8` / `c851e07a`）；`and-feature-assess` 返回 `recommended_disposition=block`（e2e fail 归 F-162），按停止纪律未推送，交人裁决 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 9 systest | 首跑 1 套件 rc=1（`owner-coverage.test.sh`），同树单跑 29/29 全过、复跑层绿 | verify-standards §八「某层失败 → 证据按实际状态记 fail / not_executed」+ 复跑覆盖；证据取复跑版（`summary.json` status=pass） |
| 步骤 9 e2e | 整包 fail（`演练步失败：entry-contract`） | 既有 F-162 / F-131（批次 1 `entry-contract-convergence` 承接中）；本轮改动未触 `deploy/`，按 §八 记账继续 |
| 前置门禁 C 表 | `check_lifecycle_object_list.py` 全仓 rc=1（18 条） | 18 条全在历史实例 `2026.11.22-docs-restructure`（F-159 存量数据债务）；本迭代实例 0 findings，按「历史冻结实例不回改」记账继续 |
| 前置门禁机器取值 | 命中 1 条（`design.md:103`） | 复核为台账引用行、无机器语义（consistency-report S1）；advisory 非阻断 |
| 台账交接 | M 重定 6 条 / T 重定 3 条未执行 | 单写者红线（`AGENTS-docs.md` §1.8）；交接待办已写迭代 README，master 侧执行 |
| 迭代解析 | 引擎按分支解析迭代失败（plan/evidence 均 missing，扫描 0 根），显式 `--iteration` 后 unit/systest/e2e 正常寻址 | F-02 复发面（入口迭代解析仍以页脚 `**分支**` 为键，而本轮按声明制未写该行）；本报告按显式 `--iteration` 取证，作为 F-02 的又一实证 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.24-workitem-object-model | R-1..R-12 逐项可映射到 D1-D10 决策与 unit/systest/e2e 通过标准（R-1/R-3/R-6/R-7/R-8/R-9 由 unit 判据覆盖；R-2/R-5/R-11/R-12 由 systest 命令级判据覆盖；R-12 的批次树形态由 e2e 演练链与 dispatch-verify 实例复核） | 对齐 | 每条 R 均有判据摘要（requirements.md「判据摘要」）、技术决策依据（design.md D1-D10）、层通过标准（test-plan.md「通过标准」），无缺口 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|---------|
| 2026.11.24-workitem-object-model | code | 不适用 | 不适用（无 audit 面，按 `AGENTS-code.md` 纪律；机器判定见 unit/systest 证据） | 本报告本节 |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 新（待登记） | D | 下游项目经 `and update` 后缺 `dev-notes/milestones.md` / `tasks.md` 时 `precommit` rc=2 | 拟立 `seed-ledger-pages-on-update`（update 播种空册，或 checker 缺册跳过记因） |
| 新（待登记） | F | 共享 runner 下 `and-machine-provision/tests/owner-coverage.test.sh` 首轮偶发 rc=1，单跑不可复现 | 拟立 `investigate-systest-suite-flake`（记录首跑环境、Job 并发面；暂记观察） |
| F-162 | F（既有） | e2e `entry-contract` 演练步 7 断言红（本轮复现同一失败面） | 既有承接 `fix-entry-contract-dup-assertions`（批次 1 / `pin-contract-test17-evidence-sandbox`）；本轮仅更新进展 |
| F-159 | F（既有） | C 表存量实例红 18 条（历史 `2026.11.22-docs-restructure`） | 既有承接 `fix-legacy-lifecycle-instances`（master 侧裁决） |
| F-02（复发） | F（既有） | qualify 引擎按分支解析迭代失败，需显式 `--iteration`；本轮按声明制未写页脚 `**分支**` 行 | 既有 `align-entry-iteration-parse`（拟立）；建议与 F-153 同批裁决 |
| D-29 / D-32 / D-37 / F-115 | D/F（既有） | 本轮四条承接项实现完成（tasks 全完、证据出） | 交 master 侧 `and-feature-admit` 归档阶段按承接反查关闭；M/T 重定交接待办同窗执行 |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 116（andops）/ 123（cli） | — | — | 无 |
| systest | 38 | — | — | 无 |
| static | — | — | — | 无 |
| e2e | —（证据无 timing 字段） | — | — | 无 |
