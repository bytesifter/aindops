# 验证报告 declare-priority-rules

- 时间：2026-11-12 17:00:00
- 分支：feature/declare-priority-rules
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：verify-standards.md 2.7
- 代码指纹：`a280543a067045f9a26ee41e8ee3ff1d154faf0367ec15b47697692e4af58ecd`

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；静态门禁四面全过（binding ok / 三件套 ok / cross_refs ok / 完整性 10/10）。
- 证据：4 层产出（unit 2 单位 365+114、systest 1、e2e 1、static 1，同指纹 `a280543a`）+ 本地守卫四件 rc=0。
- 需要你处理 / 异常：无。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `--completeness-only`：10/10 任务完成（`worktree_branch_changes.py` 口径=命名 ∪ diff ∪ 未提交，命中 openspec/changes/declare-priority-rules/） |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值（首轮 T=missing 已按 reasons 补 `2026.11.12-declare-priority-rules/`，互引 broken 已按 reasons 补 R-<n> 引用后复跑转 ok）；语义对齐结论见下节 |
| 形态声明 / 复核结果 | 未声明 / not_declared | 引擎 `pure_doc`（本轮 diff 含 `norms/`、`AGENTS.md`，非白名单⊆，不声明纯文档，从严全查） |
| 本地镜像同步 | 不适用(本轮未改 skills/) | `git diff master --name-only` skills/ 命中 0；未提交 skills/ 命中 0 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `754a2a11`（判据+数值+路由+指针+三件套，12 文件 +569）；`d1321ef9`（test-plan R-<n> 互引） |
| 2. 同步主干 | 执行 | `git merge master` → Already up to date（master=8c6bb5df，0 behind） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；1 条 SUGGESTION 记账（正文「满分 100」字面量，位置 `norms/AGENTS-priority.md:90`）；明细落 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `git push -u origin feature/declare-priority-rules` 成功（new branch） |
| 6. 检出 | 执行 | 101：base clone fetch → `git worktree add ~/.andops/worktrees/andops/feature/declare-priority-rules`（HEAD=d1321ef） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` = pass；`test --layer unit --async` 句柄 `andops-unit-andops-a280543a` / `andops-unit-cli-a280543a`，wait 双 complete（runner_rc=0）→ collect：andops 365/365 pass、cli 112 pass+2 skip，指纹 `a280543a…` 一致 |
| 8. 构建/部署 | 执行 | build：零清单幂等成功；up：ns `andops-feature-declare-priority-rules` 幂等就绪 |
| 9. 系统内 / 端到端 | 执行 | systest 句柄 `andops-systest-andops-a280543a`：28/28 pass；e2e（同步）全动词演练 rc=0（build→up→check→smoke→recycle×2→entry-contract） |
| 10. 证据 | 执行 | 迭代内 `test-reports/latest/{unit×2, systest, e2e, checks}`（summary.json+report.md，收集方派生）+ runs ×5 回传 + norm-audit-report + consistency-report + static-self-check |
| 11. 提交并推送 | 执行 | 验证产物提交后再次 push（见提交哈希） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 门禁首轮 | `docs_triad` R/D/T=missing、互引=broken、孤儿 change | verify-standards §二「未齐备 → 停下补齐后重跑」——补迭代三件套与 R-<n> 互引后复跑转绿，非空跑 |
| static（首轮 judge） | `checks/shell-syntax` 指纹 stale | `AGENTS-test.md` §4.4「视同未执行，重跑即愈」——101 上对本轮树重跑 rc=0 转正 |
| 一致性核对 | 1 条 SUGGESTION（「满分 100」字面量，无位置级违规） | verify-standards §三「非 CRITICAL finding 记账继续」 |
| push stderr | gitee remote 提示信息（非错误，exit=0） | 记账；不构成「推送失败」 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.12-declare-priority-rules | 全覆盖 | 对齐 | R-1→D2/D3/D4/D7/D8（判据正文与四入口）→ unit（守卫套件）与 static；R-2→D2/D5/D6（数值段）→ unit + static（受限解析器）；R-3→D1/D8（路由行）→ unit（层归属守卫）；R-4→D1（台账指针）→ unit（ledger checker）；R-5→静态自检四件（本地留痕 rc=0）。三层表态全 needed 且均有同指纹证据；无孤儿 R、无未兑现表态 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 |
|------|--------|-----------|------|
| 2026.11.12-declare-priority-rules | `norm` | and-norm-audit | 八维度 8 通过 / 0 不通过 / 0 待确认；确证 0、待确认 0、信息项 2（模板衔接指针、`P0+已派发` 组合读法）；确定性脚本 errors=0。报告：`test-reports/norm-audit-report.md` |

## 实施发现 + 去向 / 待登记清单

> 台账单写者：本报告只登记，不改 `dev-notes/issues.md`；由 `and-feature-admit` 准入收口时汇总登记。

| 发现 | 去向 |
|------|------|
| 判据 §六 允许 `P0 + 已派发` 组合（分带与语义句并存），后续 checker 断言「P0⇒待修」落地前需先裁决该组合 | 归 `wire-priority-contract-consumers`（拟立，requirements 下游承接项已登记） |
| 台账既有 24 行尚未回填 `分数 [标签]`（本迭代按设计边界不追溯） | 下一轮 admit / tidy 顺手重算（判据 §九；参照 change `design.md` §D9 校准表粘贴） |

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.12-declare-priority-rules/`；<change> = `declare-priority-rules`。
