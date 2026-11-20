# 迭代需求：ledger-systemization（台账系统化裁决批）

- 分支：feature/ledger-systemization
- 批次：2026.11.20
- 来源：三 change 工件（proposal / design / tasks）+ `master...HEAD` diff（af2eec39..2bbc44f2）

## 需求清单

| 编号 | 需求 | 来源 change | 验收锚 |
|---|---|---|---|
| R-1 | 台账事件面写入：`ledger.py append` 唯一写入口（schema 闭集 / 幂等键 / CAS 互斥 / 写入即提交，失败按偏移回退） | ledger-event-store | tasks 1.1-1.2；单测三态 + 提交两态 |
| R-2 | 台账只读投影：`render` 全量重放生成两本 md，checker 内嵌「投影 ≡ render(events)」全量对拍 | ledger-event-store | tasks 1.3 / 2.1；F-119 回归三层 |
| R-3 | 存量迁移守恒：md → 初始事件流（147 事件），四项对拍（编号集 / 行数 / 状态分布 / 评分记法） | ledger-event-store | tasks 3.1-3.2；dry-run 与正式迁移零 findings |
| R-4 | 台账查询与吞吐锚：`query` 五维过滤 + `stats`（开放数 / 月净增 / 在途 / 派发批次链） | ledger-query-dispatch | tasks 1.1-1.3 |
| R-5 | 在途派生事件源化：`derive_in_flight` 重放事件流（迁移 register 形态兼容），md 状态列降级为投影 | ledger-query-dispatch | tasks 2.1-2.2；本批九行锁定不漏候选 |
| R-6 | 受理判定：`accept` 四问（范围 / 理念 / 证据强度 / 在途同源）→ 四态 finding + 复发 lineage | ledger-query-dispatch | tasks 3.1-3.2；四态用例 + 复发用例 |
| R-7 | 拒绝落点：问题侧状态闭集扩「已拒绝(<change 或 理由>)」，reject 事件入索引段 | ledger-query-dispatch | tasks 4.2 |
| R-8 | raw 证据外置通道：zip 外置 + manifest 指针 + 解压回读哈希守恒（契约 raw-evidence-contract） | repo-volume-budget | tasks 1.1-1.3；外置单测四件 |
| R-9 | 存量外置迁移：44 件 raw 外置 + manifest + git rm（D-26 裁决 B1） | repo-volume-budget | tasks 3.1-3.2；verify 44/44 |
| R-10 | 体积预算软监控：四分项测量器 + defaults volume 段 + 治理报告「体积预算」小节（超线登记不阻断） | repo-volume-budget | tasks 4.1-4.2 |
| R-11 | 瘦身红线成文：[禁止] 历史重写冒充瘦身（governance-standards §四 + AGENTS-deploy §八指针） | repo-volume-budget | tasks 4.3 |

## 优先级

- 全部来自 D-27（81/P0）与 D-26（62/P1）裁决批，承接行已锁定（`3dcb3bea`）；迭代内不再分批。

## 判据摘要

- 引擎与 checker 判据：`skills/_shared/scripts/ledger/ledger.py`（append / render / query / stats / accept / migrate）+ 两本 checker 对拍；受理判据 `and-workitem-register/references/ledger-standards.md` §2.1；外置契约 `skills/_shared/references/raw-evidence-contract.md`；体积判据 `norms/agents-defaults.yaml` `volume` 段。

## 下游承接项

- `ledger-query-dispatch` 依赖 `ledger-event-store` 事件面（本批内已满足）；D-11 / D-15 台账行关闭归 admit 归档复核；`repo-volume-budget` tasks 4.4（闭集文本基线）等待 reclaim 批次归档、5.2（治理轮首测）下一治理轮执行——两者为显式外部触发点依赖。
