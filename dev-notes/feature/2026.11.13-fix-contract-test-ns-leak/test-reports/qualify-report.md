# 验证报告 fix-contract-test-ns-leak

- 时间：2026-11-13 16:52:00（第二轮重验定稿）
- 分支：feature/fix-contract-test-ns-leak
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.7
- 代码指纹：ca71f3128ec97b7ade5b0011b40dcb40639b867ee9edf40fe5802d62d6f649b7（合并树；第一轮为 9aeac984）

## 要点（先看这里）

- 本轮验证：两轮全绿——第一轮（分支树 9aeac984）11 步全执行；第二轮（合并 master 后合并树 ca71f312）全量重验全绿；R-1 核心判据（契约套件真机执行后 contract ns 计数差=0）累计四轮复现成立。
- 证据：合并树 3 层 + static 全部产出（unit 2 单位、systest 1、e2e 1、checks 1）+ 契约套件直跑留档 pass=192 fail=0；全部携带当前指纹 ca71f312。
- 需要你处理 / 异常：无阻塞；第一轮至第二轮之间 master 推进 40 commits（含 add-test-parallelism 重构入口与契约套件）导致首轮证据失效，已按「同步主干 → 合并树重验」补课（见偏差记账）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判放行) | 9/10 完成，余 4.2 admit 即本轮收口动作本身（用户定向）；判据 verify-standards §二 交人判，留痕于此 |
| 迭代解析 / 三件套齐备 | R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok（两轮输出一致）；语义链覆盖见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 | 引擎 pure_doc review=not_declared；本轮 diff 含代码，非纯文档 |
| 本地镜像同步 | 不适用(本轮未改 skills/) | `git diff master --name-only` 未命中 skills/（合并后复核仍成立） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 3841d944（提案）→ e68a6b1b/35824767/7c2e8313（规范+实现）→ b82d58e（三件套）→ e958423（页脚） |
| 2. 同步主干 | 执行 | 第一轮：origin/master=58303c1c=分支基点；第二轮：master 推进 40 commits（f0647ebc），merge 进分支 44321a63（merge-tree 预测零冲突，实合并零冲突） |
| 3. 冲突解决 | 不适用 | 两轮均无冲突（master 重构与本地改动 hunks 正交，git 三方合并自动落位） |
| 4. 一致性核对 | 执行 | CRITICAL=0；明细落 `test-reports/consistency-report.md`（合并树复核对齐 D3 结论） |
| 5. 推送 | 执行 | origin/feature/fix-contract-test-ns-leak（gitee，两轮均推） |
| 6. 检出 | 执行 | 101 机器 worktree /root/.andops/worktrees/andops/feature/fix-contract-test-ns-leak @ 44321a6（dirty=no） |
| 7. 单元测试 | 执行 | 第二轮按入口异步形态：`test --async` 提交 unit/andops + unit/cli（句柄 ca71f312）→ wait rc=0 → collect 完成 |
| 8. 构建/部署 | 执行 | build 零清单幂等成功；up 建 ns andops-feature-fix-contract-test-ns-leak；check --json overall=pass（第一轮实测） |
| 9. 系统内 / 端到端 | 执行 | systest async pass；e2e 同步 pass（含 entry-contract 反向全量调用）；契约套件直跑 pass=192 fail=0 skip=0 |
| 10. 证据 | 执行 | 迭代 test-reports/latest/{unit×2, systest, e2e, checks} + entry-contract-direct.log；指纹 ca71f312 全一致 |
| 11. 提交并推送 | 执行 | 证据 + 本报告 + 一致性核对报告随本轮提交推送 |

## 偏差记账

| 位置 | 偏差 | 判据 |
|------|------|------|
| 步骤 7/9（首轮） | unit/systest/e2e 首轮调用被「迭代 README 页脚缺失」阻断——页脚未按解析器行首锚定 `**分支**` 全 ref 书写 | verify-standards §三 迭代解析失败=阻断；修正页脚（e958423）后重跑全绿，属补课重跑非降级 |
| 第二轮前置 | 首轮证据（指纹 9aeac984）在 master 推进 40 commits 后失效——合并门禁以「证据缺失 ef6579b / 指纹不一致」拒绝合并（by design：证据须与被测树一致，AGENTS-test §3.2） | AGENTS-deploy §四 L184（分支内容=最新 master+本轮改动）+ verify-standards §三；处置=同步主干（44321a63）+ 合并树全量重验 |
| 步骤 7/9（首轮） | 入口（首轮基点 master 58303c1c）未暴露 `--async` 动词形态，长动作按同步执行 | AGENTS-deploy §三 动词面=入口实现权威；第二轮 master 已并入 async 动词族（add-test-parallelism），重验已按异步形态执行，偏差消除 |
| 步骤 9 | 契约套件直跑累计四轮：pass=155 fail=0（分支树 ×2）、pass=192 fail=0（合并树 ×1 + e2e 内反向调用 ×1）；每轮 ns 计数差=0 | R-1 判据（test-plan.md 通过标准）持续达成；192 为 master 重构新增桩场景所致增长 |
| ns 计数 | 契约 ns 基线在验证窗口内波动（29→33→32）：他方会话以旧版入口持续产新 ns，e2e 管线 recycle 兜底回收部分残留 | design D4 事实前提延续；存量清扫在合入 master 后执行（Workflow follow-up） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-fix-contract-test-ns-leak | 全覆盖 | 对齐 | R-1 → D2/D3/D5 → e2e 通过标准（套件 pass 且 ns 计数差=0，合并树实测达成，且 master 重构后 (6d) 场景仍存续、修复行 L1036 落位正确）；R-2 → D1 → unit 通过标准（check_norms rc=0，合并树复跑 errors=0 warnings=0）；systest 为项目既有义务随轮执行 |

## 内容面审计（norm 面 · and-norm-audit 聚焦审计）

- 范围：本迭代 norm 面 diff = `norms/AGENTS-test.md` 新增 §4.5 + 元数据 2.12→2.13（合并树复检：与 master 侧新增内容无冲突共存）。
- 机械面：`check_norms.py --skip-skill-checks <仓根>` 合并树复跑 errors=0 warnings=0。
- 语义面（八维度，聚焦 diff）：①归属与加载=通过 ②交叉引用=通过（义务本地完整+机制导航注记）③边界与重复=通过（回收机制唯一权威仍在 deploy §八）④内部一致性=通过 ⑤可执行性=通过 ⑥元数据=通过 ⑦语言政策=通过 ⑧时效性=通过。
- 结论：八维度全通过，无 finding。

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|------|------|
| 契约测试的静态检查 Job 挂载对无机器 worktree 的假分支回落到 feature worktree（master 重构后 (6d) 场景存续，行为不变） | 暂缓（复议触发点：契约测试需要检查自身分支内容时）；已记 design Open Questions |
| deploy.sh 迭代页脚解析仅认行首锚定 `**分支**`，首版页脚（列表项式）误写即阻断 | 暂缓（复议触发点：再现第二处页脚格式误写时，评估解析器容错或模板示例化） |

## 图例

- 短把手：<迭代> = 2026.11.13-fix-contract-test-ns-leak（`dev-notes/feature/2026.11.13-fix-contract-test-ns-leak/`）；<change> = fix-contract-test-ns-leak。
