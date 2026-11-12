# 迭代测试计划：fix-recycle-snapshot

- 分支：feature/fix-recycle-snapshot
- 批次：2026.11.12

## 覆盖取舍

- 本轮改动同时触及入口脚本、共享引擎测试、skill 标准与规范文本：入口行为变化只能由**契约测试**（离线确定性桩）与真集群三层验证共同覆盖，故 `unit` / `systest` / `e2e` 三层全表态 `needed`。
- `unit` 覆盖 `skills/_shared/tests`（判据函数与台账，对应 R-1 / R-3）与 `cli`（分发面回归，对应 R-4 / R-5 / R-6 的标准改动）；`systest` 覆盖 shell 套件（含入口契约矩阵，对应 R-2 / R-3）；`e2e` 覆盖部署域全动词链（对应 R-2 / R-7 的 `recycle` 幂等重入）——三者缺一无法证明「判据解耦不破坏既有契约」。
- R-7 的存量归零由治理报告 `dev-notes/governance/20261112-142700/` 的四态账留证，不另跑测试层。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本次改动触及 skills/_shared 判据与入口脚本，单元与契约测试是唯一能前置拦住回归的层"
  - layer: systest
    stance: needed
    reason: "入口契约矩阵（recycle 场景、async 无轮询、Job 持有期）在 systest 套件内执行"
  - layer: e2e
    stance: needed
    reason: "部署域全动词链需在真集群验证 recycle 幂等重入与 ns/域 GC 端到端成立"
```

## 通过标准

- unit：`test --layer unit` 两单位均 `status=pass`（andops / cli），`summary.json` 的 `code_fingerprint` = 本轮树指纹。
- systest：`test --layer systest` `status=pass`，含 `entry-contract.test.sh` 全绿（recycle 场景 5-a…5-j、async 无 `get job`）。
- e2e：`test --layer e2e` `status=pass`，`build → up → check → smoke → recycle×2 → entry-contract` 全链 rc=0。
- 门禁：合并门禁 `allowed=true`（G3 三层证据齐 + 三件套 + 迭代绑定）。
