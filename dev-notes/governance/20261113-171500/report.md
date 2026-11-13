# 集成收口报告 20261113-171500

- 时间：2026-11-13 17:15:00
- 应用：andops
- 执行入口：M
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md 2.9

## 要点（先看这里）

- 本轮合并：1 个分支（fix-contract-test-ns-leak）；未合并：0
- 归档：1 个 change（2026-11-13-fix-contract-test-ns-leak）；收口提交 / 发布：已提交、已推送
- 需要你处理 / 异常：无阻塞；集成验证全绿（master 树指纹 cae4ea24：unit 416/416 + cli + systest + static + e2e 全 pass，契约套件直跑 pass=192 fail=0 且 contract ns 计数差=0）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/fix-contract-test-ns-leak | 2026.11.13-fix-contract-test-ns-leak | fix-contract-test-ns-leak | unit+systest+e2e 全 needed | R=ok / D=ok / T=ok / 互引=ok | 过（过程两轮：首轮证据随 master 推进 40 commits 失效被拒 → 同步主干 44321a63 + 合并树重验后过） | 已合并(--no-ff, 874c6c0c, 形态 ok) | 成功 |

- 门禁机械值来源 `worktree_merge_check.py`（qualify 侧 2026-11-13 16:52 输出 allowed=True 零 reasons；admit 时刻同参数复跑一致）；第一轮被拒原因（证据指纹 9aeac984 ≠ ef6579b）见 qualify-report 偏差记账——属门禁 by design 行为，非门禁缺陷。
- 分支绑定（branch_binding）：分支 ↔ 迭代 ↔ change 三点一致，无堆叠分支。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-fix-contract-test-ns-leak | 全覆盖 | 对齐 | R-1 → D2/D3/D5 → e2e 通过标准（合并树契约套件 pass=192 fail=0 且 ns 计数差=0，准入时刻复判成立；master 重构后 (6d) 场景存续、修复行落位正确）；R-2 → D1 → unit 通过标准（check_norms 合并树 errors=0 warnings=0） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fix-contract-test-ns-leak | 过(unit+systest+e2e needed) | 已归档（archive/2026-11-13-fix-contract-test-ns-leak） | 不适用（skip_specs，工作台不设 specs，AGENTS.md §六.9） | 是 |

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `merge: fix-contract-test-ns-leak（契约测试 ns 泄漏根因修复 + 测试现场恢复义务 §4.5）`（874c6c0c）+ `docs(admit): … 归档（2026-11-13）+ 任务 4.2 回填`（b61fbebd） | 成功（f0647ebc..b61fbebd → origin/master） | T1 结构提交：归档产物随此提交入库 |
| M | `docs(admit): 集成验证证据与收口报告 20261113-171500` | 成功 | T2 报告 + 分层证据（governance/165742…171500）随此提交入库 |

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 101 机器 worktree（master @ b61fbeb）；check --json overall=pass；build 零清单幂等成功；up 幂等 |
| unit | 已执行 | unit/andops 416/416 pass、unit/cli pass（async 句柄 cae4ea24，wait rc=0 + collect 完成） |
| integration（系统内） | 已执行 | systest/andops pass（async，collect 完成） |
| e2e | 已执行 | e2e pass（含 entry-contract 反向全量调用）；契约套件直跑 pass=192 fail=0 skip=0，contract ns 计数差=0（32→32）；static/shell-syntax rc=0 |

- 集成验证证据：governance/165742（unit/andops）、165803（static）、165850（unit? collect 分目录）、165924（unit/cli）、165929（systest）、165933/170307（e2e）、171500（契约套件直跑 log——`*.log` 受 .gitignore 约束不入库，判定事实固化于本报告与 qualify-report）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | — |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-fix-contract-test-ns-leak | mixed（norm 面） | and-norm-audit（聚焦 diff 审计） | 八维度全通过、无 finding；机械面 check_norms errors=0 warnings=0 | dev-notes/feature/2026.11.13-fix-contract-test-ns-leak/test-reports/qualify-report.md「内容面审计」节 |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止点） | 生命周期回收一处记账：目标机 feature worktree 含验证期未跟踪产物 → 按「先归档后清理」scoped 清理后移除（[禁止] --force 未被触发）；ns recycle 命中幂等重入「已不存在」（e2e 管线已回收） |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
