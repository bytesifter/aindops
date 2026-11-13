# 验证报告 wire-priority-contract-consumers

- 时间：2026-11-12 23:07:00（Asia/Shanghai）
- 分支：feature/wire-priority-contract-consumers
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.7（`references/verify-standards.md`）
- 代码指纹：`bae2fc3126c30cfbe5d57c0b4c6f4bb5cce0d02cd82458c9b15c5ad88010c663`

## 要点（先看这里）

- 本轮验证：全链绿——11 步无阻塞，门禁四项全过，unit 双单位经入口 pass，内容面 norm 审计 8 维度通过
- 证据：unit 2 单位（andops 368/368、cli 114/114）+ static 1（shell-syntax，首判 stale 即愈）+ 一致性核对（可复核 CRITICAL 0）+ norm-audit（0 确证）+ 本地静态自检（pytest 342 / check_norms 0 / ledger OK）
- 需要你处理 / 异常：无阻塞；2 条记账 + 2 条实施发现待 master 侧登记定级（详见下）

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_merge_check.py --completeness-only`：10/10，incomplete=0（`verify-standards.md` §二） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值；首判互引 broken（test-plan 未带 R-x 标识）→ 补 R-1..R-4 引用（8b6d6f52）后复判 ok |
| 形态声明 / 复核结果 | 未声明（pure_doc：declared=null / review=not_declared） | 迭代触及 norms/ 与 skills/，非纯文档——三件套照常，豁免不适用（`AGENTS-docs.md` §1.8） |
| 本地镜像同步 | 已同步（mirrored=0） | 本轮命中 skills/ → `local_copy_sync.py` 运行；0 差异（3.1/4.1 已同轮同步副本面）（`verify-standards.md` §二） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | apply 6 提交 + 互引修复 8b6d6f52；工作树洁净、已在 feature 分支（无游离态固化内容） |
| 2. 同步主干 | 执行 | `merge master --no-edit` → Already up to date（master 无新提交） |
| 3. 冲突解决 | 不适用 | 无冲突产生 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；1 条 SUGGESTION 记账；明细落 `consistency-report.md`（`verify-standards.md` §三） |
| 5. 推送 | 执行 | `push -u origin` → gitee 新分支（cacd8cdf 含全部前置提交） |
| 6. 检出 | 执行 | 机器 101：base clone fetch → `worktree add ~/.andops/worktrees/andops/feature/wire-priority-contract-consumers`（cacd8cdf） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` overall=pass；`test --layer unit --async` 双句柄 wait/collect 全 rc=0：andops 368/368、cli 114/114，指纹 bae2fc31 与本地现 tip 一致 |
| 8. 构建/部署 | 不适用 | systest / e2e 计划表态豁免 → 无构建产物消费方；`warm` 入口未暴露记不适用（`verify-standards.md` §五，[禁止] 臆断预热方式） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态解析（`test-plan.md` ```test-stances```）：unit=needed（已执行）；systest=not_needed（理由非空）；e2e=not_needed（理由非空）——显式豁免不产生证据义务（§1.3 三态） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}`（summary.json + report.md）+ `latest/checks/shell-syntax.json` + `consistency-report.md` + `norm-audit-report.md` + `static-self-check.md` |
| 11. 提交并推送 | 执行 | 证据随分支提交推送；test-reports 位于指纹排除面（`worktree_merge_check.py:298` 路径段匹配），不再扰动 bae2fc31 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 前置门禁 | 首判 `docs_triad` 互引 broken（test-plan 未以 R-x 引用需求项） | `verify-standards.md` §二 fail-closed → 补 R-1..R-4 引用后复判 ok（commit 8b6d6f52） |
| 前置门禁 | judge#1 快照 expected_fingerprint=978ebf9… 与终态证据 bae2fc31… 不同 | `reverify` 块为判定时刻快照（`verify-standards.md` §二：[禁止] 手工转录重算块内事实）；互引修复改动了非排除面文件使指纹演进；终态证据与本地现 tip 现算指纹一致（`worktree_merge_check.py:303`） |
| 远程执行 | ssh 引号两度被上层 shell 解析（F-12 已知缺陷） | 记账继续：改用 base64 / stdin 通道绕行，无执行后果（F-12 复议触发点未到，`issues.md` 暂缓行） |
| 内容面审计 | norm-audit 报 1 条语义·存疑（判据 §十 锚点枚举未覆盖后继校准补遗合法性） | 审计边界声明：判定态非严重度分级；入本报告实施发现留痕，交人裁决 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.12-wire-priority-contract-consumers | 全覆盖 | 对齐 | R-1 → 判据修订（D1-D4/D7）→ 静态守卫（check_norms + grep）；R-2/R-3 → 迁移与 checker（D1/D3/D5/D6）→ unit 坏样例逐条命中 + 真实台账 rc=0；R-4 → 四指针（D7/D6）→ grep + 八文件 diff；needed 层（unit）经入口双单位 pass，通过标准全部可判定且已满足 |

## 内容面审计（norm）

- 结论：8 维度通过 / 0 确证 / 1 待确认 / 2 通用项；确定性脚本双绿（check_norms errors=0 / check_skill_contracts 0 命中）
- 报告路径：`dev-notes/feature/2026.11.12-wire-priority-contract-consumers/test-reports/norm-audit-report.md`
- 待人工确认 1 条：判据 §十 校准锚点枚举未覆盖后继校准补遗的合法性（语义·存疑，交人裁决）

## 实施发现 + 去向（待登记清单）

| 发现 | 位置 | 去向 |
|------|------|------|
| `## 三、候选清单与归纳` 章节标题重复（L27 实为 §二续节，L31 才是真 §三）——「§三」锚点歧义 | `skills/and-feature-discard/references/discard-standards.md:27,31` | master 侧登记入台账定级派发（F-xx）；修复归 discard 域后续 change |
| 判据 §十 校准锚点枚举未覆盖后继补遗合法性（norm-audit 待确认区） | `norms/AGENTS-priority.md` §十 | master 侧登记；随 F-34 关闭轮一并裁决派发 |

## 图例

- <迭代> = `2026.11.12-wire-priority-contract-consumers`（`dev-notes/feature/2026.11.12-wire-priority-contract-consumers/`）；<change> = `wire-priority-contract-consumers`
