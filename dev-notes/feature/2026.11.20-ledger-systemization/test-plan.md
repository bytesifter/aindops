# 迭代测试计划：ledger-systemization

- 分支：feature/ledger-systemization
- 批次：2026.11.20

## 覆盖取舍

- 本迭代 = 纯标准库 Python 引擎 + 随包标准文本 + 数据迁移，无运行时产物（deploy/ 空镜像清单、零工作负载）。
- 单元层覆盖全部引擎动词与守卫面，对应需求项：R-1..R-7（ledger 引擎与投影，test_workitem_ledger.py）、R-8（外置工具，test_raw_evidence.py）、R-10（测量器与模板，test_governance_report_template.py + volume_report 实跑）；R-3 / R-9（迁移守恒）由迁移器守恒断言 + `raw_evidence verify` 承载；R-11（红线成文）由 check_norms + 内容面审计承载。
- 系统内 / 端到端层经入口对本仓的测试单元装配；本仓零工作负载、无目标机运行时对象，取舍依据 = `norms/AGENTS-test.md` 层义务 + deploy 声明面 `test_units` 装配结果（unit 先行，其余按声明面）。
- 证据指纹随 tasks 勾选失效的风险由 event-store 的排除面收敛（F-93 已并入在途 reclaim 批次，本批 tasks 勾选发生在其排除面裁决之前——如触发重验按 `reverify` 块执行）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "主体风险面是标准库引擎（append/render/query/stats/accept/migrate/外置/测量），pytest 全绿 + 四守卫即单元层覆盖；对应 R-1..R-10（2026-11-21 人确认）"
  - layer: systest
    stance: not_needed
    reason: "本仓零工作负载（deploy/ 空镜像清单），无 systest 测试单元可装配；入口判 not_applicable 留因（2026-11-21 人确认）"
  - layer: e2e
    stance: not_needed
    reason: "环境层无对象（零工作负载 + 空镜像清单）；环境层证据记 not_executed + 原因，不阻断闭环（2026-11-21 人确认）"
```

（唯一人确认点：三层表态待人口确认后写入——起草不代选。）

## 通过标准

- unit（R-1..R-8、R-10）：`python -m pytest skills/_shared/tests/test_workitem_ledger.py skills/_shared/tests/test_raw_evidence.py skills/_shared/tests/test_check_issue_ledger.py skills/_shared/tests/test_check_demand_backlog.py skills/_shared/tests/test_governance_report_template.py -q` 全绿（≥87 passed）；两本 checker + `check_skill_contracts.py` + `check_norms.py` + `ledger.py precommit` 全 rc=0；R-9 另经 `raw_evidence verify` 44/44。
- systest：按声明面装配结果——本仓零工作负载时经入口判 `not_applicable` 并留因。
- e2e：同上，环境层按声明面 `env` 判定（skip / 无运行时 → `not_executed` 记因）。
