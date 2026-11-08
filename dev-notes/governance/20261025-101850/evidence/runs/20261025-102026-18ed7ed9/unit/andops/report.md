# unit 测试证据 master / andops

- 时间：2026-10-25 10:20:26 ~ 2026-10-25 10:23:38
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：18ed7ed9d696a478（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256）
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3
- **本轮有效性**：本轮执行于本轮 1 分支合并（`03824ad`）+ 归档 + T1 收口提交之后（HEAD `5c37154` 工作区，指纹 `18ed7ed9` 与被测代码一致）。环境层（部署 / 系统内 / e2e）按 `.opencode/andops.yaml` `env: "skip"` 记「不适用（已声明 skip）」，本轮仅跑 unit。

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 269 |
| 通过 | 269 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（269）：0（同口径：shell 套件 15、`and-article-validate` 26、CLI 100、pytest shared 128）。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 128 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 显式 git-bash 路径执行（`D:\Program Files\Git\bin\bash.exe`，沿 2026-10-24 教训规避 WSL bash 误命中）；`read-face-contract` pass=20 fail=0 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 声明面对账

- 本轮合并分支（feature/add-ai-native-practice-analysis）改动经 `git diff --name-only 9dd2d57..03824ad` 核对：全部落在 `dev-notes/` 与 `openspec/changes/`，**未触碰** `norms/agents-defaults.yaml`、`.opencode/machines/`、`deploy/` 等声明面输入 → 机器声明面与上轮（45 键，`runs/20261024-203843-5a9a2531/`）逐键一致，本轮不重复组装 `declared.env` 留痕（无对账差异可记）。
