# unit 测试证据 master / andops

- 时间：2026-10-22 19:17:03 ~ 2026-10-22 19:26:16
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：98da1819b27c
- 标准版本：AGENTS-test 2.1 / integration-standards 2.2

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 253 |
| 通过 | 253 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（242）：+11。本轮合入两个 change 的用例增量——`admit-report-first` 新增模板结构回归用例 5 个（`skills/_shared` 107 → 112）；`scope-cli-deploy-to-main-worktree` 新增 CLI 部署目标域用例 6 个（CLI 94 → 100）。`and-article-validate` 26、shell 套件 15 与上一轮一致。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 112 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0（批量即全过，无需隔离重跑）；按声明面注入机器域 env 后运行（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，系统内 / 端到端两层不适用，本报告只覆盖单元层。
- **`observe-readonly` 依赖 ssh 目标机（既有抖动）**：本轮批量运行 15/15 全通过；该套件历史上曾命中批量超时 / 观测为空，需目标机 101 可达（本轮 `ping` 2/2、`ssh ... echo OK` 均通过）。
- **env 注入前置未固化**：部分 shell 套件（`invariants` / `provision-dag` / `observe-readonly` 等）依赖调用方注入 `norms/agents-defaults.yaml` 的 `machine` 段全量键（`DNS_SERVERS`、`LOCAL_PATH_DIR`、`CONTAINERD_ENDPOINT` 等）；缺键即硬失败，仓库内无统一注入脚本。
- **指纹口径限制**：`code_fingerprint` 按 `git ls-tree -r HEAD` 剔除 `dev-notes/test-reports/` 计算，本轮取 T1 收口提交（21757c0）时的代码树；T2 证据提交仅新增 `dev-notes/` 下证据与报告，其中 `dev-notes/governance/` 未在剔除清单内，故 T2 后按同口径重算会出现指纹漂移（代码树未变，属既有口径限制）。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言。
