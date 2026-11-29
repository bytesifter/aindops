# 台账关闭依据草稿（change carry-closeout-threshold-tasks · 交 master 侧执行）

> [禁止] 在本 feature 树写台账（`dev-notes/issues.md` 与事件流只由 master 侧单写者改）。
> 本文只是**草稿与依据清单**，执行方 = master 会话经 `and-workitem-close`（关闭）或 `ledger.py append --event`（`update` 事件，改列）。

## 1. F-65 关闭依据（`dev-notes/issues.md:30`）

- **一句话**：归档后 13 条门槛项无承接 → 本 change 已定界、可收口项落地、运行级项与演练给出承接批与触发点。
- **关闭依据（change / commit）**：`carry-closeout-threshold-tasks`（归档 `openspec/changes/archive/<归档日期>-carry-closeout-threshold-tasks`，merge `<收口 merge SHA>`）+ 判定表（`openspec/changes/carry-closeout-threshold-tasks/design.md` §D1）+ 本地守卫与运行级批清单（`dev-notes/feature/2026.11.29-inflight-ledger-closeout/test-reports/threshold-carry-plan.md`）。
- **关闭日**：`<归档日>`（YYYY-MM-DD）。
- **口径声明**：归档 change（`2026-11-16-closeout-reclaim-channel` / `2026-11-16-closeout-evidence-prevention`）的 `tasks.md` 不回勾（历史冻结）；完成状态以判定表为准——[禁止] 记为「已实现」而无验收证据。

## 2. F-36 / F-46 行号漂移（`update` 事件，非关闭）

| 行 | 现「关闭依据」写的指针 | 当前真实位置（2026-11-29 实测） | 建议改法 |
|---|---|---|---|
| F-36（`issues.md:103`） | `deploy/deploy.sh:1564-1568`（含 Running pod 的 ns 拒收回）/ `:1636-1638`（`*/runner-*` 保留集） | 拒收回 `:2302`（`say "recycle ${ns}：不应删（目标 ns 含运行中 pod，拒收回）"`）；runner 保留集 `:2382`（`*"/runner-"*` 分支） | 关闭依据内两处以当前真实行号替换；`:1636-1638` 旧指针删除（现为 e2e 日志与 F-46 注释） |
| F-46（`issues.md:106`） | `deploy/deploy.sh:1299` | `:1639`（`env -u EV_ROOT -u EV_LATEST bash "${REPO_ROOT}/deploy/tests/entry-contract.test.sh"`） | 以 `:1639` 替换 `:1299` |

- 处置形态：`update` 事件（`stage=post-merge`），只改「关闭依据」列；事件历史保留原值即履历。
- 另：`docs/architecture/contracts/evidence.md`（归档 tasks 里的旧路径）**活跃面零命中**，无需修正；历史冻结不回改。

## 3. 关联行状态（本轮不改内容，仅记录）

- `F-38`（`issues.md:129`）已关闭，关闭依据含「9.2 活锁断开演练在真实对象上完成」+ 演练记录 `dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/drill-reclaim.md`；该记录 `path` 全为 `authorized`、落点非 §九 目录 → 9.2 的**运行级演练**仍按判定表第 7 行交治理轮。
- `F-51`（`:108`）/ `F-53`（`:197`）已关闭，本轮不涉及。
