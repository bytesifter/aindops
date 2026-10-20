# 单元测试证据 master / andops

- 时间：2026-10-20 22:13:00 ~ 2026-10-20 22:19:39
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：27d709868272
- 标准版本：verify-standards 1.9 / AGENTS-test 2.1

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 236 |
| 通过 | 236 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（206）：+30。`extract-verification-pipeline-contract` 新增 `skills/_shared/tests/test_check_verification_pipeline.py`（+10）；`rework-installs-registry` 新增 CLI 安装登记表用例（+20）。`derive-base-domain-from-host` 未增删套件。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 101 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；按声明面注入机器域 env 后运行（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 94 tests / 94 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，系统内 / 端到端两层不适用，本报告只覆盖单元层。
- **env 注入前置未固化**：15 个 shell 套件中部分（`invariants` / `provision-dag` / `observe-readonly`）依赖调用方注入 `norms/agents-defaults.yaml` 的 `machine` 段（`DNS_SERVERS`、`LOCAL_PATH_DIR` 等）；未注入即硬失败，仓库内无统一注入脚本，换机需重复本步骤。已在合并前基线 `ad35e09` 与三个分支 tip 复核：未注入的失败为注入缺口，非本轮集成引入。
- **`observe-readonly` 为环境依赖用例**：连 101 做两次只读观测，目标机 ssh 观测阻塞时会失败；本轮注入 env 后通过。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言。
