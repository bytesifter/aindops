# 迭代需求：inflight-ledger-closeout

- 分支：feature/inflight-ledger-closeout
- 批次：2026.11.29

## 需求清单

- R-1 台账承接载体四态可判定（`live` / `dangling` / `stale` / `legacy`），两个在途派生入口共用单一实现。
- R-2 派发取数按有效在途口径：候选 = `待修` / `待立项` ∪ `stale` 行，`stale` 带 `carrier_state` 与理由、保留原状态。
- R-3 `stale` 行出口以机械建议给出（承接 change 已归档 → `close`，未归档 → `redispatch`），引擎不写台账。
- R-4 legacy 承接只减不增：`dispatch` 写入口拒收 `承接: 历史…`，存量行单列成一次性收尾清单。
- R-5 `parallel` 在途侧按 `live` ∪ `dangling` 组批，`dangling` 批次带 `tree_missing`，`stale` / `legacy` 不计。
- R-6 台账写链自担推送：`append` 在提交后执行 `push`，结果五档可判（`pushed` / `deferred` / `skipped_nothing_to_push` / `skipped_no_upstream` / `skipped_by_request`），可见性失败不回退。
- R-7 写链标准与指派方措辞写实：取数判据、推送执行者与落库验收成文，`and-workitem-dispatch` 与 `and-feature-admit` 只留指针。
- R-8 归档门槛余项 13 条逐条定界（本地可收口 / 目标机运行级 / 交治理轮），判定表为唯一现状口径。
- R-9 治理侧 `prune` 调用点写实为真实命令形态，保留「入口不可用 → 记原因」降级分支。
- R-10 文档映射与指针审计：活跃面旧路径零命中，变更-文档映射权威更正为 `./norms/flow/AGENTS-docs-flow.md` §二。
- R-11 运行级批、9.2 演练与 9.4 台账处置只登记承接（清单 / 草稿交付），不伪造执行。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 F-184 评分 64 / P1：死链永久占用取数名额（7 行实测），且三条 P1 项因此进不了候选 |
| R-2 | P1 | 同 F-184：候选口径是「死链出局」的唯一机械出口，取数结论不可复核的根因 |
| R-3 | P1 | 同 F-184：出口建议决定 5 条 stale 是重派还是关闭，判断材料必须机械给出 |
| R-4 | P1 | 同 F-184：2 条 legacy 是静默死链来源，只减不增才能止住复发 |
| R-5 | P1 | 同 F-184：`parallel` 在途侧失真的直接原因（路径集为空 → `undeclared`） |
| R-6 | P2 | 台账 F-176 评分 48 / P2：远端可见性悬在调用方记忆（14 笔提交滞留实录），但不损坏台账事实 |
| R-7 | P2 | 同 F-176：文实两挂（标准说推送、引擎没做）属规范可复核性问题，代价中等 |
| R-8 | P1 | 台账 F-65 评分 62 / P1：「归档即遗忘」的 13 条欠账无承接，现状与口径已分叉 |
| R-9 | P1 | 同 F-65：13 条里唯一的实现缺口（治理侧 `prune` 命令形态零命中） |
| R-10 | P1 | 同 F-65：指针漂移使审计与映射结论不可复核 |
| R-11 | P1 | 同 F-65：运行级项与演练若不登记承接就会再次失联；[禁止] 记为「已实现」 |

## 判据摘要

- R-1：`pytest skills/_shared/tests/test_workitem_ledger.py -q` 中四态断言与「两入口同构」断言通过。
- R-2：`dispatch-plan` 输出中 5 条 stale 行出现在 `candidates` 且带 `carrier_state: "stale"` 与原状态；同一输入两次输出逐字节相同。
- R-3：`stale_in_flight` 5 条均为 `redispatch`、`legacy_in_flight` 2 条均为 `close` 且 `archive_path` 命中归档目录。
- R-4：`ledger.py append` 对 `承接: 历史…` 的 `dispatch` 事件返回 rc=1 且台账未落盘；正常承载行不受影响。
- R-5：`parallel.in_flight` 仅含 `live` / `dangling` 批次（实测 3 批）、`stale` / `legacy` 不出现；`dangling` 批次 `tree_missing=true`。
- R-6：`pytest skills/_shared/tests/test_ledger_push.py -q` 7 例通过（含 non-FF `deferred` 不回退、无 upstream 跳过、`--no-push` / 环境变量关停）。
- R-7：`check_skill_contracts.py` 与 `check_norms.py` rc=0；标准文本可检出 `skipped_no_upstream` 与 `deferred`，SKILL 只出现指针句。
- R-8：判定表 13 行每行「现状证据」行号可达 / 文件存在（对拍表 13/13 通过）。
- R-9：`prune --scope` 在 `norms/flow/governance-standards.md` 与 `skills/and-env-tidy/SKILL.md` 各命中 1 处；旧措辞「入口未暴露」零残留。
- R-10：活跃面 `Select-String 'docs/architecture/contracts/evidence'` 零命中；`check_docs.py .` rc=0；三件 change 工件的映射引用均指向 `AGENTS-docs-flow.md` §二。
- R-11：目标机批清单与 9.2 演练前置清单落 `test-reports/threshold-carry-plan.md` §5 / §6；`Select-String '演练完成'` 无阳性宣称（命中处均为否定句）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（本仓内部引擎 / 规范 / skill 措辞变更；未改 `deploy/` 入口契约） | 否 | 无 |
