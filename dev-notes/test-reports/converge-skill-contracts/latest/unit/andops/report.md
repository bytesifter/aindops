# 单元测试证据 converge-skill-contracts / andops

- 时间：2026-10-20 22:45:41 ~ 2026-10-20 22:46:12
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `AGENTS-test.md` §1.1 退化规则）
- 分支：feature/converge-skill-contracts
- 档位（profile）：delivery
- 代码指纹：118fc3a8aaba
- 标准版本：verify-standards 1.9 / AGENTS-test 2.1

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 133 |
| 通过 | 133 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 109（shell 15 + CLI 94，均不在本 change 改动路径） |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对 master 基线（236）：本 change 新增 guard 6 例（`_shared` 101 → 107）；受影响的 Python 套件合计 133，shell / CLI 未激活。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 107 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 15 个套件（`skills/*/tests/*.test.sh`） | 未执行 | 本 worktree 无可用 Git Bash / WSL；本 change 未改动 shell 套件 |
| `cd cli && npm test`（94 用例） | 未执行 | 本 worktree 无 `cli/node_modules`（`tsc` 缺失）；本 change 未改动 `cli/` |

## 关键风险

- 109 个未执行的单元用例全部位于未改动路径（shell 套件 / CLI）；受本 change 影响的 Python 套件 133/133 通过。
- 附加静态检查：`check_norms.py .` errors 0 / warnings 0；`check_skill_contracts.py` 五面 0 / 指针式 0 / 旧名 4（3 份待归档 spec，归档后归零）；`check_skill_copy_sync.py` 0 处不一致；`openspec validate --strict` valid。
