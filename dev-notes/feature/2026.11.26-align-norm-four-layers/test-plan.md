# 迭代测试计划：align-norm-four-layers

- 分支：feature/align-norm-four-layers
- 批次：2026.11.26

## 覆盖取舍

- 本迭代是「模型 + 送达 + 机械面」三面变更：模型面（R-1/R-2）由确定性 checker 全覆盖，单测成本低、收益高 → unit 必做；机械面（R-6）的判定面就是六检查器 + `openspec validate` 本身，作为系统级套件先于实现锁定 → systest 必做；送达与迁移（R-3/R-4/R-5）属破坏性行为变更，夹具演练是唯一能证明「幂等 + 零丢失」的手段 → e2e 必做。
- 文档面（R-7/R-8）不单独设层：`check_docs` 已在 systest 套件内，文案正确性由收口断言汇总复核。
- 不做：目标机部署类 e2e（本迭代零工作负载、无 deploy 面）；性能与回归压测（无运行时行为变更）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "CLI 迁移逻辑与 checker 选区有行为变更，单测随实现落地（cli 119 + 共享 692 全绿，含迁移 2 个新用例）"
  - layer: systest
    stance: needed
    reason: "六检查器全套 + openspec validate 是本次收口断言的判定面，全绿为准出前置"
  - layer: e2e
    stance: needed
    reason: "存量迁移属破坏性变更，夹具演练证明幂等与零丢失（旧布局 → plan → apply → 二次 actionable=0）"
```

## 通过标准

- unit：`cli` 全部单测退出 0（含 `deployProjectNormDir` / `planNormMigration` / `applyNormMigration` 用例）；`pytest skills/_shared/tests` 全部通过（含 check_norms / ref_direction / declaration fixture 修正后的用例）
- systest：六检查器逐个 exit 0 —— `check_norms`（errors=0）/ `check_norm_map`（48 件成员一致）/ `check_core_snapshot`（19 件对拍）/ `check_skill_contracts` / `check_docs` / `check_skill_copy_sync`；`openspec validate align-norm-four-layers` exit 0

  > 更正（2026-12-09）：本行把六检查器写在 systest 层标准位，与该层实际证据（29 个正交 shell 套件，`dev-notes/governance/20261126-142045/evidence/systest/andops/summary.json`）不符；检查器结果实际落在 apply 期 `test-reports/closeout-assertions.md`，无指纹绑定。新口径见 `norms/flow/AGENTS-test-flow.md` §1.1「通过标准以证据根可寻址判据陈述」与 §2.4（检查器归 `static_checks` 证据面）。正文不改（事实记录）。
- e2e：夹具项目（旧布局 + 已改副本）迁移后：已改件落 `norms/project/` 内容逐字节相同、未改件与基线删除、`norms/business|defaults/` 目录消失、二次计划 actionable=0；五项收口计数（归属冲突 / 断链 / 旧层名 / 缺元数据 / 幽灵脚本）均为 0（见 `test-reports/closeout-assertions.md`）

  > 更正（2026-12-09）：本行把 e2e 标准定为夹具迁移演练，该轮实际执行为部署域全动词演练（build→up→check→smoke→recycle×2→entry-contract，见准出报告步骤 9）；迁移幂等证明由 apply 期断言与 cli 单测承载，无层证据根。e2e 证据本轮起增 `timing` 与 `steps`（判据 `norms/flow/AGENTS-test-flow.md` §1.2）。正文不改（事实记录）。
