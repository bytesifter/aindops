# 迭代测试计划：workitem-object-model

- 分支：feature/workitem-object-model
- 批次：2026.11.24

## 覆盖取舍

本轮改动面 = 台账引擎与四册守卫（`skills/_shared/scripts/ledger/ledger.py`、`skills/_shared/tests/check_{milestone,task}_ledger.py`、`test_*.py`）+ 四 skill 契约文本 + `norms/AGENTS-docs.md` / `AGENTS-openspec.md` / `agents-defaults.yaml` + `docs/reference/objects.md`，**不触碰 `deploy/` 与入口脚本**。

- 单元层（R-1 / R-3 / R-6 / R-7 / R-8 / R-9 / R-10）：引擎是纯函数 + 事件流重放，改动全部可在 `pytest skills/_shared/tests` 内以临时仓库（tmp_path）夹具覆盖；判据（册遍历、retype 往返、T 排除、路径抽取、三态判定、payload 读回）都是可断言的机械行为。
- 系统内层（R-2 / R-5 / R-6 / R-11 / R-12）：四册 checker + `precommit` + `check_norms` + `check_skill_contracts` + 指纹排除面 par区对拍，属仓内跨文件一致性；用命令 rc 判定，不需目标机。
- 端到端层（R-12 规范裁决的批次树形态 + 全链路）：`deploy.sh` 演练链未被改动，但项目义务恒含 1 份 e2e；以「入口契约 + 演练链在改动树上跑通」作为回归判据，验证规范改动未破坏收口链实际执行。

## 分层表态

> 已确认（2026-11-24，用户裁决）：三层均 `needed`；理由见下表。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎与四册 checker 改动均可在 pytest 内机械断言（本轮新增 35 项用例）"
  - layer: systest
    stance: needed
    reason: "跨文件一致性面（四 checker / precommit / check_norms / 契约守卫 / 指纹排除面 par区对拍）需命令级 rc 判定；项目义务含 1 份 systest"
  - layer: e2e
    stance: needed
    reason: "项目义务恒含 1 份 e2e；规范裁决直接服务收口链，需以演练链回归确认未被破坏"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿（当前基线 677 passed；本轮新增 `test_dispatch_parallel.py` 12 项、`test_check_milestone_ledger.py` 8 项、`test_check_task_ledger.py` 7 项、`test_ledger_retype.py` 8 项）。
- systest：`python skills/_shared/scripts/ledger/ledger.py precommit --root .` rc=0（四册 checker 全绿）；`python skills/_shared/tests/check_norms.py .` rc=0；`python skills/_shared/tests/check_skill_contracts.py` rc=0（0 处命中）。
- e2e：`deploy.sh` 演练链在改动树上通过（`test --layer e2e` 或等价演练步），`summary.json` status=pass；无镜像产出（零工作负载项目）。
