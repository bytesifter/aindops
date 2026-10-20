# unit 测试证据 master / andops

- 时间：2026-10-20 23:06:00 ~ 2026-10-20 23:50:00
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：292aca4bce8a
- 标准版本：AGENTS-test 2.1 / integration-standards 2.1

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

- 相对上一轮（236）：+6。本轮合并 `converge-skill-contracts` 新增 `skills/_shared/tests/test_check_skill_contracts.py`（+6，`skills/_shared` 101 → 107）。其余套件未增删。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 107 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；按声明面注入机器域 env 后运行（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 94 tests / 94 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，系统内 / 端到端两层不适用，本报告只覆盖单元层。
- **`observe-readonly` 为环境依赖用例（本轮抖动）**：该套件需连目标机 101 做两次 ssh 只读观测。批量运行时一次超时（`timeout 300`，rc=124）、一次第二次观测返回非零；以同一注入 env 隔离重跑通过（`PASS 行为：两次观测对象集合一致`）。判定为 ssh 观测抖动，非本轮引入——本轮合入内容未触及 `skills/and-machine-manage/`（`git diff 7c4e095..HEAD` 该路径为空），且在合并前基线上历史报告已登记同类风险。
- **env 注入前置未固化**：15 个 shell 套件部分（`invariants` / `provision-dag` / `observe-readonly` 等）依赖调用方注入 `norms/agents-defaults.yaml` 的 `machine` 段全量键（`DNS_SERVERS`、`LOCAL_PATH_DIR`、`CONTAINERD_ENDPOINT` 等）；缺键即硬失败，仓库内无统一注入脚本，换机需重复本步骤。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言。
