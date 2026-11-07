# 验证报告 fix-deploy-wait-predicate

- 时间：2026-11-07 21:30:00
- 分支：feature/fix-deploy-wait-predicate
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md v2.4（2026-11-05）
- 代码指纹：212bb15811b165307931ab5d4701431f07ded5818b6247ac0c3c88f8a78de1c3

## 要点（先看这里）

- 本轮验证：**全绿通过**——unit 双面（andops 266/266、cli 98 pass/2 SKIP 执行条件缺失）、e2e 全动词演练 + 契约套件真机 49/0/0、static shell-syntax rc=0；三方案补课（9e95e46）后门禁四项全 ok；一致性核对 CRITICAL=0
- 证据：2 层产出 + 1 静态检查——`latest/unit/andops`、`latest/unit/cli`、`latest/e2e/`、`latest/checks/shell-syntax.json`（systest 计划表态豁免）；代码指纹三面一致（212bb158…）
- 需要你处理 / 异常：无——新等待谓词真机全程生效（unit/e2e/static 三轮 Job 等待日志均为「轮询 conditions，任一终态即返回」措辞），零偏差零 CRITICAL

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_merge_check.py --completeness-only`：total=5 / done=5 / incomplete=0，全部任务完成 |
| 三方案齐备 | R=ok / P=ok / T=ok / 互引=ok | 补课提交 9e95e46 后 `docs_triad` 复跑四项全 ok（requirements R-1..R-5、proposals 含迭代名与 D1-D5 映射、test-plans 场景矩阵 R 项引用列）；补课前机械判定（缺 2 腿 + hollow + cross_refs broken）已留痕于本轮过程记录，补课先于一切取证落盘并提交（指纹纪律，`FINGERPRINT_EXCLUDES` 不含三方案目录） |
| 本地镜像同步 | 不适用(本轮未改 skills/) | `git diff master --name-only` 命中 skills/ 计数 = 0，无装配副本同步义务 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 补课提交 9e95e46 后工作树干净，无新增改动可固化 |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → Already up to date（分支基点 = master 6dc0402，master 无新提交可合） |
| 3. 冲突解决 | 不适用 | merge up-to-date，无冲突面 |
| 4. 一致性核对 | 执行 | openspec-verify-change 只读核对：CRITICAL=0 / WARNING=0 / SUGGESTION=0，spec 依赖三检查 Not applicable（specs 显式 skipped），D1-D5 全遵循；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `git push -u origin feature/fix-deploy-wait-predicate` → new branch 建立并设 tracking（gitee） |
| 6. 检出 | 执行 | 115：base clone fetch（new branch）→ 无同名 worktree → `git worktree add ~/.andops/worktrees/andops/feature/fix-deploy-wait-predicate feature/fix-deploy-wait-predicate`（无 --force），HEAD=9e95e46 与本地一致、status 干净 |
| 7. 单元测试 | 执行 | unit/andops pass + unit/cli pass（目标机 115 经入口真机跑，Job 走新等待谓词）；证据 `latest/unit/andops`、`latest/unit/cli` |
| 8. 构建/部署 | 执行 | build 幂等成功（零工作负载零镜像产出）；up 幂等确保 ns `andops-feature-fix-deploy-wait-predicate`；warm 记不适用（入口未暴露该抓手） |
| 9. 系统内 / 端到端 | 执行 | systest 豁免（计划表态 not_needed，理由非空：载体面不触 deploy/ 域）；e2e pass——全动词演练（build→up→check→smoke→recycle×2）+ entry-contract 宿主侧契约校验 rc=0；契约套件真机单独留痕 `pass=49 fail=0 skip=0`（真机段 (1)(2)(3)(5r)(6) 13 断言全执行，对比本机离线 36/0/5） |
| 10. 证据 | 执行 | 落点（目标机产生、已取回本地）：`latest/unit/andops`（266/266/0/0/0）、`latest/unit/cli`（98 pass/2 SKIP/0，SKIP=执行条件缺失）、`latest/e2e/`（status=pass）、`latest/checks/shell-syntax.json`（rc=0）+ `runs/` 三轮（unit/e2e/checks，目录指纹段 212bb15 与代码指纹一致）；e2e 内嵌契约执行证据形态 = rc 裁决（deploy.sh:701 输出丢弃仅 rc 判定），真机明文计数由单独留痕补足 |
| 11. 提交并推送 | 执行 | 验证产物提交 2ea5bcf（18 files：双报告 + latest/ + runs/ 三轮）已推 origin（9e95e46..2ea5bcf）；本行留痕随收尾提交追加（报告自指） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 前置门禁 | 三方案缺 requirements / proposals，test-plans hollow，互引断裂 | fail-closed 机械门禁阻断 → 补课路径执行（三方案薄文档先于取证落盘并提交 9e95e46），复跑全 ok 后放行 |

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| fix-deploy-wait-predicate | 全覆盖 | 对齐 | R-1→D1→unit 场景 (7-a/b/c) 断言（终态早返回 / 空条件继续等待 / 轮询出口形态）+ e2e 真机复验；R-2→D2→(7-a) stderr `reason=` 断言；R-3→D3→(7-c) 短预算注入超时兜底断言；R-4→D4→契约场景组自身 + (5) 矩阵 24 断言回归锁；R-5→D5→划账注记随 apply 提交落库（提交 25179ec，流程项不经测试层，承接证据=承接表追加记录）。needed 层 = unit（andops+cli）+ e2e，systest 计划表态 not_needed 且理由非空（载体面不触 deploy/ 域） |

## 图例

- 短把手：fix-deploy-wait-predicate = 当前分支承载的 change 名（与 `dev-notes/test-reports/fix-deploy-wait-predicate/` 同名）。
