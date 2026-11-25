# 验证报告 —— norm-tier-and-authority

- 分支：feature/norm-tier-and-authority
- 批次：2026.11.25
- entry_fingerprint：branch=`feature/norm-tier-and-authority`；worktree=`D:\code\andops\.agents\worktrees\norm-tier-and-authority`；host=`dsh`；session=`session-f0da43df-3106-481b-a5c6-9e1b7e1516bf`
- 代码指纹：`b66579695bd11d3e1f3159d490465ac7da0d69ffb953dd2d92b30ad3c7ad58fc`（scheme `aeba16f6acd1`）

## 要点（先看这里）

- 本轮验证：全链绿——门禁 `allowed=true`，三层证据齐 + 静态检查通过，无阻塞。
- 证据：unit 2 单位（andops 723 / cli 118 用例，均 pass）、systest 29 pass、e2e 1 pass；`latest/checks/shell-syntax.json` pass。
- 需要你处理 / 异常：unit 首轮 16 失败（checker / fixture 未适配 norms 分层布局）已修复重跑；旧 `runs/` 保留为审计记录。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判放行) | `align-norm-tiers` 24/26：6.3 迭代三件套交准出、6.4 D-33 关闭交准入；其余 5 条 all_done。未完成项属跨阶段交接，非实施缺口 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 全 ok；语义结论见「三件套语义对齐结论」节 |
| 形态声明 / 复核结果 | 未声明 | 引擎 `pure_doc`：declared=null / review=not_declared / violations=[] |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`：`.dsh/skills` 首轮 120 件、末次 13 件 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | §九 机器声明面入参口径；解析时间 2026-11-25T22:22（HOST=192.168.56.101，k8s node Ready） |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning`：items=[] / exempted_changes=[]；advisory 非阻断 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `2a19acab`（实施）、`9670a7e0`/`8964a24d`（表态与页脚）、`73f6b901`（checker 适配） |
| 2. 同步主干 | 执行 | `3ac15651` merge master（D-38 / D-39 台账登记），master_ahead=0 |
| 3. 冲突解决 | 不适用 | 无冲突（台账为追加、规范路径互不相交） |
| 4. 一致性核对 | 执行 | 0 条带 `<file>:<lines>` 证据的 CRITICAL；明细落 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/norm-tier-and-authority` 已推送（`8964a24d..07e7dc41` 等） |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/norm-tier-and-authority`（branch `feature/norm-tier-and-authority`） |
| 7. 单元测试 | 执行 | unit/andops 723 pass；unit/cli 118 pass（首轮 16 失败已修复重跑） |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功；`up` 确保 ns `andops-feature-norm-tier-and-authority` |
| 9. 系统内 / 端到端 | 执行 | systest 29 pass；e2e 1 pass（build → up → check → smoke → recycle ×2 → 入口契约） |
| 10. 证据 | 执行 | `test-reports/latest/` 三层 + `checks/shell-syntax.json`；`runs/` 6 组已回传 |
| 11. 提交并推送 | 执行 | 证据与报告提交后推送（见收尾提交） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| unit/andops 首轮 | 723 用例 16 fail（checker / fixture 未适配 norms 分层布局） | verify-standards §七「层失败即停、修复后重跑」；修复 4 个 checker + 3 处 fixture 与模板引用后重跑 723 pass |
| e2e | 入口拒绝 `--async`（整项目一份语义） | closeout-orchestration §二 三件顺序；e2e 按入口语义同步执行，记「不适用（async）」 |
| 迭代 README | 补 `**分支**` 页脚锚 | `AGENTS-docs.md` §1.8 分支行已退役，但引擎 `resolve_iteration` 仍以页脚确认身份 → 记待登记张力（见实施发现） |
| bootstrap | 本轮改动命中门禁规则文件 | `gate-rubric.md` §五 / `evidence-contract.md` §二：双指纹留痕——分支口径 fp `b6657969`；master 口径 fp 待合并后由 admit 复核 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.25-norm-tier-and-authority | 全覆盖：R-1…R-11 ↔ D1–D9 ↔ 三层通过标准 | 对齐 | 每条 R 有可观察判据；test-plan 三层 needed 且通过标准逐层可判定；无缺口 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|------------|------|----------|
| 2026.11.25-norm-tier-and-authority | code | 不适用（无 audit 面） | 不适用（无 audit 面） | — |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 待登记 | F | 流程层正文迁 `norms/flow/` 后，跨机 / 无 AndOps 仓的目标项目无降级口径（核心层有 `snapshot-only`） | 拟立 `add-flow-layer-snapshot-fallback`；或并入 D-33 闭环 |
| 待登记 | F | `--force-norms` 同时覆盖 business 与 defaults 两组，CLI 未提示差异 | 拟立 `clarify-force-norms-scope` |
| 待登记 | F | 引擎仍以迭代 README `**分支**` 页脚作解析锚，与 `AGENTS-docs.md` §1.8「分支行退役」不一致 | 拟立 `decouple-iteration-identity-from-branch-anchor` |
| 待登记 | F | `check_verification_pipeline` 模板检测面要求「引用基准」行，新模板 / 迁移文档需同步补齐 | 拟立 `align-template-ref-footer` |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | — |
| systest | — | <deploy.stage_target_seconds> | — | — |
| static | — | — | — | — |
| e2e | — | — | — | — |

> 数据源：各层 `summary.json` 的 `timing` / `parallelism`；本轮证据未携带 `terminal_elapsed` 字段（记「—」，不阻断）。

## 版本记录

- 2026-11-25：初版（norm-tier-and-authority 准出；三层 needed、bootstrap 双指纹留痕、4 条待登记实施发现）
