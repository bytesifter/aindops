# unit 测试证据 master / andops

- 时间：2026-10-23 09:04:20 ~ 09:39:45
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：1240a90d0e91
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 253 |
| 通过 | 252 |
| 失败 | 1 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | fail |
| 原因 | `skills/and-machine-manage/tests/observe-readonly.test.sh` 失败（第二次观测执行失败/为空） |

## 用例数变化

- 相对上一轮（253）：不变。`skills/_shared` 112、`and-article-validate` 26、shell 套件 15、CLI 100，与上一轮同口径。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 112 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 14 通过 / 1 失败 | `observe-readonly.test.sh` rc=1（`PASS 静态` + `FAIL 观测执行失败或空（rc=0/1；目标机 101 可达？）`）；其余 14 个 rc=0；按声明面注入机器域 env 后运行（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 失败判定：`observe-readonly` 的静态段通过、行为段（同一机器连续两次 `observe --machine 101 --json` 的 path 集合一致性）在第二次观测返回 rc=1 且输出为空 → 套件 rc=1，按 1 个用例失败计入，不记为跳过。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，系统内 / 端到端两层不适用，本报告只覆盖单元层。
- **`observe-readonly` 依赖目标机（既有抖动，本轮未通过）**：套件行为段要求对目标机 101 连续两次观测成功；本轮 `ping 192.168.56.101` 2/2 通（1ms），首次观测成功、第二次 rc=1 空输出；单次套件耗时异常（批量 300s 超时，单跑约 26 分钟）。代码树自上一轮全绿以来未变（仅 `dev-notes/` 文档提交），判定为**环境侧观测抖动**而非代码回归，仍需独立排查目标机观测链路。
- **env 注入前置未固化**：部分 shell 套件（`invariants` / `provision-dag` / `observe-readonly` 等）依赖调用方注入 `norms/agents-defaults.yaml` 的 `machine` 段全量键（`DNS_SERVERS`、`LOCAL_PATH_DIR`、`CONTAINERD_ENDPOINT` 等）；缺键即硬失败，仓库内无统一注入脚本。
- **指纹口径限制**：`code_fingerprint` 按 `git ls-tree -r HEAD` 剔除 `dev-notes/test-reports/` 计算，本轮取测试时点 HEAD（`bdd3491`，报告骨架提交）的代码树；T2 证据提交会更新 `dev-notes/governance/` 报告（不在剔除清单内），故 T2 后按同口径重算会出现指纹漂移（代码树未变，属既有口径限制）。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言。
