# 验证报告 fix-contract-test-ns-leak

- 时间：2026-11-13 11:40:00
- 分支：feature/fix-contract-test-ns-leak
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.7
- 代码指纹：9aeac9846c4a71f7e20abcbd1db274fb7a91cf47a6e1d655a5ce4a43d4ac140e

## 要点（先看这里）

- 本轮验证：全链绿——11 步全执行、无阻塞；R-1 核心判据（契约套件真机一轮后 contract ns 计数差=0）两轮独立复现成立。
- 证据：3 层产出（unit 2 单位 368+ 用例全过、systest 1、e2e 1）+ static 检查证据 + 契约套件直跑留档（pass=155 fail=0）；全部携带当前指纹 9aeac984。
- 需要你处理 / 异常：无阻塞；2 条观察项入偏差记账（入口无 --async 动词形态、ns 计数 29→28 的他方兜底回收），1 条实施发现入去向清单。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判放行) | 5/10 未完成（3.x 验证与 4.x 收口）——本轮验证即 3.x 的执行载体（用户定向「启动 and-feature-qualify」），4.2 admit 为合并后动作；判据 verify-standards §二 交人判，判定留痕于此 |
| 迭代解析 / 三件套齐备 | R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok（worktree_merge_check.py 2026-11-13 输出）；语义链覆盖见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 | 引擎 pure_doc review=not_declared；本轮 diff 含代码，非纯文档，三件套义务照常执行 |
| 本地镜像同步 | 不适用(本轮未改 skills/) | `git diff master --name-only` 未命中 skills/ |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 3841d944（提案工件）→ e68a6b1b/35824767/7c2e8313（规范+实现+勾选）→ b82d58e（三件套）→ e958423（页脚修正） |
| 2. 同步主干 | 执行 | origin/master = 本地 master = 58303c1c = 分支基点；分支内容 = 最新 master + 本轮改动，无 merge 需要 |
| 3. 冲突解决 | 不适用 | 无冲突（基点即 master 尖端） |
| 4. 一致性核对 | 执行 | CRITICAL=0；明细落 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | origin/feature/fix-contract-test-ns-leak（gitee） |
| 6. 检出 | 执行 | 101 机器 worktree /root/.andops/worktrees/andops/feature/fix-contract-test-ns-leak @ e958423（dirty=no） |
| 7. 单元测试 | 执行 | unit/andops pass（368/368）、unit/cli pass（shared-runner，证据含指纹） |
| 8. 构建/部署 | 执行 | build 零清单幂等成功；up 建 ns andops-feature-fix-contract-test-ns-leak；check --json overall=pass |
| 9. 系统内 / 端到端 | 执行 | systest/andops pass；e2e pass（含 entry-contract 反向全量调用）；契约套件直跑 pass=155 fail=0 skip=0 |
| 10. 证据 | 执行 | 迭代 test-reports/latest/{unit/andops,unit/cli,systest/andops,e2e,checks} + entry-contract-direct.log；指纹 9aeac984 全一致 |
| 11. 提交并推送 | 执行 | 证据 + 本报告 + 一致性核对报告随本轮提交推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7/9（首轮） | unit/systest/e2e 首轮调用被「迭代 README 页脚缺失」阻断——页脚未按解析器行首锚定 `**分支**` 全 ref 书写 | verify-standards §三 迭代解析失败=阻断（fail-closed）；修正页脚（e958423）后重跑全绿，属补课重跑非降级 |
| 步骤 7/8/9 | 入口（master 版 deploy.sh）未暴露 `--async`/`wait`/`collect` 动词形态，长动作按同步动词执行 | AGENTS-deploy.md §三 动词面 = 入口实现权威；qualify「长动作一律异步」以入口暴露该形态为前提；本仓分层测试均为秒级 Job，同步等待无超时风险 |
| 步骤 9 | 契约套件直跑两轮均 pass=155 fail=0 且 ns 计数差=0（29→29、29→29） | R-1 判据（test-plan.md 通过标准）达成，两轮独立复现 |
| ns 计数 | e2e 管线后 contract ns 29→28（-1） | e2e 内 recycle 步骤兜底回收了 1 个他方会话早前残留的 contract ns；无新增，非本 change 缺陷，记观察项 |
| 步骤 9 | contract ns 基线在验证期间由 28→29（他方会话仍在以旧版入口产新 ns） | design D4 事实前提的延续；存量清扫在合入 master 后执行（Workflow follow-up） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-fix-contract-test-ns-leak | 全覆盖 | 对齐 | R-1 → D2/D3/D5 → e2e 通过标准（套件 pass 且 ns 计数差=0，实测达成）；R-2 → D1 → unit 通过标准（check_norms rc=0，实测达成）；systest 为项目既有义务随轮执行，无独立 R 项映射（计划已声明） |

## 内容面审计（norm 面 · and-norm-audit 聚焦审计）

- 范围：本迭代 norm 面 diff = `norms/AGENTS-test.md` 新增 §4.5 + 元数据 2.12→2.13。
- 机械面：`check_norms.py --skip-skill-checks <仓根>` errors=0 warnings=0（锚可解析 / 元数据 / 模态 / SHALL-MUST / 跨层承载清单均绿）。
- 语义面（八维度，聚焦 diff）：①归属与加载=通过（现场恢复属测试过程主题，落测试规范，路由表已覆盖）②交叉引用=通过（§三/§3.2/§八 目标存在、单向、义务本地完整表述+机制导航注记）③边界与重复=通过（回收机制唯一权威仍在 deploy §八，本条仅加测试侧义务主体与时机）④内部一致性=通过（与 §4.2/§4.3 无冲突）⑤可执行性=通过（两出口均可判定，「写明覆盖对象面」防豁免滥用）⑥元数据=通过 ⑦语言政策=通过 ⑧时效性=通过（`ttlSecondsAfterFinished` 为现行 k8s 机制）。
- 结论：八维度全通过，无 finding。

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|------|------|
| 契约测试的静态检查 Job 挂载对无机器 worktree 的假分支回落到 feature worktree（检查的不是契约分支自身内容） | 暂缓（复议触发点：契约测试需要检查自身分支内容时）；已记 design Open Questions |
| deploy.sh 迭代页脚解析仅认行首锚定 `**分支**`，本文档首版页脚（列表项式）误写即阻断 | 暂缓（复议触发点：再现第二处页脚格式误写时，评估解析器容错或模板示例化） |

## 图例

- 短把手：<迭代> = 2026.11.13-fix-contract-test-ns-leak（`dev-notes/feature/2026.11.13-fix-contract-test-ns-leak/`）；<change> = fix-contract-test-ns-leak。
