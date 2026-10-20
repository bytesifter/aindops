# 单元测试证据 derive-base-domain-from-host / andops

- 时间：2026-10-20 09:05:00 ~ 2026-10-20 09:25:00
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/derive-base-domain-from-host
- 档位（profile）：delivery
- 代码指纹：5acc741aa858
- 标准版本：verify-standards 1.8 / AGENTS-test 2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 206 |
| 通过 | 206 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮：0（master 基线同为 206；本 change 只改既有套件内容，未增删套件）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 91 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；按声明面注入机器域 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 74 tests / 74 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与 `unify-test-evidence-contract` / master 证据同口径）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，环境层不适用，本报告只覆盖单元层。
- **`observe-readonly` 为环境依赖用例**：它连 101 做两次只读观测；批量复跑曾因 ssh 观测阻塞超时，本轮以 900s 上限单独复跑通过（非代码回归）。
- **CLI 依赖为本地安装**：本 worktree 新建时无 `cli/node_modules`，以 `npm ci` 安装后运行；不计入被测代码。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言；见 `consistency-report.md` 与附加检查。
