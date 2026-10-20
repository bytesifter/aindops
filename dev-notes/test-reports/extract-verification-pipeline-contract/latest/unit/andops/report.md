# 单元测试证据 extract-verification-pipeline-contract / andops

- 时间：2026-10-19 23:41:00 ~ 23:41:54
- 层：unit
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位）
- 分支：feature/extract-verification-pipeline-contract
- 档位（profile）：delivery
- 代码指纹：d71fee5905bd
- 标准版本：verify-standards 1.9

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 101 |
| 通过 | 101 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮：首轮（本 feature 无上一轮 unit 证据）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 101 passed / 0 failed；含新增 `test_check_verification_pipeline.py` |
| `check_verification_pipeline.py` | 通过 | 契约结构 / 步骤覆盖 / 旧顺序句 / 档位 / 引用基准 0 违规 |
| `check_norms.py . --format text` | 通过 | errors=0 / warnings=0 |
| 其余 8 项静态检查 | 通过 | base / declaration / action / loose / ns / residue / self-ref / copy-sync 均 0 |

## 附加检查（静态属性，不计入上表计数）

按 `norms/AGENTS-test.md` §一，判定「不运行程序即可确定」的静态属性不作测试断言，故不计入 `summary.json` 的计数桶，仅记录事实：

| 检查 | 结果 | 备注 |
|------|------|------|
| 规范一致性 | 通过 | `check_norms` 0/0 |
| 声明面 / 默认值 / ns 归一 | 通过 | 3 项均 0 |
| skill 残留 / 自引用 / 副本同步 | 通过 | 3 项均 0 |
| 三轴复核 | 通过 | 见 `../../pipeline-review.md` |
| change↔代码一致性核对 | 通过 | 可复核 CRITICAL 数 0；见 `../../consistency-report.md` |

## 关键风险

- **环境层不适用**：`.opencode/andops.yaml` 声明 `env: skip`；本仓无部署域与运行时产物，故只产出 unit 证据；测试计划已声明环境层不需要。
- **旧顺序断言为短语式**：检查器锁定当前旧句；语义兜底由 `pipeline-review.md` 的步骤顺序人工复核承担。
- **证据定义副本仍在**（2N+1 / `summary.json` 字段 / 模板与门禁第二份定义）：按本 change 的 Non-Goals 另立 change。

**最后更新**：2026-10-19
**版本**：1.0
