# 迭代测试计划：converge-ledger-delivery-chain

- 分支：feature/converge-ledger-delivery-chain
- 批次：2026.12.05

## 覆盖取舍

- 改动面（`git diff master...HEAD`）：6 文件 / +296 −0；分布 = `openspec/changes/deembed-ledger-doc-header-names/` 4、`skills/_shared/tests/` 1、`.dsh/skills/_shared/tests/` 1。
- 另有一笔不在分支 diff 内的 master 侧迁移提交 `b46b8ec9`（`ledger.py` 源 + `.dsh` 镜像 + `issues.md` + `tasks.md`，+12 −6）：本轮交付价值的一半在这里，验收须同时取证该提交。
- 程序面判定 `program`（`gate.paths` 含 `skills/`）；改动语义 = 台账模板文档头文案 + 新增守卫测试，零运行时行为变更。
- 覆盖对应：R-1 / R-4 → 静态面（`grep` + 四册投影哈希 + 常量注释）；R-2 → master 提交面（文件清单 / 推送状态 / 分支 diff 反向核对）；R-3 → 守卫测试（正向断言 + 注入反向验证）；R-5 → 全量 pytest 与既有守卫（投影对拍 / 旧名 / 镜像）。
- 本仓零工作负载（`deploy/` 空镜像清单）：systest / e2e 的被测单位与整项目证据经标准部署入口在目标测试环境取证。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "程序面判定 program（gate.paths 含 skills/）；unit 为义务层，跑 test --layer unit 并过 skills/_shared/tests 与既有守卫（投影对拍 / 旧名 / 镜像）（人判，确认人=用户，2026-12-06）"
  - layer: systest
    stance: needed
    reason: "从严口径：本轮触及 skills/_shared 引擎与分发副本，与 relocate-workbench-norm 先例同档；本仓零工作负载，证据经标准部署入口在目标测试环境取证（人判，确认人=用户，2026-12-06）"
  - layer: e2e
    stance: needed
    reason: "与 systest 同源从严保留；整项目一份 e2e 义务，接受该层证据成本（人判，确认人=用户，2026-12-06）"
```

## 通过标准

- **unit**：`test --layer unit` 在目标测试环境执行；`python -m pytest skills/_shared/tests -q` 全通过（当前基线 799 passed，含新增 2 条守卫用例）；三条既有守卫（`ledger.py precommit` / `check_skill_contracts` / `check_skill_copy_sync`）rc=0；证据 `summary.json` 的 `code_fingerprint` 与本迭代代码树一致。
- **systest**：`test --layer systest`；`aindops` 单位一份 `summary.json`，`status=pass`、`code_fingerprint` 一致、无单位缺失（份数对账）。
- **e2e**：`test --layer e2e`；整项目一份 `summary.json`，`status=pass` 且指纹一致。
- **静态检查**：声明的 `shell-syntax` 检查 rc=0，证据落 `test-reports/latest/checks/shell-syntax.json` 并与当前树指纹同口径。
- **反向核对**：把 `aind-env-tidy` 临时塞回 F 册 `doc_header` 时守卫测试必红；恢复后必绿（红 / 绿两段输出入准出报告）。

**最后更新**：2026-12-06
**版本**：0.1
