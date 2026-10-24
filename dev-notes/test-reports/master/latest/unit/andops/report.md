# unit 测试证据 master / andops

- 时间：2026-10-24 16:02:21 ~ 16:14:22
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：34b83612bc6d23ab（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256，绑 HEAD 树 `584b28e`）
- 标准版本：AGENTS-test 2.1 / integration-standards 2.3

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

- 相对上一轮（265）：+4。来源为本轮并入的 `feature/converge-audit-skill-structure`（契约守卫新测试 `test_missing_chapter_flagged` / `test_frontmatter_superset_flagged` / `test_frontmatter_distribute_allowed` / `test_placeholder_self_declared_exempt`）；shell 套件 15、`and-article-validate` 26、CLI 100 与上一轮同口径。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 128 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 按声明面注入机器域 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`，44 键程序化合成，含本轮并入的 `OBSERVE_SECTION_TIMEOUT`）；`machine-env-prefix` 以合并后 56 键转发清单验证通过 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 逐套件退出码留档：同目录 `rc.tsv`（18 行，全部 rc=0）。

## 过程记录（执行器侧修正，非被测代码缺陷）

- 首轮 shell 批量执行因运行器文件为 CRLF+BOM、声明面 env 误写上级目录 → env 未注入，`invariants` / `machine-env-prefix` / `provision-dag` 假失败；修正运行器与落点后重跑，上述三套件全过。
- 第二轮 `machine-env-prefix` 独失败暴露**合并冲突解决缺陷**：`common.sh` 的 `AM_MACHINE_ENV_KEYS` 行在并集替换时闭合引号错位（键清单部分落在引号外）。重建该行（56 键单一引号串）+ `bash -n` + 镜像同步后 15/15 全过。该缺陷属本轮冲突解决过程问题，已修复并留痕，非任一被合并迭代的代码缺陷。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，部署 / 系统内 / 端到端三层不适用，本报告只覆盖单元层；systest / e2e 证据按本轮时点与指纹记 `not_executed`（见 `latest/systest/`、`latest/e2e/`）。
- **门禁人判例外**：本轮三个合并分支确定性门禁未过（测试计划缺失）而经人判放行（用户指令），unit 全绿不代表计划承诺的 systest/e2e 已兑现；后续如需补验以本报告指纹为基准。
- **指纹口径限制**：`code_fingerprint` 绑测试时点 HEAD 树（`584b28e`）；执行发生在工作区，其时含非本轮产物的滞留改动（`cli/dist/args.js`、`cli/dist/commands.js`）与未跟踪证据残留。
- **`observe-readonly` 依赖目标机（本轮通过）**：行为段需对目标机 101 连续两次观测成功；本轮 rc=0，历史存在抖动记录，保留关注。
- **静态检查不计入计数**：`check_*.py`、`bash -n`、`openspec validate` 按 `./norms/AGENTS-test.md` §一 不作测试断言。
