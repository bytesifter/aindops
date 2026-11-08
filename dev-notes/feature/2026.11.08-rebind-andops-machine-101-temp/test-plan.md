# 迭代测试计划：rebind-andops-machine-101-temp（临时改绑回 101）

- 分支：feature/rebind-andops-machine-101-temp
- 批次：2026.11.08

## 覆盖取舍

本迭代为**声明面配置变更**（改指针 + 文档），行为面 = 指针取值、声明面自洽、声明面消费路径在目标机的动态可达。需求覆盖映射：R-1 → unit + systest + e2e（声明面消费路径全链实证）；R-2 → 不产测试义务（文档四要素，判据为与 change design 决策一致性核对，归一致性核对步留痕）；R-3 → unit + systest + e2e（套件全绿即其验收判据本体）。

三层全激活：unit（含 entry-contract 契约矩阵与 deploy/tests，覆盖入口对声明面的读法）与 systest（含 `addressing.test` 机器寻址清单核对——`<HOST>.nip.io` 派生、缺位 fail-closed，是声明面消费路径的最直接对账）是声明面变更的强相关层；e2e 全动词演练提供改绑后 101 集群上 build → up → check → smoke → recycle ×2 的全链可用性实证（过渡期首改绑，全链一次到位）。权衡：不裁剪任何层——三层在 apply 阶段已全绿（指纹 `1fc10f18`），qualify 合入 master 后按「取证后材料变更即重跑」取合并后终态指纹证据，成本可承受。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: ""
  - layer: systest
    stance: needed
    reason: ""
  - layer: e2e
    stance: needed
    reason: ""
```

## 通过标准

- unit：经入口 `test --layer unit` 在 101 目标机执行，双被测单位（andops / cli）status=pass、failed=0，证据落 `dev-notes/2026.11.08-rebind-andops-machine-101-temp/test-reports/latest/unit/<单位>/`
- systest：经入口 `test --layer systest` 在 101 目标机执行，全部套件 rc=0（含 addressing 机器寻址清单核对全过），证据落 `latest/systest/andops/`
- e2e：经入口 `test --layer e2e --env test` 在 101 目标机执行，全动词演练（build → up → check → smoke → recycle ×2 → entry-contract）七步 pass，证据落 `latest/e2e/`
- 三层证据与 static（shell-syntax rc=0）绑定**同一合并后代码指纹**；机器域前置：101 探底裁决不阻塞（存量债务两条记观察项，不在本迭代修复）

**最后更新**：2026-11-08
**版本**：1.0
