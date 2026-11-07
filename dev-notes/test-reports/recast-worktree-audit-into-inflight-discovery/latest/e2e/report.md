# e2e 层测试证据 recast-worktree-audit-into-inflight-discovery / 整个项目

- 时间：2026-11-07T12:45:58+08:00
- 层：e2e
- 被测单位：整个项目（端到端恒项目一份，义务清单见 `deploy/project.yaml` 的 `test_units`）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：`99d786a3`
- 标准版本：verify-standards.md（feature 侧随包标准，指纹时点 2026-11-07）

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | — |
| 通过 | — |
| 失败 | — |
| 错误 | — |
| 跳过 | — |
| 未执行 | — |
| 结论 | pass |

> 端到端证据按 `AGENTS-test.md` §3.2 不采集计数桶（`counts` 全 `null`），判定以场景与实测输出为准；判定载体 = 真实现场只读试运行报告 `dev-notes/analysis/20261107-worktree-audit-inflight-trial.md`（落盘于指纹采集之前）。

## 场景与实测（判据 = 测试计划 e2e 通过标准）

| 场景 | 结果 | 证据 |
|------|------|------|
| 五层流水线真实现场全量：L0 采集 → L1 排除 → L2 核销与镜像 → L2.5 证据预消化 → L3 在途看板 | 通过 | 试运行报告「数据来源记因」节：`project_id_source=resolved` / `session_source=api` / `changes_source=cli`；会话面 32 条、注册记录 18 条、6 站点全量入盘 |
| 载体三分现形（[A] / [B] / [C]） | 通过 | 试运行报告 §五：[A] 本 change（master 站点承载，登记与实施同站，站点行在途表达核对通过）+ 3 个 feature 现场；[B] 无自然实例，分支挂点现场命中 ×4，branch_tasks 三态由 1.2 单元 fixture 兜底；[C] registry 挂点活体命中（本 change `registered-uncommitted` 新生 stale 0），载体级 C 机械覆盖归 1.1 fixture |
| 看板读数与人工对账一致，每行字段有证据指针 | 通过 | 头条「1 个在途 change（已完成待落地 0 / 实施中 1 / 探讨中 0），E 对账 16 条，待人工确认 0 条」；唯一在途行 11/13 与 `openspec instructions apply` 进度（勾选时点 11/13）一致；E 16 = E1×1 + E2×1 + E3×12 + E4×2 逐行机械判据 + 指针齐备 |
| 「零在途」可空头条语义 | 通过 | 本轮非空场景头条单一句法成立；零在途场景以正式轮回放对照（2026-11-06 master 侧 active changes=0，按 v0.4 §七直书「零在途」） |
| L2.5 收敛：待人工确认区仅剩真未知或空，残影 / 过期副本类均附定谳证据 | 通过 | 试运行报告 §三/§四：81 处 feature 现场 mismatch 全部分类定谳（冲突标记 20 / 过期副本 56 / 死路径残影 5 / 真未知 0），待人工确认区 = 空；正式轮 ①②（quiet-knight 61 处不等 / add-host 卡死合并）同址对照——由「整包上送 2 条」收敛为「0 条」，且与正式轮人工定谳（4 个死路径残影 / 合并完成与否不改变落后事实）逐点一致 |
| 活跃三挂点现场命中（per-site / per-branch / per-change） | 通过 | 试运行报告 §五：session 源 ×3、branch 源 ×2、分支挂点 ×4、change 挂点 `registered-uncommitted` ×1 |

## 关键风险

- 无（试运行全程只读：未执行 `git fetch`，对被盘对象零写操作）
