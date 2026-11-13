# 验证报告 fix-integration-evidence-integrity

- 时间：2026-11-13 21:58:00
- 分支：feature/fix-integration-evidence-integrity
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.7（verify-standards.md）
- 代码指纹：dc0536f62429ae1644b74519245c4af2411f86503434c49e00b9ecf1d7f5ca90

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；机械门禁 allowed=true（reasons 空）。
- 证据：3 层 + 1 检查产出（unit 2 单位、systest 1、e2e 1、checks/shell-syntax 1），全部同指纹 dc0536f6。
- 需要你处理 / 异常：无。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `--completeness-only` verdict=complete（8/8 任务，机器判定留痕） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok（互引初判 broken，补 R-<n> 引用后复判 ok，判据 AGENTS-docs.md §1.8） |
| 形态声明 / 复核结果 | 未声明 | 引擎 pure_doc: declared=null / review=not_declared——本轮触及 norms/skills/deploy 非纯文档，从严照旧 |
| 本地镜像同步 | 已同步 | 本轮改 `skills/`（checker/测试/skill 契约）→ `local_copy_sync.py` mirrored 3（verify-standards §二） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 12136eea（实现）+ b510faf8（三件套补课）；change 8/8 complete |
| 2. 同步主干 | 执行 | merge master → Already up to date（分支基于 230dc6e0） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；明细落 `consistency-report.md`（openspec-verify-change 能力，skip_specs 使 spec 维度不适用） |
| 5. 推送 | 执行 | push -u origin feature/fix-integration-evidence-integrity → origin 新建分支 |
| 6. 检出 | 执行 | 101：base repo fetch + `worktree add ~/.andops/worktrees/andops/feature/fix-integration-evidence-integrity`（b510faf8） |
| 7. 单元测试 | 执行 | ensure-ready check rc=0（就绪）；unit/andops pass、unit/cli pass（async + wait + collect，先于构建） |
| 8. 构建/部署 | 执行 | build 幂等成功（零镜像清单）；up 幂等确保 ns andops-feature-fix-integration-evidence-integrity |
| 9. 系统内 / 端到端 | 执行 | systest/andops pass（28 套件）；e2e 全动词演练 rc=0（含宿主侧契约校验，集群段全量） |
| 10. 证据 | 执行 | 分层证据 + checks 证据落迭代 `test-reports/latest/**`（目标机产出，回传入库）；static 补跑消除 shell-syntax stale |
| 11. 提交并推送 | 执行 | 验证产物（证据 + 报告 + 审计 + 核对）提交后推送 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | timing.terminal_elapsed=null（字段可选，本轮收集方未取得终态时间戳，不阻断） |
| systest | — | 240 | — | parallelism.suite_max_elapsed=12s（远低于目标，无调参建议）；terminal_elapsed=null |
| static | — | — | — | — |
| e2e | — | — | — | — |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 10（首跑） | checks/shell-syntax 判 stale——声明的 static 检查证据尚未产出（扫描面命中 rebind 回落批次旧指纹件） | AGENTS-test.md §4.4「声明的检查无证据 → 视同未执行，重跑即愈」——经入口 static 层补跑收证即愈，非阻断 |
| 步骤 8 | build/up 以同步形态完成（零工作负载幂等，秒级） | verify-standards §三「长动作」义务针对分钟级动作；契约 (2) 先例为同步形态，零负载无等待内容 |

## 内容面审计

| 命中面 | 审计 | 结论 | 报告 |
|--------|------|------|------|
| norm | and-norm-audit（聚焦口径：修订面 + 直接交叉引用面；确定性 check_norms errors 0） | 八维度全通过，0 确证问题 | `norm-audit.md` |
| code | 无审计 skill 路由（F-14 待修）——pytest 391 + 契约 175 确定性覆盖 | 全绿 | 守卫留痕 `guards/` |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-fix-integration-evidence-integrity | 全覆盖 | 对齐 | R-1 → D1 → unit 通过标准（指纹三态断言）；R-2 → D2/D3 → systest 通过标准（契约 (14) 组 + §九义务）；R-3 → D1/D2 → unit 回归断言；e2e needed 覆盖入口全动词面 |

## and-feature-assess 评估片段

- 机械 findings：空（assess.py，delivery，ref=HEAD）
- 语义判据（gate-rubric §三）：triad_chain=pass / evidence_shape=pass（collect 派生、同指纹）/ task_judgment=pass（8/8 带验证）/ content_face=pass（norm 审计 0 确证）/ waiver=pass（无 not_needed）
- **recommended_disposition：allow**（本 skill 自行计算 allowed=true 并留痕；评估器不做 gate）

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|------|------|
| 迭代解析仍依赖 README 页脚 `**分支**` 兼容注记（声明制未落执行面，本轮按惯例补行） | 既有台账 F-02（align-entry-iteration-parse 拟立），不新增 |
| timing.terminal_elapsed 本轮两份证据为 null（收集方未取得终态时间戳） | 暂缓(下次证据体例调整时复核 timing 捕获链) |
