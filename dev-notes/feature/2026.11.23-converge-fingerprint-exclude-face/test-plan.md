# 迭代测试计划：converge-fingerprint-exclude-face

- 分支：feature/converge-fingerprint-exclude-face
- 批次：2026.11.23

## 覆盖取舍

- 覆盖 R-1 / R-2：记账面出树（排除行为）与单一权威（parity 守卫）。
- 本迭代改的是门禁判定器引擎与规范口径，风险集中在「判据被改错 → 后续所有门禁失真」：unit 层直改面（排除行为 / parity / 兜底路径）低成本高回归价值，全跑。
- systest 层为声明面激活义务（andops 单位）：契约 checker 套件在目标机 shared-runner 执行，本轮恰是门禁面改动，有直接回归价值。
- e2e 层不跑：零工作负载（deploy 空镜像清单、build 不产镜像、无用户场景），入口链由 static 检查（shell-syntax）覆盖；本轮不触 deploy/ 面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "test_units 声明 andops / cli 两单位，unit 层为义务层；本轮新增排除行为与 parity 用例，回归价值高"
  - layer: systest
    stance: needed
    reason: "test_units 已激活 systest=andops；本轮改门禁判定器与排除面口径，契约 checker 套件在 shared-runner 执行有直接回归价值"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目（deploy 空镜像清单、build 不产镜像、无用户场景）；入口链由 static 检查覆盖，本轮不触 deploy/ 面"
```

## 通过标准

- unit：`pytest skills/_shared/tests/test_worktree_merge_check.py` rc=0（127 用例），其中记账面 / parity 用例为直改面。
- systest：入口 `test --layer systest`（目标机 shared-runner）rc=0，证据落迭代 `test-reports/latest/systest/andops/`。
- static checks：`checks/shell-syntax` rc=0（声明面义务，随载体执行）。
- e2e：表态豁免（`not_needed` 非空理由），无证据义务。
