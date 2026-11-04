# 测试计划 align-language-norm-mechanisms

- 时间：2026-11-04
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/align-language-norm-mechanisms
- 档位（profile）：delivery

## 决策摘要

本 change 只改**规范的机制面**与门禁判定口径：`norms/AGENTS-test.md`（测试目录模型、§五 语言专项、新增 §4.4 静态检查）、`norms/AGENTS-code.md`（包管理器措辞、静态检查工具、版本接线）、`norms/AGENTS-deploy.md`（`static_checks` 声明 schema）、`norms/agents-defaults.yaml`（`layout.test`）、`norms/AGENTS-openspec.md`（目录示例），以及 `skills/_shared/worktree_merge_check.py` 的新增判定维度与 `deploy/` 侧的首个消费者。

风险集中在两处：**门禁新增 `per_check` 维度不能改变既有判定语义**（`per_layer` / `task_completeness` / `evidence_source` / `plan_source` 必须零改动），以及**声明面受限解析的 fail-closed 行为**（未知键、`unit` 引用不存在的单位、折叠标量）。两者都在单元层可穷举覆盖。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目无用户场景可承载：本变更不改任何应用运行时行为，部署入口的唯一可观测变化是 unit Job 新增 checks 产物（已由单元层覆盖），e2e 无独立可验证对象"
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | `pytest skills/_shared/tests` 全量通过，且新增 `-k static` 五类用例覆盖：① 合法声明 + 证据 `rc=0` → `per_check[name]=pass` 且 `allowed` 不变；② 声明了但证据缺失 → `not_executed` 且 `allowed=false`；③ 证据 `rc≠0` → `fail` 且 `allowed=false`；④ 声明键缺失 → 只进 `notes`、`allowed` 仍为 true；⑤ 畸形声明（未知键 / `unit` 引用不存在的单位 / 折叠标量）→ fail-closed 且报行号；既有用例零回归 |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | 共享引擎与体系守卫回归：`pytest skills/_shared/tests` 全量 rc=0、`check_norms.py .` errors=0 且 warnings 不增加、`check_skill_contracts.py` 退出 0、`skills/` 与 `.opencode/skills/` 副本 SHA256 全等 |
| 端到端 × 项目 | not_needed | 理由见表态段：零工作负载、无用户场景；部署入口变化已由单元层覆盖 |

## 覆盖取舍

- **门禁判定走「先红后绿」**：4.1 的用例必须在实现前先跑出失败，否则无法证明新维度真的由断言驱动，而不是被实现顺带满足。
- **D2（缺键不阻断）必须有反向用例**：只在声明之后才有牙齿，是本设计已知的弱点；反向用例（移除声明后 `allowed` 仍为 true、`notes` 出现「未声明静态检查」）把这条弱点锁成**显式行为**，而不是靠文档承诺。
- **畸形声明按 fail-closed 论处**：`unit` 引用不存在的单位属于声明面自相矛盾，与 `test_units` 的既有语义一致（解析失败 fail-closed），不接受「忽略该项」的宽容处理。
- **`e2e` 不验证**：零工作负载项目没有用户场景入口；为凑一份证据去跑一次无对象的端到端，只会产出一个「跑过了但什么也没验证」的绿。
- **静态检查不计入测试计数**：`check_*.py`、`bash -n`、`openspec validate` 判定的是「不运行程序即可判定的静态属性」，按 §一 的对象边界不得充当测试断言；本变更把这些记为「附加检查」，并在 §4.4 给它们一个正式的、独立于测试层的家。

**最后更新**：2026-11-04 ｜ **版本**：1.0
