# unit 测试证据 2026.11.08-fill-concept-doc-norm-gaps / andops

- 时间：2026-11-09 09:13:01
- 层：unit
- 被测单位：andops（义务清单见 `deploy/project.yaml` 的 `test_units`，`norms/AGENTS-test.md` §1.1）
- 分支：feature/fill-concept-doc-norm-gaps
- 档位（profile）：delivery
- 代码指纹：953b32f1c928
- 执行载体：shared-runner
- 标准版本：references/verify-standards.md v2.6

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | — |
| 通过 | — |
| 失败 | — |
| 错误 | — |
| 跳过 | —（无理由跳过 —） |
| 未执行 | — |
| 结论 | not_executed |
| 原因 | 目标机 115 不可达（ICMP 与 SSH 22 端口连接超时双确认，非瞬时抖动）；unit 经入口在目标机执行的前提不成立，按 verify-standards §五 G0 与 §七 记 not_executed（激活而未执行的事实记录，[禁止] 执行机本地兜底），交 admit 门禁裁决 |

## 用例数变化

- 相对上一轮：首轮（未执行，无用例数）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| （无用例执行） | 未执行 | G0 就绪门未过：目标机不可达，未产生 junit / Job 结果，无明细可列 |

## 关键风险

- unit 层为计划表态 `needed` 而未执行（承诺未兑现的事实记录），由 `and-feature-admit` 合并门禁裁决；本层通过标准（全量 pytest 退出码 0 + check_norms 0 错）在 apply 阶段已在本地全量满足并留痕，风险面收敛于「目标机侧执行缺失」。
- 目标机恢复可达后重跑即愈（重跑产生匹配指纹的新证据）。
