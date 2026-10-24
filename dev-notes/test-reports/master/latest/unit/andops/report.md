# unit 测试证据 master / andops

- 时间：2026-10-24 23:33:22 ~ 2026-10-24 23:37:04
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：6eed5c8f07bd2907（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256，与 `worktree_merge_check.code_fingerprint` 同源算法）
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3
- **本轮有效性**：本轮执行于本轮 2 分支合并 + 归档 + T1 收口提交与发布之后（T1 HEAD `bbe318f` 的工作区，指纹 `6eed5c8f` 与被测代码一致）。shell 套件以 git-bash 显式路径（`D:\Program Files\Git\bin\bash.exe`）执行，规避 PATH 中 WSL bash stub（沿用上轮教训）。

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
| `python -m pytest skills/_shared/tests -q` | 通过 | 128 passed / 0 failed（37.10s） |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed（0.19s） |
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 逐套件退出码见同目录 `rc.tsv`（18 行全部 rc=0）；逐套件日志见 `runs/20261024-233322-unit/` |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail（35.8s） |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 环境层（build / up / systest / e2e）：**不适用**——本仓 `.opencode/andops.yaml` 声明 `env: skip`，无部署域；本轮为集成收口 master 验证，unit 全跑、环境层不执行。
- 声明面留档：`declared.env`（16 键）为 `.opencode/machines/101.env` + `.opencode/exec-env.local.env` 的键值行（本轮口径，如实留档；shell 套件为离线夹具，不消费该文件）。
