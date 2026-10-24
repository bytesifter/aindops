# unit 测试证据 master / andops

- 时间：2026-10-24 15:27:27 ~ 15:39:14
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：8c120c514bd9c114（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256，绑 HEAD 树 `25d4294`）
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 265 |
| 通过 | 265 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（253）：+12。来源为本轮并入的 `feature/upgrade-buildkit-and-realign-gc-policy`（`skills/_shared` 112 → 124：`test_local_copy_sync` 4 例 + 契约守卫新用例 8 例）；shell 套件 15、`and-article-validate` 26、CLI 100 与上一轮同口径。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 124 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 按声明面注入机器域 env 后运行（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`，43 键程序化合成，同 `raw/declared.env`）；上一轮关注的 `invariants` / `observe-readonly` / `provision-dag` 本轮均 rc=0 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，部署 / 系统内 / 端到端三层不适用，本报告只覆盖单元层；systest / e2e 证据按本轮时点与指纹记 `not_executed`（见 `latest/systest/`、`latest/e2e/`）。
- **指纹口径限制**：`code_fingerprint` 绑测试时点 HEAD 树（`25d4294`）；执行发生在**工作区**，其时含非本轮产物的滞留改动（`cli/dist/args.js`、`cli/dist/commands.js`）与未跟踪证据残留。两者均不属本轮合并内容；T2 证据提交后按同口径重算会出现指纹漂移（代码树未变，既有口径限制）。
- **`observe-readonly` 依赖目标机（本轮通过）**：行为段需对目标机 101 连续两次观测成功；本轮 rc=0，历史存在抖动记录（10-23 09:04 轮失败），保留关注。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可确定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言。
