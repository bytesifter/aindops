# 测试计划 admit-report-first

- 时间：2026-10-21
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/admit-report-first
- 档位（profile）：delivery

## 决策摘要

本变更改 **skill 内部编排与共享模板**：T1 增加「报告骨架提交」、T2 改为只填空与追加，模板新增第三态与写入时机，另加一个模板结构回归测试。改动面为 `skills/and-feature-admit/references/`、`skills/_shared/templates/`、`skills/_shared/tests/`、副本与操作手册；**无运行时产物、无代码路径变更**。

本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无 `deploy/deploy.sh` 标准入口、无运行时产物），因此本轮证据只有**单元层**一份；义务 2N+1 = 3 份中其余两份按「不适用」声明，理由见下。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 仓库运行时用例全通过：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、全部 shell 套件（`skills/*/tests/*.test.sh`，按机器声明面注入 env）、CLI `cd cli && npm test`；零失败、零错误、无无理由跳过 |
| 环境层（其余两份义务） | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |

## 覆盖取舍

- 风险集中在两处：**模板结构**（第三态 `未执行(待 T2)`、写入时机、T2 追加约束）与 **§六 编排**（T1 骨架提交、T2 只追加）。前者由新增的 `test_integration_report_template.py` 逐条断言；后者以 `git grep` + 人工核对验证，并由下一轮 `and-feature-admit` 实际产出骨架作为端到端样本（不在本轮证据内）。
- **明确不做时序机判**（design D4）：测试只守模板结构，不声称能证明「T1 是否真的写过」；该残余风险由 §六 的编排义务与评审承担。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`check_norms.py`、`check_skill_copy_sync.py`、`openspec validate` 判定「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 不计入 `summary.json` 计数桶，仅作为附加检查记入 `report.md`。
- 机器域 shell 套件需按声明面注入 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）；未注入会因缺 `DNS_SERVERS` / `LOCAL_PATH_DIR` 硬失败（非回归）。`observe-readonly` 需 ssh 目标机，历史上有超时抖动，失败时隔离重跑并如实记入报告。
- 用例数预期：master 基线 242（`skills/_shared` 107 + article 26 + CLI 94 + shell 15）；本 change 新增 5 个模板结构用例 → 预期 247。

**最后更新**：2026-10-21 ｜ **版本**：1.0
