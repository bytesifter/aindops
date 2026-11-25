# 验证报告 workitem-object-model

- 时间：2026-11-24 18:05:00
- 分支：feature/workitem-object-model
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10
- 代码指纹：f2df43ca09866726decf3b03192d5499e92299d1f083b15827d828eb53d94901

## 要点（先看这里）

- 本轮验证：四层全绿——unit 708 + 115（2 skipped）、systest 29/29、e2e 1/1、static shell-syntax rc=0，同一指纹 `f2df43c`。
- 证据：3 层 + 静态检查（`latest/` 9 件、`runs/` 30 件），名称集合与逐件 SHA256 对拍全等，目标机工作树已回干净。
- 需要你处理 / 异常：准出阶段追加了 `deploy/tests` 修正（F-131，核定范围外，见偏差记账）；台账重定交接待办仍未在 master 执行。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 四条 `--completeness-only` 全 complete（16/16、11/11、13/13、5/5），无 incomplete / undecidable |
| 迭代解析 / 三件套齐备 | R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值四项全 ok；语义结论见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 | `pure_doc.review=not_declared`（页脚无 `**形态**` 行，按 code 面从严） |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 已执行（skills/ 改动，`.dsh/skills` 与源一致） |
| 环境快照 | 101（解析自 `.dsh/machines/active`，解析时间 2026-11-24 15:26） | `101.env`：HOST=192.168.56.101；环境 `deploy/envs/test.env` |
| 机器名硬编码自查 | 命中 1 条（0 条 dated） | `machine_pinning` 1 条 @ `openspec/changes/add-workitem-roadmap-model/design.md:103`；人工复核为台账甄别表引用行、不含机器取值语义（advisory 非阻断，见 consistency-report S1） |

本节尾注：C 表全仓检查 18 条红全部落在历史实例 `2026.11.22-docs-restructure/lifecycle.json`（既有 F-159），本迭代 `lifecycle.json` 0 findings。

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 代码与工件提交至 `4bcf2d67`；准出阶段追加 `acaa4014`（deploy/tests 修正，见偏差） |
| 2. 同步主干 | 执行 | `HEAD..master = 0`，master 未前移，无需 merge |
| 3. 冲突解决 | 不适用 | 无合并，无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；`openspec validate --changes` 4 passed；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | 初推 `4bcf2d67`，修正后推 `acaa4014` |
| 6. 检出 | 执行 | 目标机工作树 @ `acaa4014`（base clone fetch → worktree add），初始干净 |
| 7. 单元测试 | 执行 | andops 708/708 pass（90s）、cli 115/117 pass（2 skipped，101s；首跑 2 例瞬时红，复跑绿） |
| 8. 构建/部署 | 执行 | `build` 幂等零镜像；`up` 幂等 ns `andops-feature-workitem-object-model` |
| 9. 系统内 / 端到端 | 执行 | systest 29/29 pass（28s）；e2e **1/1 pass**（entry-contract 修复后转绿）；static shell-syntax rc=0 |
| 10. 证据 | 执行 | `latest/` 9 件 + `runs/` 30 件回传；39 件逐件 SHA256 与目标机一致；目标机 `git status --porcelain -uall` 空 |
| 11. 提交并推送 | 执行 | 证据 + 报告 + `lifecycle.json` 提交后 push |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 准出阶段（核定范围外） | 追加 `deploy/tests/entry-contract.test.sh` 修正（集群段后恢复 `EV_ROOT/EV_LATEST` 契约沙箱，F-131）；该文件不属本批四条 change 的交付面 | 经人裁定「改 deploy/tests」后执行；按 `verify-standards` §八「记账 + 继续」留痕。与批次 1（`pin-contract-test17-evidence-sandbox` / `fix-entry-contract-dup-assertions`）同文件，admit 时需按 F-132 冲突面裁决归属 |
| 步骤 7 unit/cli | 首跑 2 例 `cli.test.mjs` `update --all` 失败（`null !== 0`，36s/46s），同树复跑 115/117 全过 | 瞬时抖动，证据取复跑版；与 `owner-coverage` 首跑红同族（共享 runner 偶发） |
| 步骤 9 systest | 首跑（旧指纹轮）1 套件 `owner-coverage.test.sh` rc=1，单跑 29/29 全过、复跑层绿 | 瞬时抖动，证据取复跑版 |
| 前置门禁 C 表 | 全仓 18 条红全部落在历史实例 `2026.11.22-docs-restructure`（F-159 存量） | 本迭代实例 0 findings；历史冻结实例不回改，记账继续 |
| 前置门禁机器取值 | 命中 1 条（design.md:103） | 复核为台账引用行、无机器语义（S1）；advisory 非阻断 |
| 迭代解析 | 引擎按分支解析迭代失败（扫描 0 根），显式 `--iteration` 后正常 | F-02 复发面（按声明制未写页脚 `**分支**` 行）；报告按显式入参取证 |
| 台账交接 | M 重定 6 条 / T 重定 3 条未执行 | 单写者红线（§1.8）；交接待办已写迭代 README，master 侧执行 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.24-workitem-object-model | R-1..R-12 逐项可映射到 D1-D10 决策与三层通过标准（R-1/R-3/R-6/R-7/R-8/R-9 由 unit 判据覆盖；R-2/R-5/R-11/R-12 由 systest 命令级判据覆盖；R-12 的批次树形态由 e2e 演练链与 `dispatch-verify` 实例复核） | 对齐 | 每条 R 均有判据摘要、技术决策依据与层通过标准，无缺口 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|---------|
| 2026.11.24-workitem-object-model | code | 不适用 | 不适用（无 audit 面，按 `AGENTS-code.md` 纪律；机器判定见四层证据） | 本报告本节 |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 新（待登记） | D | 下游项目经 `and update` 后缺 `dev-notes/milestones.md` / `tasks.md` 时 `precommit` rc=2 | 拟立 `seed-ledger-pages-on-update` |
| 新（待登记） | F | 共享 runner 偶发：`owner-coverage.test.sh` 首轮 rc=1、`cli.test.mjs update --all` 首轮 2 例 null!==0；同树复跑均绿 | 拟立 `investigate-shared-runner-flake`（记录两例首跑环境面） |
| F-131 | F（既有） | 组 (17) 未钉沙箱致 7 断言红——**本轮已修**（集群段后恢复 `EV_ROOT/EV_LATEST`），契约套件转绿 | 与批次 1 `pin-contract-test17-evidence-sandbox` 同文件；建议批次 1 复核后关闭，避免重复实现 |
| F-162 | F（既有） | e2e `entry-contract` 整包 fail——**本轮随 F-131 修复转绿**（e2e 1/1 pass） | 既有承接 `fix-entry-contract-dup-assertions`；建议批次 1 复核其余 17 系断言面 |
| F-159 | F（既有） | C 表历史实例 18 条红 | 既有 `fix-legacy-lifecycle-instances`（master 侧裁决） |
| D-29 / D-32 / D-37 / F-115 | D/F（既有） | 四条承接项实现完成、四层证据齐 | 交 master 侧 admit 归档阶段关闭；M/T 重定交接待办同窗执行 |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 90（andops）/ 101（cli） | — | — | 无 |
| systest | 28 | — | — | 无 |
| static | —（证据无 timing 字段） | — | — | 无 |
| e2e | —（证据无 timing 字段） | — | — | 无 |
