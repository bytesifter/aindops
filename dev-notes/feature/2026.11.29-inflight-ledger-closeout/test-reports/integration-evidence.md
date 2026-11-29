# 集成验证证据：fix-inflight-carrier-closure

**change**：`fix-inflight-carrier-closure`（台账 F-184）
**迭代**：2026.11.29-inflight-ledger-closeout
**运行位置**：feature worktree `D:\code\andops\.agents\worktrees\inflight-ledger-closeout`（`feature/inflight-ledger-closeout`，HEAD `410d3e70`，与 master 同点；台账投影无改动）
**引擎入口**：`skills/_shared/scripts/ledger/ledger.py`（源）与 `.dsh/skills/_shared/scripts/ledger/ledger.py`（宿主镜像，`local_copy_sync` 同步后两处一致）
**日期**：2026-11-29

## 1. 任务 6.1 全量守卫

| 命令 | rc |
|---|---|
| `python skills/_shared/tests/check_issue_ledger.py .` | 0 |
| `python skills/_shared/tests/check_demand_backlog.py .` | 0 |
| `python skills/_shared/tests/check_skill_contracts.py` | 0 |
| `python skills/_shared/tests/check_skill_copy_sync.py .` | 0 |
| `python skills/_shared/tests/check_norms.py .` | 0（errors 0；warning 为既有基线） |
| `python skills/_shared/tests/check_bom_free.py .` | 0 |
| `python -m pytest skills/_shared/tests -q` | 0（**775 passed**，286.72s） |

## 2. 任务 6.2 真现场复算（`dispatch-plan` 三册全量）

命令（镜像入口，与 skill 运行时同路径）：

```text
python .dsh/skills/_shared/scripts/ledger/ledger.py dispatch-plan \
  --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md
```

实测输出（摘要）：

| 段 | 实测 | 说明 |
|---|---|---|
| `in_flight` | **11** 条：D-40 / D-42 / F-26 / F-41 / F-65 / F-108 / F-121 / F-123 / F-173 / F-176 / F-184 | 全部为 `live`（三条活批次：norm-gate-hygiene 4 / converge-article-docs 4 / 本批 3） |
| `stale_in_flight` | **5** 条：F-45 / F-06 / F-95 / D-19 / F-151，均 `recommendation=redispatch`、`archived=false` | 承接 change 均未归档 → 回池重派 |
| `legacy_in_flight` | **2** 条：F-08 / F-09，均 `recommendation=close`、`archive_path=openspec/changes/archive/2026-11-13-closeout-chain-gaps` | 迁移前存量，原去向点名 change 已归档 → 关闭 |
| `candidates` | 52（其中 5 条带 `carrier_state: "stale"` 与理由「承接失效（载体已回收）→ 可重派」，保留原状态） | 死链不再被排除 |
| `rejected` | 22 = 11 在途 + 11 暂缓（stale / legacy 均不出现在 rejected） | 口径二类不变 |
| `anomalies` | 5 条，逐条「承接载体已回收（worktree 与分支均不在：<feat_dir>）」 | 与 `stale_in_flight` 一一对应，[禁止] 静默 |
| `parallel.in_flight` | 3 批（norm-gate-hygiene / converge-article-docs / inflight-ledger-closeout），均 `tree_missing=false`；`suggestion=conflict_hint` | 活批次路径集非空 |
| 幂等 | 同一输入连跑两次输出逐字节相同 | `plan_dispatch` 排序稳定 |

### 与 2026-11-29 基准的差异（逐条解释）

| 项 | 基准（旧口径） | 新口径 | 解释 |
|---|---|---|---|
| 在途 | 15 条（8 活 + 7 死链）全部占位 | 11 条 `live` | 5 条死链转 `stale`（可重派）、2 条 legacy 单列 |
| 死链去向 | 永久 `rejected`（理由「在途」），无出口 | `stale_in_flight` 给 `close` / `redispatch` 建议 | 出口只出建议，写动作仍归 master 侧单写者 |
| 候选 | 50 | 52 | `-3`（本批 F-184 / F-176 / F-65 成 `live` 批次）+ `+5`（stale 重新入候选） |
| `parallel` | 在途侧路径集为空 → `undeclared` | 3 批路径集非空 → `conflict_hint` | 活批次口径由「树在」改为 `carrier_state ∈ {live, dangling}` |

## 3. 实施中修正与偏差记录

1. **既有单测口径更新（本 change 范围内的行为变更）**：`skills/_shared/tests/test_workitem_ledger.py` 的 `test_derive_in_flight_four_states` 原断言 `ids` 含 `stale` / `legacy` 行（旧口径）。按 design D2 改为「`ids` = `live ∪ dangling`；stale / legacy 进 `carriers` 并断言四态」，anomaly 断言同步为新文案「承接载体已回收」。
2. **6.2 暴露的实现缺口（已修）**：迁移前的 legacy 事件 payload 无 `change` 键，`stale_in_flight_report` 初版把 F-08 / F-09 判成 `redispatch`。修法 = 回退解析（状态括号名回退 `_change_from_status` + 「原去向」文本回退 `_change_from_disposition`），并补单测断言；复算后两条均为 `close` 且命中 `2026-11-13-closeout-chain-gaps`。
3. **任务文本修正（验证命令形态）**：tasks 5.1 / 5.2 原写 `check_skill_contracts.py .`，该 checker 不接位置参数；已改为 `check_skill_contracts.py`，实际 rc=0。
4. **顺带修正**：`skills/and-workitem-dispatch/SKILL.md` frontmatter `version: .0.4.1` → `0.4.2`（本 change 改其义务段，按 `./norms/core/AGENTS-skill.md` §五 提升版本；首点畸变顺手复位，与台账 F-123 同向、不冲突）。
5. **镜像同步**：`local_copy_sync.py` 两轮共同步 7 件（引擎 / 单测 / 标准 / SKILL），`check_skill_copy_sync.py` rc=0。

## 4. 未在本轮执行（按 change 计划面登记）

- 存量处置（5 `redispatch` + 2 `close`）在 master 侧执行：重派走 `and-workitem-dispatch`、关闭走 `and-workitem-close`；[禁止] 在 feature 侧写台账。
- F-184 的关闭依据 = 本 change + 本文第 2 节复算证据，归档后由 master 侧关闭。
