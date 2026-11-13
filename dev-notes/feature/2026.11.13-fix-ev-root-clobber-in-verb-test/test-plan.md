# 迭代测试计划：fix-ev-root-clobber-in-verb-test

- 分支：feature/fix-integration-evidence-integrity
- 批次：2026.11.13

## 覆盖取舍

- 修复面 = 入口 bash 编排一行 + 契约断言：systest（契约套件）直判 (14-g)/(14-h)；e2e 演练守入口全动词零回归；unit 层（pytest 被测面）本轮零变更——声明 not_needed。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "修复面为入口 bash 编排（deploy.sh verb_test 一行），python 被测面（skills/_shared）零变更；pytest 全量回归随守卫跑但不构成本轮语义义务"
  - layer: systest
    stance: needed
    reason: "契约 (14-g) 链路断言与 (14-h) 形态守卫是本修复的直接判定面"
  - layer: e2e
    stance: needed
    reason: "deploy.sh 行为变更须过全动词演练零回归"
```

## 通过标准

- R-1（systest）：契约 (14-g) PASS（链路钉住）+ (14-h) PASS（形态守卫）；契约套件 `fail=0`。
- R-2（systest）：同上 (14-h) 断言常绿（回潮即红已由套件承担）。
- e2e：全动词演练 rc=0（集群段目标机跑）。
