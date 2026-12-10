<!-- andops:snapshot from norms/core/reclaim-contract.md @ 4727f343e96a -->
﻿# 残留物回收契约（跨对象类）
> 类型：**契约**

本文件是**残留物回收的执行契约**：定义「凭什么判据删、以什么账记账、授权门槛怎么定」。对象类型、寿命、归属与阶段 owner 的唯一权威是 `./lifecycle-object-contract.md`（A 对象生命周期表 + B 动作表）；本文件只保留回收侧的判据、授权与账目投影。[禁止] 在本文件或 skill 标准内维护第二份对象矩阵。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。
> 判据权威分工：对象归属与生命周期终点 = `./norms/flow/AGENTS-deploy.md` §八；`recycle` / `prune` 的判据与四步 = `./norms/flow/AGENTS-deploy.md` §3.2；删除前置判据与终态核查 = `./safety-redlines.md` §三；对象 / 动作 / 阶段 owner = `./lifecycle-object-contract.md` §二 / §三 / §五。

## 一、对象与阶段 owner（指针）

对象类型、`lifetime`（ephemeral / durable / released）、`owner`（repo / host / machine）、`close_disposition` 见 `./lifecycle-object-contract.md` §二；动作的 `phase` / `executor` / `requires` / 跳过语义见其 §三 / §五。

- **reclaim 动作**（admit 阶段）只作用于 `ephemeral` 对象；`durable` / `released` [禁止] 进入候选面。
- **会话**（`session`，ephemeral / host）：admit 拥有 `handoff` + `archive-session`，tidy 拥有闲置会话的 `archive-session`；两者经宿主工具直驱（`archive_session`，工具不可用时回退宿主 UI 交人），归档后复核 `archivedSessionIds`。`delete-session` 在 discard / tidy 阶段、经授权后执行（前置：已归档 + 代码工作已入 git；授权形态见消费 skill：已归档批量 / 含未入 git 内容降逐对象）。工具拒绝 / 通道不可用记 `blocked-host` 并写明原因；[禁止] 把会话写动作交给只读 skill（如 `aind-worktree-audit`），代码对象（工作树 / 分支）仍归 admit 主回收与 discard 兜底。
- **每条对象只有一个主回收（admit，本轮）与一个兜底（`aind-feature-discard`，漏项 / 存量）**；两者都不得为空。

**授权三档**（形态不同，门槛不降）：

- **甲**：未合并对象 → 逐对象授权 + 丢失清单（`./safety-redlines.md` §四）。
- **乙**：已合并载体残留（**且判据① 全部满足**：逐件可还原，或命中「工具生成忽略物」例外并在报告逐目录列明）→ **批量清单 + 一次授权 + 全量尖端 SHA 落报告**；执行前逐条复验 `merge-base --is-ancestor`，漂移即摘出该条、不中止整批。**含不可还原内容者不适用本档**——降为**逐对象授权**（授权形态同甲档，执行走通道 3，`path=authorized`），丢失清单逐条入报告（判据变更 `close-target-worktree-reclaim`，对应 F-38）。
- **丙**：已合并集群残留 → 经入口 `recycle --ns <ns> --branch <归属分支>` 显式指认，幂等重入。

## 二、可删性判据

判据与承载对象无关；承载对象只决定「用哪个命令执行」。

| 对象 | 判据（机器可判定） | 判据权威 |
|---|---|---|
| feature 分支（本地 / 远端） | `merge-base --is-ancestor <尖端> master` 成立（A 类） | `./skills/_shared/worktree_branch_changes.py` 的 `branch_ledger` |
| 本地工作树 / 目标机工作树 | **无不可还原内容**（逐件带 `same-path-equal` / `blob-reachable` 两档证据，**忽略文件并入判定**）+ 删除终态四项核查；通道判定（干净 / 白名单 / 甲档）见 `./safety-redlines.md` §三 | `./safety-redlines.md` §三 |
| `ns` + 镜像 tag | `recycle` 四步（运行态目标 + 引用快照 + digest 判据 + 四态） | `./norms/flow/AGENTS-deploy.md` §3.2 |
| Job / pod | 终态（Complete / Failed）+ 无认领行 | 入口 `job_poll` / 认领锚 `.handle` |
| 一次性域 | 终态且无认领行；`ns` 确认删除后整域连带 | 本仓 `deploy/deploy.sh` 的 `sweep_orphans` / `gc_domain` |
| change（归档） | `openspec list` 报 complete 且关联分支已合并 | `aind-feature-admit` 的归档资格条款 |

**三档之外的补充判据**：

- **候选为空集时判据不适用**：镜像候选为空集 → `recycle` 的引用快照与 digest 判据无判定对象，免采（`./norms/flow/AGENTS-deploy.md` §3.2 第 2 步）；此为**精化**，不是「降级为无引用」。
- **候选非空时判据失败只锁该层**：镜像判据取不到 → 只锁镜像 tag（记「不应删（判据不可得）」），不阻断 `ns` 回收与域 GC。
- **「脏」不构成阻断**：工作树「脏」只要内容可由 git 还原即可删；不可还原才保留并记原因。

## 三、四态账（reclaim 动作的状态投影）

四态账是 `lifecycle-object-contract.md` §三 `reclaim` 动作在报告层的**状态投影**；所有对象类共用同一词汇，[禁止] 各写一套：

| 态 | 语义 | 是否失败 | 对应 C 状态 |
|---|---|---|---|
| `已回收` | 删除请求生效且事后复核对象消失 | 否 | `reclaimed` / `deleted` |
| `已不存在` | 目标本就不存在（幂等重入命中） | 否 | `not_applicable` |
| `不应删`（必须附因） | 判据判定保留：被共享引用 / 判据不可得 / 仍活跃 / 不可由 git 还原 | 否（合法成功态） | `kept` 或 `blocked`（附因） |
| `失败` | 删除请求失败或事后复核仍可见 | 是 | `failed` |

**reclaim 结果的附加投影字段**（不改四态闭集，四态仍为本表四行）：

- `path` ∈ `clean`（通道 1 已干净直删）/ `whitelist`（通道 2 白名单清理）/ `authorized`（通道 3 甲档经授权）——记录对象经哪条通道到达终态。「对齐可回收」**不是第五态**，只是 `path` 的取值口径（合并 `--ff-only` 已被实测证伪，见 change `closeout-reclaim-channel` design §D3）。
- `proof` ∈ `same-path-equal` / `blob-reachable`——通道 2 的逐件取证证据标签（清单 `path | blob | proof` 随报告落盘）；通道 1 无内容需证明时记 `null`。
- `blocked-shell`（**「失败」态子因，不是第五态**）：注册已移除 + 目录为空 + **目录节点删不掉**（宿主锁）。处置序列：退避重试 3 次 → 采集锁诊断（持有者 / 本进程 cwd / 最后错误，取不到记 `unknown`）→ 终态记 `失败(blocked-shell)`，对象交 `aind-feature-discard`；[禁止] 以 `--force` 或换通道绕过（F-84）。

**会话不走本表**：`session` 是 `host` 对象，归档动作为 `archive-session`（宿主工具 / 回退宿主 UI），状态投影用 C 的 `pending-archive` / `archived` / `blocked-host`；删除动作为 `delete-session`（discard / tidy 经授权），终态为 C 的 `deleted`。`blocked-host` 的合法来源 = **执行入口会话**（宿主不可自归档）/ **宿主拒绝或通道不可用**；两者都不计失败（前者按预期态记）。[禁止] 把「已回收」误读成「会话已删」，也 [禁止] 把归档当成删除。

## 四、不变量

1. **入口回收动词只由 `aind-feature-admit`（主回收）与 `aind-feature-discard`（兜底）驱动**；`aind-env-tidy` 只读枚举并落清单。
2. **兜底出口唯一**：`admit` 的未收敛项去向写 `discard`，[禁止] 写 `tidy`。
3. **归档写权唯一**：`change` 归档（含存量归档）只由 `aind-feature-admit` 在 master 侧执行，[禁止] 在 feature worktree 归档。
4. **「本轮」与「存量」分界**：每轮只做 O(本轮) 执行 + O(残留) 对账；存量清偿是**一次性 episode**（有清单、有终态数字），[禁止] 做成每轮动作。
5. **同一对象同一时刻只有一个执行者**：`admit` 之后仍残留的，才进入 `discard` 的候选面。

## 五、判据树（一个对象该谁处置）

```
① 仍是「在飞」迭代？ ── 是 ──> 保留（qualify / pending_merge）
        │ 否
② 已合并 master？ ── 否 ──> 有价值？ ── 无 ──> discard 甲档（逐对象授权）
        │ 是                              └ 有 ──> 保留
③ 内容可由 git 还原？（三条） ── 否 ──> 有不可还原内容：保留 + 记原因（先还原，[禁止] force）；经**逐对象授权**后走通道 3（`path=authorized`）
        │ 是
④ 本轮生命终点产生？ ── 是 ──> admit 主回收
        │ 否
⑤ 集群一次性负载？ ── 是 ──> 入口持有期自清 + 对账
        │ 否
        └──────────────────────> discard 乙档 / 丙档（批量授权）
```

## 变更记录

- 2026-11-12：初版（`close-reclaim-chain` P1）——三档授权、六类对象矩阵、四态账、单一兜底出口与「本轮 / 存量」分界。
- 2026-11-15：对象矩阵改为指针 `./lifecycle-object-contract.md`（A/B/C 唯一权威）；会话 owner 改为 admit（handoff + archive-session），tidy 只审计；四态账标注为 reclaim 动作的状态投影，会话归档不走本表。
- 2026-11-16：会话归档接入宿主工具通道（admit / tidy 直驱，缺失回退宿主 UI）；新增 discard 经授权的 `delete-session`（终态 `deleted`），删除仍不走四态账。
- 2026-11-16：乙档加「可还原」前置（含不可还原件降逐对象授权、`path=authorized`）；判据树③ 补授权出口（change close-target-worktree-reclaim / F-38）。

**相关文件**：`./norms/flow/AGENTS-deploy.md`（§八 归属 / §3.2 回收判据）、`./safety-redlines.md`（§三 删除判据与终态、§四 破坏性红线）、`./inventory-contract.md`（盘点输出）、`./skills/_shared/worktree_branch_changes.py`（分支台账）、`./skills/aind-feature-discard/references/discard-standards.md`（甲 / 乙 / 丙档执行细则）

**最后更新**：2026-12-10
**版本**：0.6
