# 单元测试证据 unify-test-evidence-contract / andops

- 时间：2026-10-18 23:31:00 ~ 23:45:00
- 层：unit
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位）
- 分支：feature/unify-test-evidence-contract
- 档位（profile）：delivery
- 代码指纹：6c4e60add0b1
- 标准版本：verify-standards 1.8 / AGENTS-test 2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 206 |
| 通过 | 206 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮：首轮

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 91 passed / 0 failed（含本轮新增/重写的门禁 22 用例） |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；机器域 env 经 `norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env` 注入（未注入时机器域套件因缺变量硬失败，非代码回归，已在计划中登记） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 74 tests / 74 pass / 0 fail |

## 附加检查（静态属性，不计入上表计数）

按 `norms/AGENTS-test.md` §一，判定「不运行程序即可确定」的静态属性不作测试断言，故不计入 `summary.json` 的计数桶，仅记录事实：

| 检查 | 结果 | 备注 |
|------|------|------|
| `check_norms.py` | 通过 | errors 0 / warnings 0 |
| `check_base_definition.py` / `check_declaration_keys.py` / `check_no_action_verbs.py` / `check_no_loose_defaults.py` / `check_ns_normalization.py` / `check_skill_residue.py` / `check_skill_self_ref.py` / `check_skill_copy_sync.py` | 通过 | 8 项均 rc=0、0 处违规 |
| `bash -n`（84 个 `.sh`） | 通过 | 84 文件 / 0 语法失败 |
| `openspec validate --all --strict` | 2 项既有红 | 15 passed / 2 failed（`spec/and-env-tidy`、`spec/andops-cli`：requirement 文本 >500 字符的 strict 判定）；基线 `47e9b2e` 同样 2 项红（14 passed / 2 failed），**非本轮引入**；本 change `change/unify-test-evidence-contract` 自身 validate 通过 |

## 关键风险

- **应用齐全性不由门禁判定**：门禁只判存在的证据；本仓 N=1（退化规则），无此风险，但下游多应用项目需准出侧按部署清单自检。
- **计划的「不需要某层」靠关键词回避**：计划文本命中层关键词即算「声明需要」；本次计划以「环境层」措辞声明其余两份义务不适用（`env: "skip"`）。已在一致性核对报告 W-2 记账。
- **机器域套件的环境注入未固化**：15 个 shell 套件需调用方注入机器声明面 env，仓库内无统一注入脚本；换机需重复本步骤。
- 环境层（2N+1 中其余 2 份义务）不适用：`.opencode/andops.yaml` 声明 `env: "skip"`，无运行时产物与目标环境。

**最后更新**：2026-10-18 ｜ **版本**：1.0
