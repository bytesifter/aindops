# 迭代测试计划：open-ledger-sweep

- 分支：feature/open-ledger-sweep
- 批次：2026.12.13

## 覆盖取舍

- R-1（pin-doc-footer-semantics）：规范语义修订 + 文档页脚 bump，无代码 / checker 行为面：验证以仓库守卫机械回归（七项守卫全 rc=0）与文档核对（norm-map 主题行零改动、C1 判据读法复核）承载，不建测试设计正文
- **批级覆盖取舍（2026-12-13 增补）**：本批验证面 = norms / defaults / 契约 / 映射面（七守卫 + 台账双 checker 机械回归承载）+ 引擎与脚本（ledger.py pytest 全量 969 含新增 8 用例、tag_closeout pytest 37 含新增 16 用例）+ CLI 代码面（node --test 150/150 含新增 solidify 19 用例 + 真实登记表 dry-run 零写入冒烟）+ 实跑对拍（tree_view 孤立候选 29→0、footer 复核表 34 篇差值归零、tag 对拍 46→41 差集恰为词面漏检 5 条 +0、L2 探针 finding 3→0）；逐 change 判据见 requirements.md 判据摘要，实施期验证记录见本目录 test-reports/（14 份）

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本批新增并全绿：CLI 19 用例（固化档六场景 + 参数面 + --all 批量）、ledger 引擎 8 用例（显式关联键 / 空依据 finding / 终态注记通道）、tag_closeout 16 用例（主干一阶父链两分支 + 降级 + 词面扩展）；证据 = 迭代 test-reports + pytest 969/37 + CLI 150/150 输出，qualify 收证兑现；确认人：会话用户 2026-12-13（指令：需要完整测试验证）"
  - layer: systest
    stance: needed
    reason: "会话用户指令：需要完整测试验证（2026-12-13）——全量 shell 套件与 checker 面回归覆盖规范 / defaults / 契约 / 映射守卫面（九守卫 + 台账双 checker 已在实施收口全绿，qualify 复跑收证）；确认人：会话用户 2026-12-13"
  - layer: e2e
    stance: needed
    reason: "会话用户指令：需要完整测试验证（2026-12-13）——部署域全动词演练回归（本批含 cli/src 代码面与规范面变更，经完整链路验证 build→up→check→smoke→recycle→entry-contract）；确认人：会话用户 2026-12-13"
```

## 通过标准

- R-1：根 `AGENTS.md` §六.2 判据句与 change design D2 逐字一致；`AGENTS-docs.md` §1.4 同源对齐句与 D3 一致且排除闭集未复述；两文件页脚 bump；七项守卫全 rc=0；norm-map 零改动；C1 判据读法复核成立
- **批级通过标准（2026-12-13 增补）**：九守卫（check_norms / check_norm_map / check_bom_free / check_skill_contracts / check_docs / check_skill_copy_sync / check_core_snapshot）+ 台账双 checker（check_issue_ledger / check_demand_backlog）全 rc=0；pytest（_shared 969 + audit 37）绿；CLI node --test 150/150；requirements 判据摘要 R-1..R-9 逐条成立；master 侧收口注记（D-06 / D-20）在位已推送
