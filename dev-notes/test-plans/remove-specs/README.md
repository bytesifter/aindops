# 测试计划 remove-specs

- 时间：2026-10-25 14:52:00
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/remove-specs
- 档位（profile）：delivery
- 关联 change：本分支携带 2 个 change（`remove-specs` 21/21、`converge-openspec-workbench-norms` 8/8）；本计划锚定 `remove-specs`（档位 2 判据命中者，见决策摘要）；`converge-openspec-workbench-norms` 任务行为纯规范 / 文档类（档位 1，G3 不适用）

## 决策摘要

本变更退役 `openspec/specs` 机制并四面化共享守卫：13 份 spec 删除、`check_skill_contracts.py` / `check_skill_residue.py` 及其用例四面化重构、宪法 §六.9 与 §六.8 重写、norms / config context / docs 联动、`cli/README.md` 补 2 条行为承诺。改动集中在规范文本、守卫脚本与其测试用例，无运行时业务代码；本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无运行时产物、无目标环境），因此本轮证据只有**单元层**一份；环境层按「不适用」声明，理由见下。任务 1.6 因行文含「实现」字样被门禁关键词判为档位 2，其语义为核对类（README 承载度核对），本计划按档位 2 口径如实声明验证范围。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 仓库运行时用例全通过：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、15 个 shell 套件、CLI `node --test`；零失败、零错误、无空理由跳过 |
| 环境层（部署 / 运行时验证） | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |

## 覆盖取舍

- 按「验证成本 × 风险」：本变更的风险集中在**守卫四面化后的判定行为**（契约四面识别、旧名清零、residue 悬空检查、retired-names 扫描面）与**规范锚引用的正确性**，均在单元层可覆盖——契约守卫用例（`test_check_skill_contracts.py` / `test_check_skill_residue.py`）四面化重构后随 `skills/_shared/tests` 122 用例全过，含四面正反例；规范锚由 `check_norms.py` 锚解析守护。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`check_norms.py`（0 errors）、`openspec validate --all`（spec-items=0）、`check_skill_copy_sync.py`、`bash -n` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 的测试对象边界，[禁止] 充当测试断言；它们作为**附加检查**记入证据 `report.md`，不计入 `summary.json` 的计数桶。
- 机器域 shell 套件按声明面注入 env 后运行；沿 2026-10-24 教训显式 git-bash 路径（`D:\Program Files\Git\bin\bash.exe`）规避 WSL bash 误命中。

**最后更新**：2026-10-25 ｜ **版本**：1.0
