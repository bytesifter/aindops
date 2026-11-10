# 测试计划 anchor-tier-to-change-delta

- 时间：2026-11-01 16:49:00
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/anchor-tier-to-change-delta
- 档位（profile）：delivery

## 决策摘要

本变更把合并门禁的档位判据从「`tasks.md` 任务行是否含『实现』」换锚为「相对合并基的增量产物类型」，并同步 `and-feature-admit` 的内部标准与编排。改动面 = 门禁引擎（`skills/_shared/worktree_merge_check.py` 的基准解析 / 增量清单 / 档位判定 / `judge` 输出）+ 引擎用例（`skills/_shared/tests/test_worktree_merge_check.py` 三个 delta 用例）+ 标准文本（`integration-standards.md` §三、`SKILL.md`）。

三层义务全部激活：unit 覆盖引擎与用例直改面；systest 重跑 `skills/_shared/tests` 与各 skill shell 套件做回归闸；e2e 演练部署域全动词 + 宿主侧入口契约，确认标准入口未被本轮改动影响。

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

| 层 × 被测单位 | stance | 通过标准 | 实跑结果 |
|---------------|--------|---------|---------|
| 单元 × andops | needed | pytest `skills/_shared/tests`（含三个新增 delta 用例）全过；零失败、零错误 | 168/168 pass |
| 单元 × cli | needed | `npm ci` → `npm run build` → `node --test` 全过（本轮未动 cli 源码，回归锁） | 98 pass / 2 skip / 0 fail |
| 系统内 × andops | needed | pytest 套件重跑 + 各 skill shell 套件 rc=0 | 17/17 pass |
| 端到端 × 项目 | needed | 部署域全动词演练（build → up → check → smoke → recycle ×2）+ 宿主侧入口契约测试全过 | pass |

## 覆盖取舍

- **判据自证**：新增用例覆盖三条分支——纯 `.md` 增量（含台账 / 证据文件）→ 档位 1、含非 `.md` 产物 → 档位 2、增量不可得 → 回退关键词；三项均在未接线状态下先验证红灯。
- **真实仓复算**：本分支含 `.py` 增量 → 门禁输出档位 2；对 `sweep-norm-topic-authority-residue` 复算 → 档位 1（扣除非产物路径后全为 `.md`），作为换锚的实跑自证。
- **计划补录说明**：本变更的 tasks 未含「写测试计划」一步，计划在准出阶段补齐。三层的 `needed` 是**已发生的事实声明**（证据时间戳 16:50–16:52 均早于本计划写入），不是事后豁免；未跑的层不以 `not_needed` 掩饰。
- **静态检查不计入测试计数**：`check_norms.py`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`openspec validate --strict` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 的测试对象边界 [禁止] 充当测试断言；作为附加检查记入报告，不计入 `summary.json` 计数桶。

**最后更新**：2026-11-01 ｜ **版本**：1.0
