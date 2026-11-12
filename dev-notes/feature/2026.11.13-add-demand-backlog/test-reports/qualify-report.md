# 验证报告 add-demand-backlog

- 时间：2026-11-13 07:40:00
- 分支：feature/add-demand-backlog
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.7（2026-11-11）
- 代码指纹：`5e0cec3e81ff813f1d56fc52bce1a45343eb483c5c4d71b7e54effaa185d7010`（unit 双单位证据同指纹，树尖 `f27191e`）
- 迭代：`dev-notes/feature/2026.11.13-add-demand-backlog/`（`**change 清单**：add-demand-backlog`）

## 要点（先看这里）

- 本轮验证：**链路绿**——unit 2 单位全 pass（andops 377/377、cli 112/114 含 2 skipped，与上轮持平）+ 静态检查 shell-syntax rc=0，systest / e2e 按计划表态显式豁免（零入口 / 零运行时改动）；11 步无阻塞。
- 证据：unit 2 份 + checks 1 份，同指纹 `5e0cec3e`；豁免通道 2 层（`not_needed` + 非空理由，不产证据义务）。
- 需要你处理 / 异常：无阻断。2 条实施发现待台账登记（入口 `--json` 参数序缺陷、引擎迭代解析过渡期偏差），去向见实施发现节。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py`（重取）携带集 {add-demand-backlog}；`--completeness-only`：total 10 / done 10 / incomplete 0 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok；R=ok / D=ok / T=ok；互引=ok | `worktree_merge_check.py` `docs_triad` 机械值；`plan_source=2026.11.13-add-demand-backlog`（表态段读到，systest/e2e 判 `skipped`）；AI 语义结论见下节 |
| 形态声明 / 复核结果 | 未声明（非纯文档） | 引擎 `pure_doc.declared=null`、`review=not_declared`；本轮触及 norms/ skills/，豁免不适用 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`：`mirrored 2`（check_demand_backlog.py + test 文件 → `.dsh/skills`） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | apply 期 4 提交（`7093eef9` 工件 → `dc8ead76` 台账 → `716e1d25` 改名+引用面 → `14b0aad0` 收口）+ 本轮 3 提交（三件套 `7b92ca9f`、页脚 `1dae8eaf`、核对报告 `f27191e6`） |
| 2. 同步主干 | 执行 | `git merge master` → Already up to date（master 无新提交，`master_ahead_commits=0`） |
| 3. 冲突解决 | 不适用 | 无冲突（无合并内容） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 **0**；1 条 SUGGESTION 记账；明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/add-demand-backlog`（new branch）；末次推送随证据提交 |
| 6. 检出 | 执行 | 目标机 101 `~/.andops/worktrees/andops/feature/add-demand-backlog`（base fetch + worktree add，HEAD `f27191e`） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` = `{"overall":"pass"}`；`test --layer unit --async` 两单位 → wait rc=0 → `--collect` 收证：andops **pass**（377/377）、cli **pass**（112/114，2 skipped），同指纹 `5e0cec3e` |
| 8. 构建/部署 | 执行 | `build` rc=0（零工作负载幂等零产出）；`up --env test` rc=0（ns `andops-feature-add-demand-backlog` 幂等确保） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `not_needed`（理由非空）：零入口 / 零部署脚本 / 零运行时改动，契约矩阵与全动词链被测对象未变（`AGENTS-test.md` §1.3 豁免通道，不产证据义务） |
| 10. 证据 | 执行 | 目标机收证后 scp 回传入库：`test-reports/latest/{unit/andops, unit/cli, checks/shell-syntax.json}`；静态检查 `test --layer static` rc=0 |
| 11. 提交并推送 | 执行 | 证据 + 本报告随分支提交并推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 探针 | `check --env test --json` 空输出：入口公共段 `AM_JSON=0`（deploy.sh:1394）重置外部前缀赋值，verb 层只认首参 `--json`（deploy.sh:481）——改用 `check --json --env test` 拿到 `{"overall":"pass"}` | verify-standards §七「记账 + 继续」；入口参数解析缺陷属实施发现（去向见下），非本轮 change 交付范围 |
| 设计清单 | design D8 引用面清单漏列 `docs/architecture/application.md:32`，grep 校验发现后补改；`.dsh/` 副本 `lint.py` 随源机械同步 | 同一意图的超集完成（consistency-report §四 D7 行）；设计清单型任务的验证列 [推荐] 用全仓 grep |
| 迭代页脚 | `**分支**` 兼容注记初版缺失 → 引擎 `plan_source=null`（表态段未读，systest/e2e 曾误视同 needed）；补「兼容注记」行（`1dae8eaf`）后判定正确 | verify-standards §二「停下补齐后重跑」路径已走完；根因（engine `resolve_iteration` 与 §1.8 声明制过渡期偏差）为既有债，见实施发现 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-add-demand-backlog | 全覆盖 | 对齐 | R-1 台账（D1/D5 + unit pytest 12 项与 checker rc=0 判据）、R-2 改名（D4 + git grep 零残留判据）、R-3 引用面（D4/D5 + grep 与守卫 rc=0）、R-4 priority 扩展（D6 + check_norms 判据）、R-5 旧名防回流（D8 + check_skill_contracts 判据）；needed 层 = unit（双单位 + static），豁免层有表态有理由；无 R 项缺层、无 needed 层无断言 |

## 内容面审计（页脚 `**内容面**：norm`）

按内容面路由调 `and-norm-audit`（八维度：确定性五维复用 `check_norms.py` errors 0 / warnings 0；语义四维 AI 判定全通过）；判定板与三分区明细见 `test-reports/norm-audit.md`——确证问题 0、待人工确认 0、信息项 2（单写者无机械强制为同构先例；引擎解析过渡期偏差为既有债）。code 面无专属审计（F-14 已知缺口，pytest 12 项 + 守卫套件确定性覆盖）；docs 面为引用面机械改指，design 审计不适用。

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| 入口 `check` 的 `--json` 开关失效（公共段 `AM_JSON=0` 重置 + verb 层只认首参；标准命令形态 `check --env test --json` 拿不到 JSON） | **待登记新 F 项**（admit 轮写入 `dev-notes/issues.md`）；承接 change 拟立 `fix-entry-json-flag`（判据 = `--json` 任意位置生效或 AM_JSON 不被重置 + systest 契约用例覆盖） |
| 引擎 `resolve_iteration`（`worktree_merge_check.py:460`）仍依赖页脚 `**分支**` 行定位迭代与计划读取，`AGENTS-docs.md` §1.8 声明制已删该锚——新迭代缺行即 `plan_source=null`（表态段失效、全层误视同 needed） | **待登记新 F 项**（与 F-31 同族、独立于本 change）；承接 change 拟立 `align-engine-iteration-declaration`（判据 = 声明制路径（binding.iterations）直接定位计划与证据，页脚 `**分支**` 仅作兼容注记）；本轮以兼容注记绕行 |

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.13-add-demand-backlog/`；<change> = `add-demand-backlog`。
- `missing`/`stale` = 证据缺失或指纹不符；`pass` = 证据齐全且指纹匹配；`skipped` = 计划表态显式豁免（`not_needed` + 非空理由）；`not_applicable` = 义务不适用。

**最后更新**：2026-11-13
**版本**：1.0
