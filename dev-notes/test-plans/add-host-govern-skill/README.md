# 测试计划 add-host-govern-skill

- 时间：2026-11-01
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/add-host-clean-skill（本 change 与该分支共存）
- 档位（profile）：delivery

## 决策摘要

本 change 新增 skill `and-host-govern`：本地执行主机（v1 Windows）的磁盘空间与布局治理，含 `clean` / `migrate` 两动作、机制闭集（清理族四机制 + 迁移族三机制）、按 OS 分表与 `domain` / `scope` / `elevated` 三轴正交的声明式 catalog、系统域禁裸删与迁移禁区、三段式迁移（预检 / 执行 / 对账回滚）与自进化建议回路。它是**会真实删除本机文件**的能力，因此验证重心不在「跑得通」，而在「越界必被拦」：deny-list 地板、系统域禁裸删、删前复验年龄、锁文件跳过、`high` 只建议——每条不变量都要有一个反向断言。

改动面横跨**新能力实现**（`skills/and-host-govern/` 的 `scripts/lib/*` 与 `locations/win.*.tsv`）、**装配面**（`.opencode/skills/and-host-govern/**` 镜像、`.opencode/commands/and-host-govern.md`）、**文档**（entry-matrix / README 计数 / ops-skills-manual）。三层义务全部激活：unit 直测两族机制与 catalog 校验，systest 做共享引擎与守卫套件回归 + 镜像一致性，e2e 用一轮真机 `report-only` 验证「产物四件套齐备且删除为零」这一最安全形态。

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
| 单元 × andops | needed | `skills/and-host-govern/tests/*.test.ps1` 全套 rc=0（catalog 校验 / clean 四机制 / migrate 三机制 / 风险门 / 产物 schema / 进程纪律），零失败、零错误；共享引擎 `pytest skills/_shared/tests -q` 全过；计数如实计入 `summary.json` |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量（共享引擎 + 守卫）rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` 均 exit=0；`skills/` 与 `.opencode/skills/` 副本 SHA256 全等 |
| 端到端 × 项目 | needed | 经标准入口实跑一轮 `clean`（`report-only`）真机执行：`dev-notes/host/<hostname>/` 产出 `result.json` + `<ts>.md` + `ledger.jsonl` + `suggestions.json` 四件套，`deleted` 字节为 0（只读档位不删除）；e2e 证据落 `dev-notes/test-reports/*/latest/e2e/summary.json`，`code_fingerprint` 与当前树一致 |

## 覆盖取舍

- **不变量必须有反向断言**：系统域禁裸删、deny-list 地板、删前年龄复验、`high` 默认只建议、迁移目标在源子树内必须拒绝——每条都配一条「构造越界输入 → 断言被拦」的用例。只测正向会漏掉「护栏没接上」这种最贵的回归。
- **e2e 取 `report-only` 而非 `apply`**：本 change 的 e2e 义务是「能力在真实主机形态下可运行且产物齐备」，不是「验证删除正确」——删除正确性由 unit 层的 fixture 断言覆盖，真机删除不可逆且不可重复，作为常规验证手段不成比例。
- **静态检查不计入测试计数**：`catalog` TSV 的表结构校验、`check_norms.py`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`openspec validate` 属「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 记入 `report.md` 附加检查，不计入 `summary.json` 计数桶。
- **不设软豁免**：三层全 `needed`。本 change 是删除类能力，自证时走捷径等于宣告「这条通道以后也可以抄」。

**最后更新**：2026-11-01 ｜ **版本**：1.0
