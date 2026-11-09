# unit 测试证据 master / andops

- 时间：2026-10-24 20:38:43 ~ 2026-10-24 20:41:58
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：5a9a25314ec0d4e0（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256）
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3
- **本轮有效性**：本轮执行于本轮 3 分支合并 + 归档 + T1 收口提交之后（HEAD `0b99e5d` 之后的工作区，指纹 `5a9a2531` 与被测代码一致）。同分钟首次尝试（`runs/20261024-203710-43240927/`）因 PATH 中 `bash` 解析到 WSL（无发行版）致 15 个 shell 套件全部未真正执行（rc=1），**作废**；改用 git-bash 显式路径重跑，以本报告为准。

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
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 声明面注入 45 键（`raw/declared.env`，上轮 44 键 + `ADDRESSING_MANIFEST`）；`read-face-contract` pass=20 fail=0（含本轮并入的寻址清单 fail-closed 断言） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 声明面对账（declared.env 45 键）

- 本轮合并未触碰 `norms/agents-defaults.yaml`（3 分支改动清单均无此文件），机器声明面与上轮一致。
- 差异仅 1 键：`ADDRESSING_MANIFEST='/etc/andops/addressing.json'` —— 该键由已合并提交 `d97af6c`（derive-base-domain-from-host）引入 machine 段，上轮组装时遗漏；本轮按现行声明面补齐。其余 44 键值与上轮逐键一致（含空格值引号包装同口径）。
