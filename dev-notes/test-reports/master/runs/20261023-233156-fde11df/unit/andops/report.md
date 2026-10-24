# unit 测试证据 master / andops

- 时间：2026-10-23 23:31:56 ~ 23:49:38
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：fde11dff2e08
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3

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

- 相对上一轮（253）：不变。`skills/_shared` 112、`and-article-validate` 26、shell 套件 15、CLI 100，与上一轮同口径。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 112 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 15 通过 / 0 失败 | 上一轮（23:00 中断轮）失败的 `invariants` / `observe-readonly` / `provision-dag` 本轮均 rc=0；按声明面注入机器域 env 后运行（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，部署 / 系统内 / 端到端三层不适用，本报告只覆盖单元层。
- **指纹口径限制**：`code_fingerprint` 绑测试时点 HEAD 树（`7466bc8`，剔除 `dev-notes/test-reports/`）；执行发生在**工作区**，其时含另一会话对 in-progress change `upgrade-buildkit-and-realign-gc-policy` 的 14 个滞留改动（`skills/and-machine-manage/**` 等，未提交）。本轮实测全部通过，滞留改动未致失败；T2 证据提交后按同口径重算会出现指纹漂移（代码树未变，既有口径限制）。
- **上一轮中断轮对照**：`runs/20261023-230000-2cd13fe/`（未入库）rc.tsv 记 `shell-invariants` / `shell-observe-readonly` / `shell-provision-dag` rc=1 且无 summary.json，不构成门禁依据；本轮同套件全过，以本轮为准。其失败与本次全过的差异原因未逐项归因（疑与该轮环境注入 / 目标机瞬时状态相关），如复现有独立排查价值。
- **`observe-readonly` 依赖目标机（本轮通过）**：行为段需对目标机 101 连续两次观测成功；本轮 rc=0，历史存在抖动记录（09:04 轮失败），保留关注。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言。
