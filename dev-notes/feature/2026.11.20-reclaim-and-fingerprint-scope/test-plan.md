# 迭代测试计划：reclaim-and-fingerprint-scope

- 分支：feature/reclaim-and-fingerprint-scope
- 批次：2026.11.20

## 覆盖取舍

- 指纹排除面（引擎 + 单测 + 规范正文）已随 change 撤出并回退至 master 基线；本迭代代码面仅剩会话删除通道的契约与标准面改动，由既有契约守卫单测覆盖，回归成本低。
- 无服务面、无部署面行为变化（本项目零工作负载），systest / e2e 不激活；会话删除与回收演练属执行动作，由本迭代在 master / 目标机侧手工跑并留痕，不构成自动化测试层。
- 覆盖映射：R-3 / R-4 / R-5 → 标准契约守卫（`check_skill_contracts.py`）与既有单测（`test_session_ops_wiring.py`）+ 报告字段核对；R-6 / R-7 / R-8 → 演练报告判据与台账关闭依据核对。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "会话删除通道改动有可断言判据：`test_session_ops_wiring.py` 覆盖 delete-session 行、tidy 归档/删除义务与契约一致性，回归可机械核对"
  - layer: systest
    stance: not_needed
    reason: "无系统内服务行为变化：改动为脚本纯函数、skill 标准文本与契约指针，无交互面"
  - layer: e2e
    stance: not_needed
    reason: "无部署面行为变化（零工作负载）；回收演练与会话删除为执行动作，由 tasks 2/3 手工执行并留痕于治理报告"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿（含 `test_session_ops_wiring.py` 对 delete-session 行与 tidy 义务的断言）。
- 守卫：`check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全 rc=0。
- 演练（对应 R-6 / R-7 / R-8）：9.2 三条判据逐条满足；治理报告四态账与逐条 `path` / `proof` / 尖端 SHA 齐备；F-38 关闭依据可指认（报告路径 + 日期 + 实测对象数）。
- 台账：关闭后 `check_issue_ledger.py` rc=0，F-38 行不在开放表。

**最后更新**：2026-11-21
**版本**：0.2
