# Design：close-reclaim-chain

## Context

见 `proposal.md`「Why」。三条现状事实构成本设计的前提，全部为实测：

- `origin/feature/*` **113 条，`merge-base --is-ancestor` 判 113 已合并 / 0 未合并**；其中 **110 条尖端早于 2026-11-10**（admit「删本次远端分支」义务落地日 `b419279a`）→ 属义务前沉淀，不是持续泄漏。
- 101 上 **48 Completed pod / 58 Job**；Job 清单仅 `backoffLimit: 0` + `activeDeadlineSeconds: 3600`，**无 `ttlSecondsAfterFinished`**；`sweep_orphans` 只清 hostPath 域，不清对象。
- `recycle` 的三处 `hard_stop`（运行态读取 / 七类快照 / digest 解析）**任一失败即零删除**，且同一轮内 `--branch master` 两次 rc=0、两个 feature `ns` 实测 rc=2 → 不是集群整体不可用。

## Goals / Non-Goals

**Goals**

1. 让「谁回收什么」从四份文件里的隐含判据变成**一份明文矩阵 + 一条判据树**。
2. 止血：每轮残留不再净增长（`ns` 可回收、Job/pod 有持有期）。
3. 补链：已合并载体与归档债第一次有归属。
4. 归零：以一次性 episode 清掉存量，且**不把清偿变成每轮动作**。

**Non-Goals**

- 不改 `prune`（镜像制品清理）语义，也不在本 change 实现它——本仓镜像清单为空，它不是任何存量的成因。
- 不引入新阶段/新 skill；只把实现拉回 `governance-loop.md` §4 已声明的口径。
- 不碰 F-22 读面（`add-dsh-state-reader`）、F-25/F-26 仓库卫生、F-30/F-31 门禁语义。

## Decisions

### D1 归属按「对象三档」，不按「有损 / 无损」两档

| 档 | 对象 | 授权形态 | 判据来源 |
|---|---|---|---|
| 甲 | 未合并对象（本地 / 远端分支、worktree、会话） | 逐对象授权 + 丢失清单 | `branch_ledger` C 类 + tidy「候选对象（未合并）」 |
| 乙 | **已合并载体残留**（远端 A 类分支、脏目标机工作树、未删净本地 worktree） | **批量清单 + 一次授权 + 全量尖端 SHA** | `branch_ledger` A 类 + tidy「已合并载体残留（无主）」 |
| 丙 | 已合并集群残留（`ns` / 镜像 tag） | 经入口 `recycle --ns --branch` 显式指认 | tidy「派生残留（无主）」 |

**为什么不用「有损 / 无损」二分**：无损对象同样需要「清单 + 授权 + 复验」三道关口（远端删除不可回滚），只是**授权粒度**不同；二分会让「无损 = 自动」成为默认推论，而这正是设计文档反对的「自主发现并删除」。三档把「粒度」显式化，安全地板不动。

**备选与否决**：(a) 让 tidy 保留删除权并补远端对象——否决，双出口需一条防撞判据，且与 `governance-loop.md` §4「tidy 无删除权」冲突；(b) 给 discard 加「自动删除已合并 A 类」——否决，等于把授权关口拿掉。

### D2 `recycle` 判据解耦：空候选免采 + 逐类记因，`ns` 删除独立

现状把「镜像引用判据」与「`ns` 删除」绑在同一个 `hard_stop` 上（`deploy.sh:1236 / :1281 / :1297`）。改为两段：

```
段一 ns 回收（只需目标 ns 事实）：读运行态镜像引用 → 删 ns → 复核 → 域 GC
段二 镜像 tag 判据（需全集群快照）：候选非空才采 → 逐类采集 + 失败类型记因
                                     → 采集失败 ⇒ 只锁 tag（记「不应删（判据不可得）」）
```

- **空候选免采**是规范精化而非降级：`AGENTS-deploy.md` §3.2 第 2 步要求的是「删除**镜像**前取快照」；候选为空集时第 3 步无判定对象，判据**不适用**。这既保住「[禁止] 降级为无引用」的禁令，又让空候选的 21 + 2 个 `ns` 当场可回收。
- **逐类记因**修的是可观测性：`_recycle_collect` 现在把 `kubectl` 的 stderr 丢进 `/dev/null`（`:1149`），所以五轮只得到一句「七类未取全」。逐类采集 + 保留失败摘要后，根因第一次可取证。
- **不为「只删 ns」开通用降级通道**：候选非空时，`ns` 是 tag 的唯一索引，先删 `ns` 会让镜像永久泄漏——这是 §3.2 禁令真正的理由。只有当候选为空时该风险才不存在，所以免采是**风险为零的那一格**，而不是放宽禁令。

**备选与否决**：(a) 只修根因、不改判据——否决，根因未定位且不可控；(b) 允许「只删 `ns`」并新增 rc 态——否决，需修宪（§3.2 + README + 5-e + 三个 skill 标准），且把泄漏风险写进合法路径；(c) 用 `prune` 承担 `ns` 回收——否决，`prune` 的对象是 registry 制品，不是 `ns`。

### D3 Job 持有期：TTL 为主，`collect` 显式清为辅，`sweep` 只做对账

- `job_submit` 的 Job 清单增 `ttlSecondsAfterFinished`（值走 `norms/agents-defaults.yaml` 的 `deploy.job_ttl`，§六.5 默认值分离），保证**即使 skill 崩溃也不会永久累积**。
- `test --collect` 收证成功后显式删该 Job（收证即清，与一次性域「用后即清」同源）。
- `sweep_orphans` 扩为对象侧对账：对「终态且无认领行」的 Job 记 `不应删`/`已回收` 四态，不承担主删除。

**为什么 TTL 必须是主机制**：本轮 48/58 的成因是「每轮都有人跑测试，但没人拥有删除动作」。把删除挂在某个 skill 的流程步上，等于把安全性押在「流程不中断」；TTL 是对象自身属性，与流程无关。

**风险约束**：TTL 必须 **≥ `activeDeadlineSeconds`(3600s) + 收证窗口**，否则会在收证前销毁失败现场（`Job Failed 也要收证` 是硬义务）。

### D4 `tidy` 只读化：交出代码对象删除权

交出的四项：本地 / 目标机工作树兜底删除、分支兜底删除、`ns` / 镜像 tag 兜底回收。
保留的三项（都不是代码载体）：会话闲置回收、孤儿记录空壳清理、制品占用分析（经入口 `prune`，人工确认）。

**新不变量（写入 `reclaim-contract.md`）**：`deploy.sh` 的回收动词**只由 `admit`（主回收）与 `discard`（兜底）驱动**；`tidy` 只读枚举并落清单。

**代价**：每轮兜底需要一次批量授权，自愈从「自动」变「经授权」。**接受理由**：这条链的痛点从来不是自愈慢，而是「出了问题不知道找谁」；单一出口把定位成本降到零。频次上，兜底本不该常触发——它触发就意味着 admit 的 6 件套没闭合，那是应当被看见的事件，而不是该被静默抹平的噪音。

### D5 `discard` 乙档：批量清单 + 一次授权 + SHA

- 候选来自 tidy 报告第三小节（`已合并载体残留（无主）`）+ `branch_ledger` A 类；每条带**尖端 SHA**。
- 一次授权覆盖整份清单；执行前**逐条复验** `merge-base --is-ancestor`（漂移即摘出该条，不中止整批）。
- 报告结构：`reclaimed / absent / retained(附因) / failed` 四态，与入口 `recycle` 同词汇（见 D7）。

**为什么不是「逐对象确认」**：113 条 × 逐条确认不可执行，实际结果是「永远不做」（已经发生了 7 周）。**为什么不是「自动」**：远端不可回滚，SHA 是唯一索引——批量授权把「一次人判断」放在「清单完整」的前提上，门槛在信息侧而非次数侧。

### D6 载体句改 git 原生

`safety-redlines` §三:31 / `admit` SKILL:71 / `discard-standards` §四:57 三处把本地工作树删除写死为 `DELETE /api/worktree`，并「[禁止] 用 `git worktree remove`」。改为：**载体无关，判据不变**——已合并 + 内容可由 git 还原（三条）+ 删除终态四项核查；允许 git 原生执行。

**为什么不保留双通道**：两条通道并存时，OpenCode 通道的「记录」与 git 的「注册」会互相制造孤儿，正是 §三:31 当初禁 git 的原因。换成「判据 + 单载体（当前宿主可用的那一个）」后，孤儿风险由终态四项核查兜住。

### D7 契约落点：`skills/_shared/references/reclaim-contract.md`

跨 skill 的回收契约不属任何单一 skill，也不进 `norms/`（规范只收约定性规则，对象矩阵属能力行为）：放 `_shared/references/`，与 `inventory-contract.md` / `classify-contract.md` 同级，消费方**指针引用不复述**（`AGENTS-openspec.md` §一 边界）。

内容四段：对象矩阵（产生者 / 归属 / 载体 / 授权）、可删性判据、四态账、新不变量。

### D8 四态账统一词汇

`已回收` / `已不存在` / `不应删（附因）` / `失败`。用「不应删」吸收现在的「仍被引用」，因为它同时覆盖三种合法保留：被共享引用、判据不可得、仍活跃。词汇统一后，「删不掉」第一次可跨载体计数。

### D9 存量归零是 episode，不是每轮动作

- 终态判据：113 → 0（远端）、2 → 0（`ns`）、2 → 0（归档债）、4 → 0（本地滞留 worktree）；pod 观察下降。
- 每轮只做：O(本轮) 执行（admit 6 件套）+ O(残留) 对账（tidy 三小节）。
- **不做成每轮**的理由：每轮扫全量会让每轮都携带一次远端删除授权，把「异常兜底」变成「常规批量破坏」。

## Risks / Trade-offs

| 风险 | → 缓解 |
|---|---|
| 空候选免采掩盖真实采集故障 | 逐类记因 + 报告记 `skipped(空候选)` 状态；契约测试 (5-e) 快照失败场景保留，(5-f) 新增「空候选 + 采集失败 → rc=0 且 ns 已回收」 |
| Job TTL 在收证前销毁失败现场 | TTL ≥ `activeDeadlineSeconds` + 收证窗口；`collect` 成功即显式删，TTL 仅兜底 |
| tidy 只读化后兜底被遗忘 | 报告第三小节是**稳定接口**（不是散文节名），`discard` 按它取候选；`check_skill_contracts.py` 加一条指针检查 |
| 乙档批量授权误删未合并分支 | 候选只取 `branch_ledger` A 类；执行前逐条 `merge-base` 复验；SHA 全量落报告 |
| git 原生删本地 worktree 制造孤儿 | 删除终态四项核查不变；`[禁止]` 删当前会话 worktree；空壳按 §三 处置 |
| 四段同时落地难回滚 | 分 P1–P4 提交；代码段（P1–P3）`git revert` 可回滚；P4 的已删对象不可回滚，但提交都在 master，SHA 留痕可重建 |
| `ns` 判据解耦被误读为放宽安全地板 | `reclaim-contract.md` 明写「候选非空时判据失败仍锁 tag」；契约测试保留零删除断言 |

## Migration Plan

1. **P1 契约 + 规范**（纯文档）：`reclaim-contract.md` 新增；`AGENTS-deploy.md` §八 补「集群一次性负载」「远端分支」两类归属 + §3.2 第 2 步一句精化。可独立合并（纯文档，门禁可能判 `pure_doc`）。
2. **P2 入口**：`recycle` 两段化 + 逐类记因 + 空候选免采；`job_submit` TTL；`collect` 后清 Job；`sweep_orphans` 对象侧对账；`deploy/README.md` 契约句；`entry-contract.test.sh` 补 (5-f)(5-g)。
3. **P3 拉回设计**：`tidy` 只读化 + 报告第三小节；`discard` 乙档 + 红线改写 + 门禁接受 admit 报告；`admit` 6 件套 + 去向改 discard；三处载体句；`docs/` 四处口径。
4. **P4 归零 episode**：按 P3 产出的清单执行（远端批量、`ns`、归档、本地 worktree），逐项四态记账。

**回滚**：P1–P3 按提交粒度 `git revert`；P4 无回滚，只有「SHA 留痕 + 从 master 重建分支」。

## Open Questions

- 两个 feature `ns` 的真实采集失败根因（`kubectl` 侧具体错误）——P2 的逐类记因落地后首轮即可取证；不改变本设计的任何决策。
- `deploy.job_ttl` 的取值（小时级还是天级）——落地时按实测轮次间隔定，走 `agents-defaults.yaml`；不改变 approach。
