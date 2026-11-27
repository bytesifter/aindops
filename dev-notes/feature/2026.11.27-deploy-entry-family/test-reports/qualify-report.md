# 准出验证报告：deploy-entry-family

- 入口指纹：branch `feature/deploy-entry-family` / worktree `.agents/worktrees/deploy-entry-family` / host Windows（DSH desktop）/ session `session-51102fb6-b3f9-4560-b1bb-206fd636d6d3`
- 验收档：`delivery`；本轮执行层：unit / systest / e2e / static（计划表态段未填 → 按「未表态从严 = 三层全跑」）
- 报告时间：2026-11-27 22:00（Asia/Shanghai）

## 要点（先看这里）

- **三层全绿 + 静态检查绿**：unit/andops 755/755、unit/cli 120 pass（2 skip）、systest/andops 29/29、e2e 1/1、static/shell-syntax rc=0。
- **本批 4 件 change 的实施完成**（各自 tasks 余项仅目标机实跑，见上表）；F-170 修复 change `diagnose-cli-runner-spawn-flaky` 25/25 完成，其关键发现是**诊断改造引入的语义回归**（非资源争抢）。
- 门禁机械面：`iteration_binding=ok`（carried 5 = declared 5）、`lifecycle_instance=ok`（本迭代 0 问题）、`docs_triad=ok`。

## 门禁判定

| 项 | 结论 | 依据 |
|---|---|---|
| 执行入口 | 非 master worktree ✓ | `git branch --show-current` = `feature/deploy-entry-family` |
| 改动门槛 | 达标（代码 + 规范 + 文档） | `git diff master...HEAD` 非空 |
| 迭代↔change 双向一致 | **ok** | carried 5 / declared 5（迭代 README 清单含本批五件） |
| 三件套齐备与对齐 | **ok** | `docs_triad` requirements/design/test-plan/cross_refs 全 ok |
| 机器名硬编码自查 | 无命中 | `machine_pinning` 无命中条目 |
| C 实例表 | **ok** | 本迭代 `lifecycle.json` 0 问题（仓内其余 24 处属存量 F-159） |

## 验证闭环步骤

| 步 | 动作 | 结局 | 证据 / 说明 |
|---|---|---|---|
| 1 固化 | 本批改动与工件已提交 | 执行 | 提交链至 `c5c5d52a` |
| 2 同步主干 | `git merge origin/master` | 执行（无冲突） | `446cc533` 起同步；本轮 `Already up to date` |
| 3 冲突解决 | — | not_applicable | 无冲突 |
| 4 一致性核对 | change↔代码 | 记账 | 五件 change 的触碰面与实际 diff 逐项相符；无带 `<file>:<lines>` 证据的 CRITICAL |
| 5 推送 | `git push` | 执行 | `origin/feature/deploy-entry-family` = 分支尖端 |
| 6 检出 | 目标机 base clone + `worktree add` | 执行 | `~/.andops/worktrees/andops/feature/deploy-entry-family` |
| 7 单元测试 | `test --layer unit`（andops + cli） | 执行 | 755/755；120 pass / 2 skip，fp `ce79fd4` |
| 8 构建/部署 | `check --json` / `build` / `up` | 执行 | overall=pass；build 零镜像；ns `andops-feature-deploy-entry-family` 幂等确保 |
| 9 系统内/端到端 | `test --layer systest` / `test --layer e2e` | 执行 | 29/29；e2e 演练 build→up→check→smoke→recycle×2→entry-contract 全过 |
| 10 证据 | 分层证据 + 回传 | 执行 | `latest/{unit,unit/cli,systest,e2e,checks}` 已回传本地并入库 |
| 11 提交推送 | 验证产物随分支提交 | 执行 | 见提交链（evidence + lifecycle + 本报告） |

## 偏差记账

1. **计划表态段未填**（`test-plan.md` 的 `test-stances` 三行为占位）：按「未表态从严」执行三层全跑，未偏离执行面，仅偏离「按表态装配」的可选路径。
2. **e2e 首轮红**：`演练步失败：entry-contract`——原因是新增守卫 (27-e) 自身转义错误（`grep -qF` 单引号内多写反斜杠），修复（提交 `c5c5d52a`）后 e2e 转绿。属**用例缺陷**，非产品缺陷。
3. **F-170 诊断结论中途更正**：接线后残余的「恒定 102/17」被先判为层内并发争抢，实测（workers=1/2/4 计数完全一致）推翻了该假设，最终定位为 `runNode` 把「正常非零退出（数字 code）」吞成 `null` 的诊断回归；修复后本地 122/122、目标机双层全绿。D5（requests-only）与 D6（折减）因此定位为**加固**而非根因修复，已写入该 change 的 design「事后更正」节。
4. **1.2（OOM 事实）**：`summary.runner.last_terminated_reason` 为空=无 OOMKilled 记录；采集链路已就位（D7）。

## 三件套语义对齐结论（AI 判定）

- `requirements.md` R-1..R-7 与实际 diff 逐条命中：入口 `--iteration`、契约 ns 自愈与存量收敛、`prune --scope images` 判据、看管四态记账、dev-notes 身份口径——**无空头需求**。
- `design.md` D1..D8 均有对应实现或显式取舍记录；D5/D6 的定位已由「事后更正」节校正，**无隐性偏离**。
- `test-plan.md` 通过标准与实际证据面一致（unit 计数、systest 29 套件、e2e 单包、static rc=0）；分层表态待人确认。

## 内容面审计

- 路由判定：本轮内容面 = `code`（deploy.sh + cli/test）+ `norm`（AGENTS-deploy §三 / §3.2、governance-standards、agents-defaults）。
- 规范面机械核对：`check_norms.py .` rc=0（11 条 advisory 与 master 基线同数，无新增）。
- 语义审计（and-norm-audit / and-implementation-audit 完整轮）本轮 **未执行**：记 `not_executed` + 原因「本批为入口矩阵与诊断面改动，规范面以 checker + 目标机三层证据承担；完整语义审计交 admit 侧内容面路由裁决」。**[禁止] 以「已驱动入口」冒充审计完成。**

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| **门禁引擎与声明制断层**：`skills/_shared/worktree_merge_check.py:765-778` 的 `resolve_iteration` 仍**硬要求**迭代页脚 `**分支**`（缺失即 `mismatch` → `iteration=None` → 证据扫描「0 个根目录」→ 全层判 missing）。而声明制（`norms/core/AGENTS-docs.md` §1.8）已删除该行、入口 `iter_dir` 已支持声明制 | **新问题，必须登记**：建议立 change 修引擎解析（接受「页脚无分支 + 目录名唯一命中」）。本迭代暂以兼容行解封（README 已注记「仅过门禁、非身份权威、引擎对齐后删除」） |
| `and-feature-assess` 语义判定未执行（仅跑引擎面 `worktree_merge_check.py`） | admit 前补执行 |
| 分层表态三行原为占位，门禁判「stance 非法」后按实跑结果定稿（三层全 needed） | 已定稿（本报告同批） |
| 证据指纹随内容变更而失效：修 27-e、加兼容行、填表态、提交 evidence 都会改 fp（`test-reports/` 与 `lifecycle.json` 在排除面内，README/三件套不在） | 运维口径：**内容定稿后一次性重跑全层**，再回传；本报告即为该口径的实证 |
| 仓内存量 `lifecycle.json` 24 处不合规（F-159 已知） | 台账 F-159 承接批统一修复 |
| `collect` 曾出现「完成但零证据」 | 已由 D7 后置断言兜住 |
| 迭代解析 note「未按分支解析（mismatch）」在声明制下仍出现（同第一条根因） | 随引擎修复一并消失 |

## 阶段耗时与目标

| 层 | 耗时（terminal_elapsed） | 并发留痕 |
|---|---|---|
| unit/andops | 66–72 s | workers=2, units=2, unit_share=2 |
| unit/cli | 63–74 s | 同上 |
| systest/andops | 47 s | workers=2, units=1 |
| e2e | 单包（整轮演练） | — |
