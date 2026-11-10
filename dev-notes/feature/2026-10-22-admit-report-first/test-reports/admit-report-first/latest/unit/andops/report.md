# 单元测试证据 admit-report-first / andops

- 时间：2026-10-21 22:56:54 ~ 2026-10-21 23:11:28
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/admit-report-first
- 档位（profile）：delivery
- 代码指纹：7e194caa169c
- 标准版本：verify-standards 1.9 / AGENTS-test 2.1

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 247 |
| 通过 | 247 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对 master 基线（242）：+5。新增 `skills/_shared/tests/test_integration_report_template.py`，覆盖模板写入时机、集成验证第三态 `未执行(待 T2)`、T2 追加约束、结构 / 骨架两行提交。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 112 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 94 tests / 94 pass / 0 fail |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；按声明面注入机器域 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）；`observe-readonly.test.sh` 本轮耗时 643.8s 后 PASS |

- 计数口径：pytest 与 CLI 计实际用例数；每个 shell 套件按 1 个用例计入（套件级 pass，与历史 master / 分支证据同口径）。
- 静态检查（`check_norms` / `check_skill_copy_sync` / 五个守卫 / `openspec validate`）不计入计数，见「关键风险」。

## 关键风险

- **无部署域**：`.opencode/andops.yaml` 声明 `env: "skip"`，系统内 / 端到端两层不适用，本报告只覆盖单元层。
- **时序不可机判（有意为之）**：新增测试只守模板结构，不证明 T1 是否真的写过报告骨架（design D4）；该不变量由 `integration-standards.md` §六 的编排义务与评审承担。
- **静态检查结果（未计入计数）**：`check_skill_copy_sync.py` 0 处不一致；`check_norms.py` errors=0 / warnings=0；`check_no_action_verbs.py` / `check_skill_self_ref.py` / `check_skill_residue.py` / `check_declaration_keys.py` 均 0 违规；`openspec validate admit-report-first` valid。
- **shell 套件 env 注入**：部分套件依赖调用方注入机器域 env（`DNS_SERVERS`、`LOCAL_PATH_DIR`、`CONTAINERD_ENDPOINT` 等），缺键即硬失败；本轮按声明面注入后全部通过。
- **`observe-readonly` 抖动**：本轮批量运行 643.8s 后 PASS，未触发历史超时；若换机复跑失败，应隔离重跑并如实记录，不视为本 change 回归。
