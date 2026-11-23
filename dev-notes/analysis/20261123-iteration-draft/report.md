# 迭代三件套起草报告（20261123-iteration-draft）

- **entry_fingerprint**：branch `feature/converge-fingerprint-exclude-face` · worktree `D:\code\andops\.agents\worktrees\converge-fingerprint-exclude-face` · host `LAPTOP-54A5IK37` · session `session-17b828cf-49b2-4e30-a5b9-83a52c7f35a1`

## 输入解析

| 输入 | 结果 |
|------|------|
| 迭代页脚 | 批次 `2026.11.23` · change 清单 `converge-fingerprint-exclude-face` · 内容面 code |
| change 工件 | proposal（F-93/F-79 Why + 四项 What Changes）、design（D1-D5）、tasks（6/6 complete） |
| diff | `master...HEAD` = 3 提交（立项 / 实现 / judge 留痕）；触碰 `skills/_shared/worktree_merge_check.py`、`skills/_shared/tests/test_worktree_merge_check.py`、`norms/agents-defaults.yaml`、`norms/AGENTS-test.md` |
| 既有三件套 | 均不存在（全新创建，无覆盖冲突） |

## 草案清单（已写入）

- `requirements.md`：R-1（记账面出树，P0）/ R-2（单一权威 + parity 守卫，P1）；判据摘要全部为可执行命令 / 用例名；下游承接 = 分发目标项目随分发继承（非 BREAKING）。
- `design.md`：背景约束 3 条 + 决策摘要 D1-D5（含备选否决）+ 关键取舍 2 条（均自 change design 映射浓缩）。
- `test-plan.md`：覆盖取舍 + 通过标准；**分层表态经人确认后写入**。

## 待确认三行（已确认）

| 层 | 建议 | 用户确认（2026-11-23，会话内 ask_user_question） |
|----|------|------|
| unit | needed | ✓ needed |
| systest | needed（先例理由「未声明 systest」已过时——`deploy/project.yaml` 现激活 `systest=andops`，草案按当前声明面修正） | ✓ needed |
| e2e | not_needed（零工作负载） | ✓ not_needed |

## 未覆盖项与原因

- 无。R 编号 2 条全覆盖；change 工件的风险段（gate-changing 自举）反映进 test-plan 通过标准与 qualify 的 bootstrap 义务。
