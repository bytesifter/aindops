# systest 层测试证据 recast-worktree-audit-into-inflight-discovery / andops

- 时间：2026-11-07T12:45:58+08:00
- 层：systest
- 被测单位：andops
- 分支：master
- 档位（profile）：delivery
- 代码指纹：`99d786a3`
- 执行载体：shared-runner
- 标准版本：verify-standards.md（feature 侧随包标准，指纹时点 2026-11-07）

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 240 |
| 通过 | 240 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |

- 计数口径：系统内回归 = `pytest skills/_shared/tests -q` 全量复跑（独立于 unit 轮的第二次运行，rc=0）；静态检查不计入计数桶，记入下方附加检查（对齐 `norms/AGENTS-test.md` §一「不运行程序即可判定的静态属性」）。

## 附加检查（静态，全部 exit=0 / 零命中）

| 检查器 | 结果 | 备注 |
|--------|------|------|
| `check_norms.py .` | errors=0 warnings=0 | 规范一致性（含 skill 侧三查） |
| `check_skill_contracts.py` | 0 处命中（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0） | 编排层只持指针不写死判据的 norms 边界守卫 |
| `check_skill_copy_sync.py` | 0 处不一致 | `skills/` 与 `.opencode/skills/` 副本一致（本 change 镜像 7 文件后复核） |
| `check_no_loose_defaults.py` | 0 处命中（扫 40 文件） | 默认常量散落守卫（14 天政策线等参数随包不入 defaults） |
| `check_verification_pipeline.py` | 0 处违规 | 验证流水线一致性 |
| `openspec validate recast-worktree-audit-into-inflight-discovery --strict` | valid（rc=0） | `skip_specs` 声明生效，零 delta 接受 |

## 用例数变化

- 相对同一「层 × 被测单位」上一份证据：首轮（本 change 首次 systest 证据）。240 = unit 同源套件复跑，构成见 unit/andops report 明细表（20 个测试文件）。

## 关键风险

- 无
