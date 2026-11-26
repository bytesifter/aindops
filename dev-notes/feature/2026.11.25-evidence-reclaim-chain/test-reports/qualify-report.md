# 验证报告 evidence-reclaim-chain

- 时间：2026-11-26 22:10:00
- 分支：feature/evidence-reclaim-chain
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10
- 代码指纹：349e9266e2b7eee3b91f743c0d469d8cc85305df0e3322f82ff62d145e89d707

## 要点（先看这里）

- 本轮验证：全链绿——5 项证据（unit×2 / systest / e2e / static）全部 `pass`，全部绑定指纹 `349e9266`；门禁引擎 `allowed=true`，`and-feature-assess` 判 `recommended_disposition=allow`（仅 5 条 `machine_pinning` advisory），11 步无阻塞。
- 证据：`runs/` 回传 51 件，文件名集合与逐件 SHA1 与目标机**相等**；一致性核对 0 条带位置证据的 CRITICAL。
- 需要你处理：① F-100 `prune --scope tmp --yes` 的 12 项删除**授权未获**（任务 5.2 未执行）；② F-61 的 stale 真机样本本机不可构造（4.1/4.2/5.1 记 `not_executed`）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判放行：窗口内闭环 + 跨域交接) | 8 条 change 中 6 条任务全绿；F-100 8/9（5.2 待删除授权）、F-61 9/11（4.1/4.2/5.1 不可构造）→ 均记 `not_executed` + 交接留痕，判据 verify-standards §七「任务完整性窗口类」 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值四项皆 `ok`；AI 复核三件套逐章有内容、页脚齐全（判据 AGENTS-docs.md §1.8） |
| 形态声明 / 复核结果 | 未声明（`not_declared`） | 引擎 `pure_doc`：`declared=null`、`review=not_declared`、`violations=[]`（本轮为混合面，不适用纯文档豁免） |
| 本地镜像同步 | 已同步 | 本轮改 `skills/` → `local_copy_sync.py` 同步 27 件并入 `cb1d005b`；`check_skill_copy_sync.py` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 2026-11-26 22:00 解析；`andops.yaml` `env=auto`（未声明 skip），环境层适用 |
| 机器名硬编码自查 | 命中 5 条（0 条 dated）；`and-feature-assess` 判 `allow` | 引擎 `machine_pinning` 5 条均 `dated=false`（`extend-once-domain-reclaim/proposal.md:5,35`、`recycle-pod-health-aware/proposal.md:36` + `design.md:8`、`trace-garbled-evidence-path/tasks.md:27`）；评估器 findings = 5 条同项 `warning`、`recommended_disposition=allow`。AI 判定：均为**当轮环境事实陈述**（`101` 是解析 `<声明面根>/machines/active` 得到的当轮目标机，非「以机器名为机制前提」），且 4 条落在指纹计入面（改写会改指纹并触发整轮重收）→ 保留并留痕交 admit 复判；判据 AGENTS-deploy.md §九 三态口径 + 本 skill advisory 条款 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 8 change 落地提交 `a199739c` / `20312eeb` / `2cb794a7` / `68648f4e` / `af65e49b`，修缺陷 `8a412e5e` / `ff302df7`，记录 `ff795af3`，副本同步 `cb1d005b`；按白名单路径 `git add -A -- <路径…>`，无裸 `-A` |
| 2. 同步主干 | 执行 | master 前进 2 提交（`cbf56132` 登记 F-171 / `0f69c76e` 登记 D-40，触及 `dev-notes/ledger/events` 属**非排除面**）→ merge `9fa9db72`；指纹 `21c1278` → `349e9266`，四层**全部重收**（旧证据作废，不复用） |
| 3. 冲突解决 | 不适用 | `ort` 策略自动合并 5 个台账文件，无冲突、无人工介入 |
| 4. 一致性核对 | 执行 | 8 条 change 逐个核对；**可复核 CRITICAL 数：0**，明细落 `test-reports/consistency-report.md`（2 条 incomplete 为真机执行缺口，非代码↔tasks 不一致） |
| 5. 推送 | 执行 | `origin/feature/evidence-reclaim-chain` ← `9fa9db72`（`cb1d005b..9fa9db72`）；本轮验证产物提交后再次推送（步骤 11） |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/evidence-reclaim-chain` `fetch` + `--ff-only` 到 `9fa9db72`；未另建验证副本 |
| 7. 单元测试 | 执行 | `unit/andops` pass（736/736）；`unit/cli` pass（117 passed / 2 skipped / 0 failed）；两层均 fp=349e9266 |
| 8. 构建/部署 | 执行 | e2e 演练内 `build` → `up` → `check --json overall=pass` → `smoke` 全绿；ns `andops-feature-evidence-reclaim-chain` |
| 9. 系统内 / 端到端 | 执行 | `systest/andops` pass（29/29，含入口契约整套件 pass=323 fail=0）；`e2e` pass（1/1，全动词演练 build→up→check→smoke→recycle×2→entry-contract） |
| 10. 证据 | 执行 | 4 层 + `static/checks/shell-syntax`（rc=0）全部 fp=349e9266，落 `test-reports/latest/`；回传 51 件（集合相等 + 逐件 SHA1 相等）；另产一致性核对报告与 `test-reports/norm-audit.md` |
| 11. 提交并推送 | 执行 | 证据 / 报告 / C 表提交（均在指纹排除面，提交后指纹不变）并推送；推送后目标机复拉验证工作树 `git status --porcelain -uall` 为空 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 门禁 9（C 表闭集） | `check_lifecycle_object_list.py` rc=1 / 60 条 finding，**全部落在其他迭代**的 `lifecycle.json`（`2026.11.22-docs-restructure` / `2026.11.25-norm-tier-and-authority` / `2026.11.26-align-norm-four-layers`）；本迭代 0 条 | 继承性红：master 基线同为 60 条 / 本迭代 0 条（`0f69c76e` 实测同数同文件）→ 非本轮引入；判据 verify-standards §三 第 9 门（以本迭代 `lifecycle.json` 为对象） |
| 门禁 10（报告体例，回归面） | `check_report_schema.py --type governance` **模板模式**仍有 11 条既有 schema↔模板表头漂移 | 既有事实（本轮未改模板表头），本轮只校验本轮 qualify 报告（`--report` 模式通过）；已列待登记项 → verify-standards §三 第 10 门「历史冻结报告不回改」 |
| 步骤 1（F-100 任务 5.2） | `prune --scope tmp --yes` 的 12 项（≈1.7 MB，全部 >7 天）**未删除**：删除为不可逆动作且未获授权 | 安全地板：不可逆动作须人授权（safety-redlines.md §二）；证据记 `not_executed` + 交接 |
| 步骤 8/9（F-61 任务 4.1/4.2/5.1） | 真机 stale 样本**不可构造**（kubelet 按 `activeDeadlineSeconds` 终止容器，无可观测超期 pod；构造手段被安全地板禁止） | 记账继续（verify-standards §八「某层失败 / 未执行」）；代偿证据 = 离线用例 21-d（stale 放行）+ 真机健康 Job 拒收（`healthy f61-healthy-ln92q within-deadline`） |
| 步骤 7/9（首轮 e2e 红） | 契约套件 (5-x) recycle 场景红：测试桩缺 `pods/jobs -o json` 读取面；随后 `--json` 用例红：守卫人读文案污染 stdout | 已修真缺陷（`8a412e5e` 补桩、`ff302df7` `say()` 分流至 stderr），重跑 pass=323 fail=0；判据 verify-standards §八「失败按实际状态记 / 修后重跑」 |
| 步骤 9（systest 波动） | `skills/and-machine-provision/tests/owner-coverage.test.sh` 一次 rc=1（Job 内） | 重跑 pass；直连目标机亦 pass → 记为波动事实，不升级为层失败（同轮 summary 为 pass） |
| 步骤 7/9（静态检查并发） | 与 e2e 并发时 ns 处于 terminating，`shell-syntax` rc≠0 | 改**顺序执行**后 rc=0；dev/deploy 纪律「长动作不并发抢域」 |
| 步骤 10（收证范围） | 目标机 `runs/` 与迭代 `runs/` 51:51 相等、逐件 SHA1 相等；目标机工作树在提交前含未跟踪证据件（`??`），推送后复拉为空 | verify-standards §7.1 三项回传验收 |
| bootstrap（gate-changing change 双指纹） | 本轮触及门禁规则文件集（`skills/_shared/references/evidence-contract.md`、`skills/and-feature-qualify/references/verify-standards.md`）→ 引擎 `bootstrap.required=true` | **双指纹留痕**：分支口径 `349e9266e2b7…` / master 口径 `32c4fe03bc39…`（master@`0f69c76e` 实测）；两侧 `fingerprint_scheme` 同为 `aeba16f6acd1` → 排除面与算法未变，无口径自指；合并后由 master 侧复核（verify-standards §七 bootstrap 条） |
| 步骤 11（C 表回写） | 用 PowerShell `Set-Content -Encoding UTF8` 回写 `lifecycle.json` 引入 UTF-8 BOM，`check_lifecycle_object_list.py` 报「解析失败」（本迭代 1 条） | 自查发现 → 改 Python 无 BOM 重写（`newline='\n'`）并复检「本迭代 0 条」（提交 `0ba4cde9`）；判据 verify-standards §三 第 9 门 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.25-evidence-reclaim-chain | 全覆盖（R-1..R-8 → D1..D8 → unit / systest / e2e 三层通过标准逐项对应）；唯一缺口 = R-8 环境面仅覆盖「离线 stale 放行 + 真机健康拒收」，stale 真机样本 `not_executed` | 对齐 | `test-plan.md` 三层表态全 `needed` 且各层均有证据；R 项与 tasks 逐条可指认（明细见 `consistency-report.md`）；缺口已记账并给承接去向 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|---------|
| 2026.11.25-evidence-reclaim-chain | norm | and-norm-audit | pass（7 通过 / 1 待确认，可复核 findings 0；机械面 0 errors / 11 warnings 与 master 基线同数） | `dev-notes/feature/2026.11.25-evidence-reclaim-chain/test-reports/norm-audit.md` |
| 2026.11.25-evidence-reclaim-chain | code | 不适用（无 audit 面） | 不适用 | 代码面按 `norms/team/AGENTS-code.md` 既有纪律；机器面由 unit / systest / e2e 覆盖（closeout-orchestration.md §三） |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 待登记-1 | F | `check_report_schema.py --type governance` 模板模式 11 条既有 schema↔模板表头漂移，治理 / 废弃报告的结果节校验会连带受影响 | 交 master 侧 `and-workitem-register` 登记（承接方向：报告 schema 与模板对齐） |
| 待登记-2 | F | 规范正文相对链接基址不统一（约 200 条链接仅在 skill 副本落点可解析；`check_norms` 11 条 `norm-ref-direction` advisory 与基线同数） | 交 master 侧登记（可与 F-169 同族）；本迭代范围不变 |
| 待登记-3 | F | `skills/_shared/tests/check_stray_files.py` 与 `skills/_shared/worktree_shell_clean.py` 已落地但未接入任何收口 / 治理套件，需人工显式调用 | 交 master 侧登记（承接方向：收口套件接线，否则 F-75 / F-84 判据无自动守卫） |
| 待登记-4 | F | F-61 的 stale 真机样本在 `101` 上不可构造（kubelet 按 `activeDeadlineSeconds` 终止容器，无超期可观测 pod） | 交 master 侧登记（能力缺口：需可停 kubelet 或可造 pending 卡的样本机） |
| F-61 / F-100 | D | 承接行进展：F-61 = 9/11（4.1/4.2/5.1 `not_executed`，离线 + 真机健康拒收已覆盖）；F-100 = 8/9（5.2 待删除授权） | 交 `and-feature-admit` 归档阶段按承接反查；未完成项结转（关闭前须人判） |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit（andops） | 163 | — | — | 无 |
| unit（cli） | 92 | — | — | 无 |
| systest | 56 | 240 | -77% | 无（连续多轮远低目标，无需调参） |
| static | 25 | — | — | 无 |
| e2e | 375 | — | — | 无（含入口契约整套件 323 断言；本轮集群热态，冷态重建会更长，故不设目标线） |

## 图例

- 短把手：`<迭代>` = `dev-notes/feature/2026.11.25-evidence-reclaim-chain/`；`<change>` = 本分支携带的 8 条 openspec change。
