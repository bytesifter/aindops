# 迭代测试计划：deploy-entry-family

- 分支：feature/deploy-entry-family
- 批次：2026.11.27

## 覆盖取舍

- **unit 面覆盖面最广**：本轮全部行为改动都落在入口脚本与契约测试本身，`deploy/tests/entry-contract.test.sh` 的离线组能用假 kubectl / 假 curl 把 R-1..R-5 的判据全部断言掉（组 (14)/(22)/(23)/(24)/(25)），成本低、信号直接；本机无 kubectl 也能跑，故作为主验证面。
- **systest 面覆盖规范与检查器回归**：本轮改了 `norms/flow/AGENTS-deploy.md`、`norms/flow/governance-standards.md`、`norms/agents-defaults.yaml` 与取值键，`check_norms.py` 的行为回归在共享 pytest 套件里；该面必须在目标机 ns 内以共享 runner 执行，才是可入库的证据。
- **e2e 面覆盖真机链路**：R-1 的 `--iteration` 实跑、R-4 的 `prune --scope ns --dry-run`、R-5 的 `prune --scope images --dry-run` 只有在带 kubectl / registry 的目标机才有判定对象；另有部署域全动词演练（build → up → check → smoke → recycle ×2）验证入口自身未被打断。
- **取舍**：不做纯本地「跳过在线层」的一刀切——离线层给行为判据，在线层给环境事实，两者不互相替代；本机缺 kubectl 的事实由「离线全绿 + 在线层记 not_executed」显式留痕，[禁止] 以离线结果冒充在线通过。
- **风险提示**：`prune --scope ns` 的活跃性守卫在并发契约轮下才显价值，本地桩只证逻辑分支，真机需在有一轮契约测试并行时观察一次（列入 e2e 观察项，不阻断）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本轮行为改动集中在入口脚本与契约套件，离线契约组（组 14/22/23/24/25/26/27）给出可判据；目标机 andops 755 / cli 120 pass 实跑验证"
  - layer: systest
    stance: needed
    reason: "改动了 norms/ 三件与新增取值键，共享套件（含 check_norms 行为回归）须由目标机 ns 内共享 runner 承载入库；29 套件实跑通过"
  - layer: e2e
    stance: needed
    reason: "部署域全动词演练（build→up→check→smoke→recycle×2→entry-contract）是入口自身不被打断的唯一整链证据；本轮实跑通过，且 --iteration / prune 两条真机实跑均在其内"
```

## 通过标准

- **unit**：`bash deploy/tests/entry-contract.test.sh` 退出 0，汇总行 `fail=0`；组 (14-i..m)、(22-a..f)、(23-a..d)、(24-a..f)、(25-a..f) 全部 PASS；总计数不低于 `pass=344`。
- **systest**：目标机经入口 `test --layer systest` 产出 `summary.json`，`status=pass`，`counts.failed=0`；同轮 `check_norms.py .` rc=0（11 条既有 advisory 与 master 基线同数，不新增）。
- **e2e**：目标机经入口 `test --layer e2e` 的部署域全动词演练 rc=0（build → up → check → smoke → recycle ×2）；另需三条实跑留痕——`test --layer static --branch <无关分支> --iteration <本迭代目录>` 证据落本迭代且 ns 仍由分支派生；`prune --scope ns --dry-run` 候选清单与存量核对；`prune --scope images --dry-run` 在无候选时输出 `not_applicable`、有候选时不发 DELETE。
