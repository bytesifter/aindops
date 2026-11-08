# 测试计划 declare-test-activation-and-carrier

- 时间：2026-11-01 00:00:00
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/declare-test-activation-and-carrier（准出时固化）
- 档位（profile）：delivery

## 决策摘要

本变更做测试门禁三声明面根因修复：激活面（计划 `test-stances` 机器读表态段三态）、载体面（`test_units.carrier` 执行载体声明与入口装配分派）、指引面对齐（两个规范 + 三个 skill 指引文件 + 模板）。改动面横跨**门禁引擎**（`skills/_shared/worktree_merge_check.py`）、**入口装配**（`deploy/deploy.sh` 的 `test_units_for` / `evidence_emit` / `verb_test`）、**项目声明**（`deploy/project.yaml` 落 `carrier: shared-runner`）——三层义务全部激活：unit 覆盖门禁引擎直改面，systest 重跑 `skills/_shared/tests` 与各 skill shell 套件回归，e2e 演练 + 入口契约测试是唯一覆盖 `deploy.sh` 装配行为的层。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | pytest `skills/_shared/tests`（门禁 39 用例：fence 三态解析 / carrier 对账 / 义务份数）与 `skills/and-article-validate/tests` 全过；零失败、零错误、无空理由跳过 |
| 单元 × cli | needed | `npm ci` → `npm run build` → `node --test` 全过（本轮未动 cli 源码，回归锁） |
| 系统内 × andops | needed | pytest `skills/_shared/tests` 重跑 + 全部 `skills/*/tests/*.test.sh` shell 套件 rc=0 |
| 端到端 × 项目 | needed | 部署域全动词演练（build → up → check → smoke → recycle ×2）+ 宿主侧入口契约测试全过——`deploy.sh` 装配直改的行为回归锁 |

## 覆盖取舍

- **表态段自证**：本计划自身是 §1.3 fence 格式的首批实跑对象——门禁 `extract_declared_stances` 解析本段后，三层 `needed` 应判定义务证据齐备才放行（unit 层 andops / cli 两份 + systest 一份 + e2e 一份 = 义务 4 份，与文件头声明面口径一致）；任何一份义务证据缺失即阻断（三态语义实跑自证归准出验证）。
- **carrier 自证**：`deploy/project.yaml` 落 `carrier: shared-runner` 后，unit / systest 证据将由入口装配产出并携带 `carrier` 字段；门禁对账「证据 carrier = 声明」——装配路径若静默回退（如在目标机本机直跑），对账即 stale 阻断。
- **静态检查不计入测试计数**：`bash -n`、`check_norms.py`、`check_skill_contracts.py`、`openspec validate` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 的测试对象边界 [禁止] 充当测试断言；作为附加检查记入 `report.md`，不计入 `summary.json` 计数桶。
- systest 层 shell 套件含机器域用例（需机器声明面注入 env）；按声明面注入后运行，缺注入的硬失败属环境事实、非代码回归。

**最后更新**：2026-11-01 ｜ **版本**：1.0
