# 迭代测试计划：open-ledger-sweep

- 分支：feature/open-ledger-sweep
- 批次：2026.12.13

## 覆盖取舍

- 本 change（pin-doc-footer-semantics）为规范语义修订 + 文档页脚 bump，无代码 / checker 行为面：验证以仓库守卫机械回归（七项守卫全 rc=0）与文档核对（norm-map 主题行零改动、C1 判据读法复核）承载，不建测试设计正文。覆盖 R-1。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本 change 不改 checker 与审计脚本、无代码改动，unit 层无判定对象；确认人：会话用户 2026-12-13"
  - layer: systest
    stance: not_needed
    reason: "aindops 零工作负载、无部署面变更，系统测试不适用；规范一致性由七项守卫回归覆盖；确认人：会话用户 2026-12-13"
  - layer: e2e
    stance: not_needed
    reason: "纯规范文本与页脚变更、无端到端场景；判据读法语义由 C1 引擎实跑（footer_freshness.py 候选 29 条与 proposal 预期一致）+ fbcbeb73 例回看复核承载；确认人：会话用户 2026-12-13"
```

## 通过标准

- R-1：根 `AGENTS.md` §六.2 判据句与 change design D2 逐字一致；`norms/core/AGENTS-docs.md` §1.4 同源对齐句与 D3 一致且排除闭集未复述；两文件页脚 bump（4.19→4.20 / 3.17→3.18）；七项守卫（check_norms / check_norm_map / check_bom_free / check_skill_contracts / check_skill_copy_sync / check_docs / check_trigger_load）全 rc=0；norm-map 零改动；C1 判据读法复核成立
