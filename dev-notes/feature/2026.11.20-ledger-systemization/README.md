# 迭代：ledger-systemization（台账系统化裁决批）

## 范围

- 3 个 change 同树：`ledger-event-store`（D-27 事件面主件，吸收 F-68 / F-73 / F-76 / D-12 / F-119）、`ledger-query-dispatch`（D-11 + D-15 查询 / 受理 / 复发面，硬依赖主件）、`repo-volume-budget`（D-26 体积预算 + raw 外置，与主件并行无冲突）。
- 改动面：`skills/_shared/scripts/ledger/ledger.py`（+ append / render / query / stats / accept）、两本台账 checker、`dev-notes/ledger/events/` 与 `dev-notes/raw/manifest.jsonl` 两个新数据面、收口与治理 skill 的台账写路径指针、`agents-defaults.yaml` 体积段、治理报告模板分项、存量迁移（两本 md → 事件流；raw 41 件外置）。

## 说明

- 裁决定案（2026-11-20，本会话与人共同裁决）：存储形态 = 仓内 append-only JSONL 事件源 + 生成投影；raw 证据外置 `~/.andops/evidence/` + manifest 哈希；三条默认 = 软预算监控先行、[禁止] 历史重写、`changes/archive` 不动。
- 批次派发：本会话于 2026-11-20 锁定九条（D-27 / D-26 / D-11 / D-12 / D-15 / F-68 / F-73 / F-76 / F-119，台账提交 `3dcb3bea`，已推送 `origin/master`），按 `ledger-standards.md` §八批次形态建单树（F-115 冲突同 reclaim 迭代口径处理）。
- **F-68 实时复现记因**：锁定编辑期间并发会话登记 F-120（`aa30a266`）并派发组 B（F-55 / F-56 / F-90 / D-21 → `article-quality-overhaul`，`16e93005`），本会话 F-68 / F-73 / F-76 三处 edit 被整文件提交裹挟入库——内容正确、提交归属错位，已在 `3dcb3bea` 提交正文记因；该事件为 `ledger-event-store` 必要性的直接实证。
- 闭集 / 规范面基线约束：`AGENTS-test.md` 闭集文本修订与 lifecycle B 表动作面两项**等待 reclaim 批次归档后的基线**，本迭代内分别以 `repo-volume-budget` tasks 4.4 与 F-73 记因承载，不抢在途文件。
- 证据寻址默认落本目录 `test-reports/`。

**批次**：2026.11.20
**change 清单**：ledger-event-store, ledger-query-dispatch, repo-volume-budget, exempt-legacy-iterations-from-triad-gate
**内容面**：mixed
**分支**：feature/ledger-systemization

**最后更新**：2026-11-21
**版本**：0.2
