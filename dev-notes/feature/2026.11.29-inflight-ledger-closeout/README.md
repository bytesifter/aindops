# 迭代：inflight-ledger-closeout（2026.11.29）

台账写链与在途闭环批：把「台账说在途、载体已回收」的死链、写链推送缺口、以及两个已归档 change 遗留的 13 条门槛余项，一次收敛到可执行、可复核的形态。

- 承载 3 条 change（见页脚清单）：各自 proposal / design / tasks 已就绪，specs 按项目约定 `skip_specs` 跳过。
- 批内顺序：`fix-inflight-carrier-closure` → `wire-ledger-push-after-append`（两条同改 `skills/_shared/scripts/ledger/ledger.py`，[必须] 顺序 apply，禁止并行改同一文件）；`carry-closeout-threshold-tasks` 独立（改标准与文档面，不碰引擎）。
- 证据寻址默认落本目录 `test-reports/`（由准出阶段产出）；目标机运行级批与 9.2 演练在此之外执行（判据与落点见各 change 的 design / tasks）。
- 内容面取 `code`：引擎 `skills/_shared/scripts/ledger/ledger.py`、台账操作标准与 skill 义务段、`norms/flow/governance-standards.md`、`docs/reference/contracts/evidence.md`。
- 台账承接：F-184 / F-176 / F-65（锁定提交 `f5f437f7` / `4b9dede5` / `410d3e70`，已推送 `origin/master`）。

**批次**：2026.11.29
**分支**：feature/inflight-ledger-closeout
**change 清单**：fix-inflight-carrier-closure, wire-ledger-push-after-append, carry-closeout-threshold-tasks
**内容面**：code

**最后更新**：2026-11-29
**版本**：0.1
