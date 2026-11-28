# 迭代测试计划：rebind-machine-115-entry-address

- 分支：feature/rebind-machine-115-entry-address
- 批次：2026.11.28

## 覆盖取舍

- 机械面（R-4）的判定面就是 `env-ready` 的 C2 读面，跑在 systest 的 shell 套件（`skills/*/tests/*.test.sh`）里，成本低、判定确定 → systest 必做。
- 声明面（R-1 / R-2）与规范面（R-3）无运行时行为变更，但项目声明面 `test_units` 为 `andops`（unit + systest）与 `cli`（unit）声明了 unit 层义务 → unit 必做（含本轮改动的 `skills/_shared/tests/` 同目录守卫集）。
- e2e 恒为项目一份（部署域全动词演练）；本轮改的正是「声明面 + 就绪读面」，用一次全动词演练证明部署域未被声明改动破坏 → e2e 必做。
- 不做：性能 / 压测（无运行时行为变更）；115 的 Ingress 切换（对仓迭代，不在本迭代范围）。
- 附带：`deploy/project.yaml` 声明的静态检查 `shell-syntax`（`bash -n`）不属表态段，随 `test --layer static` 执行。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "项目声明面 test_units 含 andops / cli 的 unit 层；本轮又改了 skills/_shared/tests/ 同目录守卫集，需确认未回归"
  - layer: systest
    stance: needed
    reason: "R-4 新用例属 shell 套件（skills/*/tests/*.test.sh），且 check_norms 等守卫面在 systest 内跑——本轮主证据"
  - layer: e2e
    stance: needed
    reason: "部署域全动词演练（零工作负载、成本低），验证本轮声明改动未破坏就绪读面 / 寻址核对"
```

## 通过标准

- unit：入口 `test --layer unit` 对 `andops` / `cli` 两单位退出 0（pytest 全绿 + cli `node --test` 全绿），证据 `latest/unit/<单位>/summary.json` status=pass
- systest：入口 `test --layer systest` 对 `andops` 退出 0（含 `env-ready-read-face.test.sh` 的 (9) 用例 PASS），证据 `latest/systest/andops/summary.json` status=pass
- e2e：入口 `test --layer e2e` 退出 0（build / up / check / smoke / recycle 全动词演练），证据 `latest/e2e/summary.json` status=pass
- static：`shell-syntax` 检查 rc=0，证据 `latest/checks/shell-syntax.json` rc=0
