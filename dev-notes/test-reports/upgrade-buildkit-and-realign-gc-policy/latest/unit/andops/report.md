# unit 测试证据 upgrade-buildkit-and-realign-gc-policy / andops

- 时间：2026-10-24 14:30 ~ 14:40 CST
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，`norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/upgrade-buildkit-and-realign-gc-policy
- 档位（profile）：delivery
- 代码指纹：69dd4a1b4777（剔除 dev-notes/test-reports 后全仓文件 sha256）
- 标准版本：AGENTS-test 2.1 / verify-standards 2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 264 |
| 通过 | 264 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0 |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 124 passed（含本 change 新增 test_local_copy_sync 4 例 + 契约守卫新用例 9 例） |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed |
| shell 套件 14 个（`skills/and-machine-manage/tests/*.test.sh`） | 14 通过 / 0 失败 | 在 101 上以**声明面注入**（agents-defaults machine 段 + `.opencode/machines/101.env`，43 键程序化合成）执行；与 master 上一轮（15 套件全 rc=0）同口径 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 tests / 100 pass / 0 fail |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master 证据同口径）。

## 过程记录（对准出有效的修正）

- 首轮 staging 曾报 3 套件失败（`invariants` / `observe-readonly` / `provision-dag`）：归因为**staging 注入形态缺失**（非声明面完整 env；初判「存量失败」有误，已纠正——PRISTINE 对照显示的失败实为同一注入缺失所致）。声明面完整注入（43 键，值 shell 引号化）后 14/14 全过。
- `observe-readonly` 依赖目标机 101（本轮 rc=0）。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，部署 / 系统内 / 端到端三层不适用，本报告只覆盖单元层（环境层证据记 `not_executed`）。
- **指纹口径**：`code_fingerprint` 绑测试时点已跟踪文件（剔除 `dev-notes/test-reports/`）内容 sha256。
