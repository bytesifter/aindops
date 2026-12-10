# 迭代：clear-open-workitems（2026.12.10）

台账全量清理：把 F 册与 D 册全部开放项（原有 12 条问题 + 6 条需求，加上 2026-12-10 准入轮登记入账的 13 条发现）锁进同一迭代，按主题分组逐一修订或实现。

- 派发：`aind-workitem-dispatch` 于 2026-12-10 锁定 28 条（F 22 / D 6），台账提交已推送 `origin/master`（末笔 `a69d3682`）；worktree `.agents/worktrees/clear-open-workitems`，分支 `feature/clear-open-workitems`。
- 本迭代 20 change（台账「去向」/ dispatch 事件逐条对应）：`harden-ledger-entry-freshness`（D-51 + F-189 + F-190）、`unify-norm-link-base`（F-147 + F-178）、`refresh-norm-examples-and-footers`（F-148 + F-198）、`align-triad-reference-completeness`（F-199 + F-200）、`converge-glossary-term-admission`（F-192）、`align-norm-authority-surface`（F-193 + F-195 + F-196）、`align-technical-upstream-anchors`（F-194）、`fix-retired-ledger-and-schema`（F-197）、`harden-closeout-checkers`（F-191 + F-204）、`raise-cli-node-baseline`（F-156）、`make-ruleset-reproducible`（F-57）、`record-machine-preconditions`（F-13）、`record-local-test-rationale`（F-16）、`clarify-priority-checker-window`（F-37）、`trim-runs-volume-budget`（F-183）、`separate-templates-from-norms`（D-41）、`reassess-host-port-aaif`（D-30）、`reanchor-product-name`（D-43）、`budget-own-skill-surface`（D-45）、`add-local-private-layout-default`（D-49）。
- 台账外 3 条（不在 change 面，master 侧收尾）：F-201（5 个 complete change 未归档）、F-202（3 个 converge-* 空载体回收）、F-203（目标机可达性恢复后重跑 T2）。已登记入 F 册，处置落点在本迭代准入 / 治理轮，不以 change 承载。
- 暂缓提前复评：F-13 / F-16 / F-37 / F-57 / F-147 / F-148 六条原为「暂缓」，本轮按人指令全量清理，派发即解除暂缓（事件流可回溯原复议触发点）。
- 待裁决点（实施前置）：D-43 产品命名本体、D-30 host 端口与 AAIF 方向、D-41 模板 / 规范权威落点、D-45 skill 加载面预算线、D-49 注入档位、F-196 trigger 归属、F-156 Node 基线口径、F-57 规则集复现架构、D-51 freshness 四态口径——分别在对应 change 的 design 记裁决。
- 口径约束：台账写动作仍只在 master 侧（feature 侧只写「实施发现 + 待登记清单」）；证据寻址默认落本目录 `test-reports/`。
- 跨 change 同文件冲突：`norms/core/AGENTS-docs.md` 由 `align-norm-authority-surface` 与 `refresh-norm-examples-and-footers` 共同触碰；`skills/_shared/scripts/ledger/ledger.py` 由 `harden-ledger-entry-freshness` 单占；合并顺序按单 change 独立可合为准。

**批次**：2026.12.10
**change 清单**：harden-ledger-entry-freshness、unify-norm-link-base、refresh-norm-examples-and-footers、align-triad-reference-completeness、converge-glossary-term-admission、align-norm-authority-surface、align-technical-upstream-anchors、fix-retired-ledger-and-schema、harden-closeout-checkers、raise-cli-node-baseline、make-ruleset-reproducible、record-machine-preconditions、record-local-test-rationale、clarify-priority-checker-window、trim-runs-volume-budget、separate-templates-from-norms、reassess-host-port-aaif、reanchor-product-name、budget-own-skill-surface、add-local-private-layout-default
**内容面**：mixed

**最后更新**：2026-12-10
**版本**：0.1
