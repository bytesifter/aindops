# 单元测试报告 align-readiness-with-entry-local-model

- 时间：2026-10-13 08:45:21
- 应用：338194
- 分支：feature/align-readiness-with-entry-local-model
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：47
- 通过：47
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 47 passed（含本变更新增 `test_readiness_m0.py` 4 例：M0 PASS / FAIL / 位置态 SKIP / 位置态不外溢） |
| `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0（本变更直接相关：`norms/AGENTS-deploy.md` §七） |
| `python skills/_shared/tests/check_skill_copy_sync.py` | pass | 副本同步 0 处不一致（`and update` 后源 ↔ 运行期副本一致） |
| `python .opencode/skills/_shared/worktree_merge_check.py --dir . --change align-readiness-with-entry-local-model --completeness-only` | pass | total 10 / done 10 / incomplete 0 |

## 关键风险

- 本变更含 skill 脚本行为改动（`check.sh` 机器面 M0 分流）与规范文本改动（`norms/AGENTS-deploy.md` §七）：单元证据 = 新增 fixture 测试（`test_readiness_m0.py`）+ `_shared` 回归套件 + 规范一致性检查器 + 副本同步检查；覆盖率未测量。
- 「真实部署入口的环境就绪读数」（目标机 M0 红 / 绿）不在单元层覆盖范围，其可达性受 T3（多环境 `--env` 选择，另立 change）与目标机供给刷新制约（见下「前置门禁判定」）。

## 前置门禁判定（留痕）

- 分支携带 changes：`align-readiness-with-entry-local-model`（命名匹配 `feature/<change>`），完整度 **10/10**（`worktree_merge_check.py --completeness-only`：total 10 / done 10 / incomplete 0）→ 放行，无需人判。
- **未决项（留痕）**：任务 `4.1 两端手测` **经人判废弃**（已并入 `openspec/changes/align-readiness-with-entry-local-model/tasks.md`「已废弃」与 `design.md` Migration Plan）。理由：目标机侧「环境就绪红 / 绿」依赖 T3（多环境 `--env` 选择，另立 change）与目标机供给刷新，均超出本 change；本项目 `andops` 声明 `env: skip`，无环境层。开发机侧已实测（真实 myagent）：`M0 = SKIP`（位置态）、`I0 = PASS`。
