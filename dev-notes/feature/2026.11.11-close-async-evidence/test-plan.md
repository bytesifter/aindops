# 迭代测试计划（2026.11.11 close-async-evidence）

- 分支：feature/close-async-evidence
- 批次：2026.11.11

## 覆盖取舍

- R-1 / R-2 / R-4 由 e2e 层的入口契约测试覆盖（`deploy/tests/entry-contract.test.sh`，e2e 演练末步在宿主侧执行；离线桩可跑）。
- R-3 由入口契约 `(12)` 组 + 真机 e2e 覆盖。
- unit 覆盖 `skills/_shared` 非回归；systest 为本轮既有义务层，未豁免（F-19 已登记，按实际结果记账）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "改动触及 deploy 入口判定与 skills 文本；unit 跑 _shared pytest 非回归"
  - layer: systest
    stance: needed
    reason: "本轮未豁免；systest 覆盖机器域 / 技能壳脚本，F-19 既存红按实际结果记账"
  - layer: e2e
    stance: needed
    reason: "入口契约 118 断言与全动词演练是本轮验收面"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿；入口契约 118 断言全绿。
- systest：本轮未豁免，按实际结果记账；失败即停，后续 e2e 记 `not_executed` 并写原因。
- e2e：若执行，`test --layer e2e` 六步通过，证据落 `latest/e2e/`（双文件）。
- R-1..R-4 的可验收判据见 `requirements.md` 判据摘要；R 项 → D 项 → 层覆盖链见 `design.md` 决策摘要。
