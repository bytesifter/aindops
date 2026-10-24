# unit 测试证据 master / andops

- 时间：2026-10-24 16:17:54 ~ 16:20:35
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：f2b1b08779513306（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256，绑 HEAD 树 `0815de0`）
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3
- **本轮有效性**：本轮为 **v2 重跑**——v1（`runs/20261024-160221-34b83612/`，指纹 `34b83612`）执行于 `common.sh` 键行修复**入库前**的工作区，指纹与被测代码不一致（严格口径视同过期）；修复提交 `0815de0` 后按同口径全量重跑，**以本报告为准**。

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

- 相对上一轮（265）：+4（converge 并入的契约守卫新测试 4 例）；shell 套件 15、`and-article-validate` 26、CLI 100 同口径。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 128 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 声明面注入 44 键（`raw/declared.env`，含本轮并入的 `OBSERVE_SECTION_TIMEOUT`）；`machine-env-prefix` 以修复后 56 键转发清单验证通过 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，部署 / 系统内 / 端到端三层不适用；systest / e2e 证据记 `not_executed`（见 `latest/systest/`、`latest/e2e/`）。
- **门禁人判例外**：本轮三个合并分支确定性门禁未过（测试计划缺失）而经人判放行（用户指令），unit 全绿不代表计划承诺的 systest/e2e 已兑现；追溯锚见 `dev-notes/governance/20261024-160025.md`。
- **指纹口径限制**：`code_fingerprint` 绑测试时点 HEAD 树（`0815de0`）；工作区仍含非本轮产物滞留改动（`cli/dist/args.js`、`cli/dist/commands.js`）与未跟踪证据残留，均不属本轮合并内容。
- **`observe-readonly` 依赖目标机（本轮通过）**：行为段需对目标机 101 连续两次观测成功；本轮 rc=0，历史存在抖动记录，保留关注。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 按 `./norms/AGENTS-test.md` §一 不作测试断言。
