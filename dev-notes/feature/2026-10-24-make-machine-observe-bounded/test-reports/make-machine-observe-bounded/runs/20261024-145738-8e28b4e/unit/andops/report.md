# unit 测试证据 make-machine-observe-bounded / andops

- 时间：2026-10-24 14:57:38 ~ 15:00:54
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/make-machine-observe-bounded
- 档位（profile）：delivery
- 代码指纹：8e28b4e787a4
- 标准版本：verify-standards 1.9 / AGENTS-test 2.1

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

- 相对上一轮（master 基线 253）：不变。`skills/_shared` 112、`and-article-validate` 26、shell 套件 15、CLI 100，与上一轮同口径。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 112 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 15 通过 / 0 失败 | 按声明面注入机器域 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）；`observe-readonly` 默认形态离线 1s（静态腿 + SKIP 行为腿） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，部署 / 系统内 / 端到端三层不适用（已声明 skip），本证据只覆盖单元层；systest / e2e 记 `not_applicable`（含理由），不删节点。
- **真机激活态验收（计划外补充证据）**：`observe-readonly` 行为腿显式激活（`AM_TEST_OBSERVE_BEHAVIOR=1 AM_TEST_MACHINE=101`）在实施阶段已真机跑通（rc=0，60s；preflight 秒级、`--no-size` 双扫描 path 集合一致；`meta.truncated` 语义经 3s 段界抽验实证）。该验收非本轮 unit 证据组成部分（激活态非默认批量口径），耗时数据记录于 tasks 3.3 勾选行。
- **`observe-readonly` 默认形态离线化（本 change 交付）**：默认批量不再依赖真机——静态腿 allowlist 主证秒级完成，行为腿 SKIP 留待机器域验收轮激活（`machine-standards.md` §4.4 激活义务）；基线批量超时 / 抖动风险（历史 300s~26 分钟）随本 change 消除。
- **指纹口径**：`code_fingerprint` 绑测试时点 HEAD 树（`6eec8cd`，剔除证据目录自身）；测试发生在提交后的干净工作树。
