# 单元测试证据 converge-closeout-terminals / andops

- 时间：2026-10-20 23:41:00 ~ 2026-10-20 23:46:30
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/converge-closeout-terminals
- 档位（profile）：delivery
- 代码指纹：57eb43fd7569
- 标准版本：verify-standards 1.9 / AGENTS-test 2.1

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 242 |
| 通过 | 242 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对 master 基线（236）：+6。同步主干带入 `converge-skill-contracts` 的新增守卫 `check_skill_contracts.py` 及其单测（pytest `skills/_shared/tests` 101 → 107）；本 change 本身只改标准正文，不增删用例。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 107 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；按声明面注入机器域 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 94 tests / 94 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（与 master / 历史分支证据同口径）。

## 关键风险

- **本 worktree 无 `cli/node_modules`**：以 `npm ci` 安装后运行（依赖安装不计入被测代码，与历史分支证据口径一致）。
- **env 注入前置未固化**：15 个 shell 套件中部分依赖调用方注入 `DNS_SERVERS` / `LOCAL_PATH_DIR` 等；未注入即硬失败（非回归）。本轮按声明面注入后 15/15 通过。
- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，系统内 / 端到端两层不适用，本报告只覆盖单元层。
- **静态检查不计入计数**：10 个 `check_*.py`（含新增契约守卫）与 `openspec validate` 属静态属性，按 `./norms/AGENTS-test.md` §一 不计入 `summary.json`；结果见 `consistency-report.md` 的附加检查。
