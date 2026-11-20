# 迭代需求：batch-dispatch-and-ledger-close

- 分支：feature/batch-dispatch-and-ledger-close
- 批次：2026.11.20

## 需求清单

- R-1 批次派发：一次 dispatch 把 N 条台账项（可跨问题 / 需求两本）锁进同一迭代、同一工作树、同一分支，批次条数由人挑。
- R-2 取数全量展示：`dispatch-plan` 输出全部可派发项（按总分降序），`priority.pick_n` 只作推荐批次提示位，不截断。
- R-3 在途从台账派生：`in_flight` 由 `已派发` / `已立项` 行的 `承接:` 自动得出；承接的 worktree 不存在时记 anomaly，不静默当在途。
- R-4 承接记录严格化：`承接: <迭代>/<worktree>/<branch>` 三段 [必须] 非空且为真实值，占位值非法；存量 `承接: 历史…` 豁免。
- R-5 台账参与非必选：准出 / 准入只须工作树满足规范要求；台账存在承接指向本迭代的行时 [必须] 更新，不存在不阻断。
- R-6 关闭归口：admit 在归档后按承接反查并关闭（幂等、独立提交推送）；`and-workitem-close` 退为单件 / 手工通道。
- R-7 派发校验修复：`dispatch-verify` 按批次口径（`feat_dir` + `items`）校验，分支绑定断言按全 ref 匹配。
- R-8 判据与默认值口径同步：`AGENTS-priority.md` 取数句与 `agents-defaults.yaml` 的 `pick_n` 注释改为「全量展示 + 推荐提示位」。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 单件派发使 80 余条开口按轮排队；批次数是人挑，缺此能力台账永远消化不完 |
| R-2 | P0 | 与 R-1 同体：有上限则「人挑」不成立，取数会静默丢弃 |
| R-3 | P1 | 在途靠人手传参，实测传空等于手工断言「无在途」 |
| R-4 | P1 | 承接是占用记录的唯一权威，无严格格式则无法机械反查（R-6 依赖它） |
| R-5 | P1 | 现表述与「台账不参与门禁」自相矛盾，且手动建的树会无法收口 |
| R-6 | P1 | 关闭与归档事实长期不同步（F-96 派发两小时无 change 为活样本） |
| R-7 | P2 | 终态复核恒红的工具缺陷，顺手修 |
| R-8 | P2 | 规范-实现口径同步，防二次分叉 |

## 判据摘要

- R-1：`pytest skills/_shared/tests/test_workitem_ledger.py -q` 批次校验用例全绿；`dispatch-verify --feat-dir <名> --item <编号…>` rc=0。
- R-2：`dispatch-plan` 对真台账输出候选数 = 可派发项数（无「超出取数上限」理由），`recommended_batch` 存在。
- R-3：`derive_in_flight` 四态单测（合规 / 占位 / 历史 / 树缺失）全绿；真台账双跑 `anomalies` 为空。
- R-4：两本 checker 三段断言单测全绿，且对真台账 rc=0。
- R-5：`verify-standards.md` 与 `integration-standards.md` 表述一致；`check_skill_contracts.py` rc=0。
- R-6：admit 义务节含「归档后按承接反查关闭（存在时、幂等）」；`check_skill_contracts.py` rc=0。
- R-7：`dispatch-verify` 对已建且已绑定分支的真实树 rc=0（此前恒红）。
- R-8：`check_norms.py .` rc=0 且正文无「取前 N 条进入本轮」残留。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

**最后更新**：2026-11-20
**版本**：0.1
