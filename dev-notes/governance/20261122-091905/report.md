# 受控废弃报告 20261122-091905

- 时间：2026-11-22 09:19:05
- 应用：andops
- 执行入口：M（master worktree，checkout 在 master）
- entry_fingerprint：worktree = `D:\code\andops`；branch = master（HEAD `0df2b407`，入口时刻）；host = LAPTOP-54A5IK37；session = `408f3865-9c45-4366-acac-1a32853ca1ff`（本会话）
- 输入门槛：`and-env-tidy` 治理报告 `dev-notes/governance/20261122-084430/report.md`（目录名最新、头部为 and-env-tidy 产，✓ 命中三源之一）；分支台账 / admit 未收敛项本轮无新增
- `inventory_scope`：沿用治理报告口径（全量）；候选报告 = 菜单非通行证，逐对象复验后授权
- 受控废弃标准版本：references/discard-standards.md 1.9
- 受众面：人读面 = 要点 / 候选归纳 / 图例；交接面 = 稳定小节口径；机器读面 = 无

## 要点（先看这里）

- 候选：2 条（乙档目标机分支孤儿 1 + 乙档形态已归档会话 1）；甲档 / 丙档 / stash 候选为空集
- 授权与执行：2/2 经人授权（2026-11-22 09:21 逐对象）；删除成功 0 条——两对象均按预期被通道拒绝，四态记「不应删（附因）」/「保留（宿主拒绝）」，**保留**而非强删（[禁止] `-D` / 不可逆动作绕行）
- 保留 / 停：候选 1 留待 F-141 裁决后由 discard 复验处置；候选 2 待宿主卸载会话后下轮复查（已复查 2 轮）；无停止级异常

## 废弃候选（逐个归纳 + 丢失清单）

### 候选 1（乙档 · 已合并孤儿）：目标机 bare 分支 ref `feature/reclaim-and-fingerprint-scope`

- **主要内容**：目标机 bare 仓 `/root/.andops/repos/andops.git` 的 `refs/heads/feature/reclaim-and-fingerprint-scope`，尖端 `c939777ed2a200a311c2e9b5993e1ac1abb9e587`（2026-11-21，`docs(tasks): 补勾 1.5`）；关联 change `converge-unclean-target-worktree-reclaim`（已归档 2026-11-21）；无工作树承载（昨夜 admit 已 `worktree remove`，实测目标机 `worktree list`=2 仅 bare + master）。
- **丢失清单**：**无内容丢失**——尖端 `c939777e` 已并入本地 master（`merge-base --is-ancestor` exit 0，删前复验成立）；该 ref 仅是指针，无未跟踪件、无未入 master 提交、无派生对象（ns / 镜像已回收）。
- **是否已被 master 取代**：是——分支全部内容（含撤出轮回退）已随 merge `f6f0e668` 入 master 并归档。
- **预期阻碍（F-141 在册）**：目标机基线 `refs/heads/master`=`8bd1d6f1`（合并前尖端）落后，`branch -d` 按基线判「not fully merged」预期拒绝；乙档 [禁止] `-D`（F-141 裁决① 基线刷新未落地）→ 预期记「不应删（附因）」保留，留待 F-141 裁决后处置。
- **删除动作（如授权）**：ssh 直驱 `git -C /root/.andops/repos/andops.git branch -d feature/reclaim-and-fingerprint-scope`（已合并孤儿走 `-d`，[禁止] `-D`）；结果记四态。

### 候选 2（乙档形态 · 已归档会话）：`session-ab45186e-9ced-47d8-b75e-c47e95a2da4d`

- **主要内容**：master 纯会话（「Work item dispatch command」，批次派发会话）；昨夜 admit 轮已 `archive_session` 归档（可恢复动作）；本轮 tidy 删除被宿主拒（`session-live`：仍加载在宿主内存）。
- **丢失清单**：无内容丢失——master 纯会话无代码载体（代码工作已入 git 前提天然满足）；存储微量，删除仅清宿主登记（session-directory / projection-cache / workspace-accounting / archive-registration 四面）。
- **是否已被 master 取代**：不适用（纯会话，无代码面）。
- **删除动作（如授权）**：`delete_session(dry_run:true)` 预览 → 若仍 `session-live` 则记「保留（宿主拒绝），已复查 2 轮」；若已卸载则显式 `delete_session(dry_run:false)`。授权沿用上轮批清单（2026-11-22 08:57，用户已授权 11 条含本条）+ 本轮逐对象确认。

## 稳定小节候选取法核对

| 稳定小节 | 本轮候选 |
|----------|----------|
| `## 候选对象（未合并）`（甲档） | 空集 |
| `## 派生残留（无主）`（丙档） | 空集 |
| `## 已合并载体残留（无主）`（乙档） | 空集（本地 / 目标机工作树） |
| `## 目标机分支残留（无主）`（乙档已合并孤儿） | 候选 1（1 条） |
| `## 已归档会话（可删候选）`（乙档形态） | 候选 2（剩余 1 条：ab45186e；其余 10 条已在上轮授权执行中删除） |
| `## stash 残留`（甲档） | 空集 |

## 生命周期对象清单（C 表 · 只读 + 本轮 delete 行动）

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| discard-target-ref-1 | feature-branch | target:bare refs/heads/feature/reclaim-and-fingerprint-scope @ c939777e | ephemeral | machine | discard | kept | delete | delete | 四态=不应删（附因）：乙档 `-d` 被拒（目标机基线落后，F-141 在册）；删前复验 ref SHA 未变 + 祖先判定成立；[禁止] `-D` | null | null | null |
| discard-session-1 | session | session-ab45186e-9ced-47d8-b75e-c47e95a2da4d | ephemeral | host | discard | blocked | delete-session | delete-session | dry_run 拒绝（session-live）；已复查 2 轮；授权沿用上轮批清单 + 本轮逐对象确认 | blocked-host | null | null |

## 授权与丢弃结果

| 对象 | 档位 | 授权 | 删前复验 | 结果（四态） | path / proof | 备注 |
|------|------|------|----------|--------------|--------------|------|
| 目标机 bare ref `feature/reclaim-and-fingerprint-scope` @ `c939777e` | 乙档（已合并孤儿） | 人授权（2026-11-22 09:21，零丢失） | ref SHA 未变 + `merge-base --is-ancestor` exit 0 + 目标机 worktree=2（orphan 成立） | **不应删（附因）** | path=`clean` / proof=`null` | `branch -d` 退出 1「not fully merged」——目标机基线 `8bd1d6f1` 落后（合并前尖端）；乙档 [禁止] `-D`（安全地板 §四），F-141 裁决①（回收前刷新基线）未落地 → 保留，F-141 裁决后由 discard 复验再删 |
| `session-ab45186e-9ced-47d8-b75e-c47e95a2da4d` | 乙档形态（已归档会话） | 人授权（沿用上轮批清单 11 条含本条 + 本轮逐对象确认） | 会话仍在归档面（`archivedSessionIds` 命中）；master 纯会话零丢失面 | **保留（宿主拒绝）** | - | `delete_session(dry_run:true)` 拒绝（`session-live`：会话仍加载在宿主内存）；已复查 2 轮（首次 20261122-084430 tidy 轮），待宿主卸载后下轮复查 |

- 四态闭集与 `path` / `proof` 投影判据 = `reclaim-contract.md` §三；本轮无「已回收」项——两候选的通道拒绝均为**预期内合法终态**（保留 + 附因），未发生 git 写失败型异常。

## 保留 / 停

| 对象 | 原因 | 下一步 |
|------|------|--------|
| 目标机 bare ref `feature/reclaim-and-fingerprint-scope` @ `c939777e` | `branch -d` 被拒：目标机基线落后（F-141 在册，裁决① 基线刷新 / 裁决② 判据修订二选一未落地）；乙档禁 `-D` | F-141 落地裁决后，由 discard 复验（`merge-base --is-ancestor`）后删除 |
| `session-ab45186e` | 宿主拒绝（session-live）；已复查 2 轮 | 下轮 discard 复查（dry_run → 显式执行） |

## 异常

| 停止点 | 原因 |
|--------|------|
| - | -（无目标塌；`branch -d` 拒绝为单对象记账，乙档纪律内合法终态） |

## 图例

- 短把手：M = `D:\code\andops`（master worktree 完整路径）。

**最后更新**：2026-11-22
**版本**：1.1（结果节补落：授权 2/2、删除 0、保留 2 附因；总览判定未改写）
