# 验证报告 skill-contract-alignment

- 时间：2026-11-23 21:20:00
- 分支：feature/skill-contract-alignment
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9（references/verify-standards.md）
- 代码指纹：f3efc5455765abd5c1d67664edd01730eaf399f7175abf7e54a96dfbe9d6abe8

## 要点（先看这里）

- 本轮验证：全链绿——11 步 7 执行 4 不适用、零阻塞；门禁 allowed=true（engine 全绿）
- assess：recommended_disposition = **allow**（机械事实 allowed=true + 3 findings 全部记账级：无带 `<file>:<lines>` 证据的 CRITICAL、无门禁缺口、无语义冲突；判据 gate-rubric §五/§六，评估器不做 gate、本 skill 自行计算 allowed）
- 证据：static 1 项产出（shell-syntax rc=0，载体 Job 收证回传）+ unit / systest / e2e 计划显式豁免（not_needed）无层证据义务
- 需要你处理 / 异常：3 条记账级 finding（引擎分支锚滞后 / 指纹漂移实证 / 存量 C 表红），均已带去向，无阻断项

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes` / `worktree_merge_check --completeness-only`：8/8 done（phantom 仅分支名同名条目，只记不阻断，F-78 口径） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 全 ok、`iteration_binding` ok（carried = declared 单 change）；语义复核：R-1~R-4 与 change 工件一一对应 |
| 形态声明 / 复核结果 | 未声明 | 引擎 `pure_doc`：declared=null / review=not_declared / violations=[]——本迭代触 skills/ 程序面，不适用纯文档豁免（规范 :153） |
| 本地镜像同步 | 已同步 | 本轮改动命中 skills/ → `local_copy_sync.py` mirrored 2（契约 + 守卫），副本随源入库 |
| 环境快照 | 101（解析自 .dsh/machines/active） | 解析时间 2026-11-23 20:50；HOST=192.168.56.101（101.env） |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning.items=[]`、exempted=[]；本轮 diff 无机器名硬编码（advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | commit `ff64ae66`（14 件：源 4 + 规划 6 + 迭代四件套 4） |
| 2. 同步主干 | 执行 | `git merge master` Already up to date（分支基于 ab5ff933 = master HEAD，领先 1 落后 0） |
| 3. 冲突解决 | 不适用 | 合并无冲突（无重叠改动） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；机械面 `openspec doctor` ok + 语义对照 proposal 四项；明细落 consistency-report.md |
| 5. 推送 | 执行 | `push -u origin` rc=0（新分支 origin/feature/skill-contract-alignment；先推后拉使目标机可 fetch） |
| 6. 检出 | 执行 | 目标机 101：base clone fetch（新分支可达）→ `git worktree add ~/.andops/worktrees/andops/feature/skill-contract-alignment` @`7862fa62`；ensure-ready `check --env test --json` overall=pass |
| 7. 单元测试 | 不适用 | 计划表态 unit=not_needed（守卫 docstring 零行为改动，既有 I6a-I6d 断言即回归面）；表态豁免无证据义务（verify-standards §三 第 6 门三态消费） |
| 8. 构建/部署 | 不适用 | andops 零工作负载（deploy 空镜像清单，project.yaml 无运行时产物声明）——无 build / up 对象 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 systest / e2e = not_needed（零服务行为与部署面变化） |
| 10. 证据 | 执行 | 入口 `test --layer static`：Job `andops-static-shell-syntax-1795438953` rc=0（指纹 f3efc54）→ 收证回传 latest/checks + runs/ 2 件（§7.1 闭集）；报告件：verify-report / consistency-report / checker-evidence |
| 11. 提交并推送 | 执行 | 证据产物随本轮最终提交推送（见尾部提交记录） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 6 前置 | 引擎要求迭代 README `**分支**` 页脚确认身份（norms AGENTS-docs.md §1.8 已声明该行删除、不再作为身份锚） | 引擎-规范口径分叉：补分支行迁就引擎解析（信息行，不作锚）；finding 已带去向（见实施发现 1） |
| 步骤 10 证据 | 首轮引擎 expected 指纹 49738b0 与证据 f3efc54 不符——补分支行使树指纹漂移（dev-notes/ 计入指纹） | AGENTS-test.md §3.2「被测代码改任一字即失效，证据须重跑」：以终树重取（载体重跑 static），终指纹 f3efc54 对齐 |
| 门 §9 | `check_lifecycle_object_list` 全仓 26 处红全部位于存量迭代 2026.11.22-docs-restructure（lifetime / next_action 旧口径），本迭代 C 表 0 处 | 历史冻结不回改（AGENTS-docs.md §1.8 互引失效注记口径）；finding 已带去向（见实施发现 3） |
| 报告体例 | 本迭代另有 verify-report.md（F-145 四条对照表）与 checker-evidence.txt，非模板体例 | 属 change 任务 3.1 / 3.2 的验证产物（change 工件约定落点），非准出主报告；主报告 = 本文件（过 check_report_schema） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.23-skill-contract-alignment | 全覆盖：R-1/R-3 → D1/D2（纯指针化 + 列改名）→ 通过标准 grep 断言（R-1 判据正文零残留 / R-3 表头改名）；R-2 → D3（`:79` 模板改锚）→ 守卫 grep + I6a-I6d 全绿；R-4 → D4/D5（并入验证 + 无顺序依赖）→ 四行对照表 + 四 checker rc=0 | 对齐 | 三层 not_needed 的层义务由 checker / grep 断言面承接（test-plan 通过标准即确定性面），R 项无遗漏、决策无悬空、通过标准可机械判 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.23-skill-contract-alignment | norm | and-norm-audit | 不适用（norms 面零改动，无审计对象）；机械基线 `check_norms.py .` rc=0（checker-evidence.txt） | 本报告 |

> 路由说明：页脚 `**内容面**：norm`（closeout-orchestration §三 → and-norm-audit）；本轮 diff 实际触碰面为 skill 随包契约与守卫 docstring（norms/ 目录零改动），and-norm-audit 的对象集（AGENTS-*.md 规范体系）无本轮变更对象 → 记「不适用（无目标对象）」并以确定性基线留痕，非跳过执行。

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 新 F | F | 引擎 `worktree_merge_check` 仍按已废止的迭代 README `**分支**` 页脚解析迭代身份（norms AGENTS-docs.md §1.8「已删除、不再作为身份锚」），缺该行即 iteration_status=mismatch 且 test-plan 读不到 | 拟立 `fix-merge-check-branch-anchor`（交 master 侧登记；本轮临时口径 = 迭代 README 保留信息行迁就引擎） |
| F-93 / F-79 | F | 指纹锚定实证：迭代 README 一行变更使证据指纹漂移（49738b0 → f3efc54）触发证据重取——dev-notes/ 计入指纹的自指面再添一例 | 更新既有行（承接 `converge-fingerprint-exclude-face`，A 组在途 change 的佐证证据） |
| 新 F | F | `check_lifecycle_object_list` 对存量迭代 2026.11.22-docs-restructure 报 26 处红（lifetime / next_action 旧口径），每轮准出/准入全仓扫描必现 | 交 master 侧裁决：存量 C 表修复专项 or 检查器加存量豁免口径（拟立 `remediate-legacy-lifecycle-rows`） |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | — |
| systest | — | — | — | — |
| static | — | — | — | — |
| e2e | — | — | — | — |

> 本轮仅 static 一项产出（shell-syntax.json 无 timing 计量字段，存量口径记「—」）；三层计划豁免无耗时数据。

**最后更新**：2026-11-23
**版本**：0.1
