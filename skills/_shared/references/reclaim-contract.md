# 残留物回收契约（跨载体）

本文件是**残留物回收的统一契约**：定义「谁回收什么、凭什么判据、以什么账记账」。消费方（`and-feature-admit` / `and-env-tidy` / `and-feature-discard`）以指针引用本文件，[禁止] 在本 skill 标准内复述正文。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。
> 判据权威分工：对象归属与生命周期终点 = `./norms/AGENTS-deploy.md` §八；`recycle` / `prune` 的判据与四步 = `./norms/AGENTS-deploy.md` §3.2；删除前置判据与终态核查 = `./safety-redlines.md` §三。

## 一、对象矩阵

每条对象只有一个**主回收**所有者（生命终点、本轮）与一个**兜底**所有者（漏项与存量）。两者都不得为空。

| 对象 | 产生者 | 主回收（本轮） | 兜底（漏项 / 存量） | 载体 | 授权档 |
|---|---|---|---|---|---|
| feature 分支（本地） | 开发 / 准出 | `and-feature-admit` | `and-feature-discard` | git | 甲 / 乙 |
| feature 分支（远端） | 准出推送 | `and-feature-admit`（仅本次） | `and-feature-discard`（A 类批量） | git | 乙 |
| 本地工作树 | 开发 | `and-feature-admit` | `and-feature-discard` | 判据无关（见 §二） | 甲 |
| 目标机工作树 | 部署供给 | `and-feature-admit` | `and-feature-discard` | 目标机 git | 乙 |
| `ns` + 镜像 tag | 测试 / 部署派生 | `and-feature-admit`（经入口 `recycle`） | `and-feature-discard`（经入口显式指认） | 入口 | 丙 |
| Job / pod / 一次性域 | `test` 提交 | 入口持有期（`ttlSecondsAfterFinished` + 收证即清） | `and-feature-discard`（对账后经入口） | 入口 | 无 / 乙 |
| change（归档） | 合并后 | `and-feature-admit`（本轮） | `and-feature-admit`（存量归档同一写权） | openspec | 人判放行 |
| 会话 | 会话运行 | `and-env-tidy`（闲置回收） | `and-feature-discard`（甲档） | 宿主 | 甲 |

**授权三档**（形态不同，门槛不降）：

- **甲**：未合并对象 → 逐对象授权 + 丢失清单（`./safety-redlines.md` §四）。
- **乙**：已合并载体残留（无损）→ **批量清单 + 一次授权 + 全量尖端 SHA 落报告**；执行前逐条复验 `merge-base --is-ancestor`，漂移即摘出该条、不中止整批。
- **丙**：已合并集群残留 → 经入口 `recycle --ns <ns> --branch <归属分支>` 显式指认，幂等重入。

## 二、可删性判据

判据与载体无关；载体只决定「用哪个命令执行」。

| 对象 | 判据（机器可判定） | 判据权威 |
|---|---|---|
| feature 分支（本地 / 远端） | `merge-base --is-ancestor <尖端> master` 成立（A 类） | `../worktree_branch_changes.py` 的 `branch_ledger` |
| 本地工作树 / 目标机工作树 | 内容可完全由 git 还原（三条）+ 删除终态四项核查 | `./safety-redlines.md` §三 |
| `ns` + 镜像 tag | `recycle` 四步（运行态目标 + 引用快照 + digest 判据 + 四态） | `./norms/AGENTS-deploy.md` §3.2 |
| Job / pod | 终态（Complete / Failed）+ 无认领行 | 入口 `job_poll` / 认领锚 `.handle` |
| 一次性域 | 终态且无认领行；`ns` 确认删除后整域连带 | 本仓 `deploy/deploy.sh` 的 `sweep_orphans` / `gc_domain` |
| change（归档） | `openspec list` 报 complete 且关联分支已合并 | `and-feature-admit` 的归档资格条款 |

**三档之外的补充判据**：

- **候选为空集时判据不适用**：镜像候选为空集 → `recycle` 的引用快照与 digest 判据无判定对象，免采（`./norms/AGENTS-deploy.md` §3.2 第 2 步）；此为**精化**，不是「降级为无引用」。
- **候选非空时判据失败只锁该层**：镜像判据取不到 → 只锁镜像 tag（记「不应删（判据不可得）」），不阻断 `ns` 回收与域 GC。
- **「脏」不构成阻断**：工作树「脏」只要内容可由 git 还原即可删；不可还原才保留并记原因。

## 三、四态账

所有载体共用同一词汇，[禁止] 各写一套：

| 态 | 语义 | 是否失败 |
|---|---|---|
| `已回收` | 删除请求生效且事后复核对象消失 | 否 |
| `已不存在` | 目标本就不存在（幂等重入命中） | 否 |
| `不应删`（必须附因） | 判据判定保留：被共享引用 / 判据不可得 / 仍活跃 / 不可由 git 还原 | 否（合法成功态） |
| `失败` | 删除请求失败或事后复核仍可见 | 是 |

## 四、不变量

1. **入口回收动词只由 `and-feature-admit`（主回收）与 `and-feature-discard`（兜底）驱动**；`and-env-tidy` 只读枚举并落清单。
2. **兜底出口唯一**：`admit` 的未收敛项去向写 `discard`，[禁止] 写 `tidy`。
3. **归档写权唯一**：`change` 归档（含存量归档）只由 `and-feature-admit` 在 master 侧执行，[禁止] 在 feature worktree 归档。
4. **「本轮」与「存量」分界**：每轮只做 O(本轮) 执行 + O(残留) 对账；存量清偿是**一次性 episode**（有清单、有终态数字），[禁止] 做成每轮动作。
5. **同一对象同一时刻只有一个执行者**：`admit` 之后仍残留的，才进入 `discard` 的候选面。

## 五、判据树（一个对象该谁处置）

```
① 仍是「在飞」迭代？ ── 是 ──> 保留（qualify / pending_merge）
        │ 否
② 已合并 master？ ── 否 ──> 有价值？ ── 无 ──> discard 甲档（逐对象授权）
        │ 是                              └ 有 ──> 保留
③ 内容可由 git 还原？（三条） ── 否 ──> 保留 + 记原因（先还原，不开 force）
        │ 是
④ 本轮生命终点产生？ ── 是 ──> admit 主回收
        │ 否
⑤ 集群一次性负载？ ── 是 ──> 入口持有期自清 + 对账
        │ 否
        └──────────────────────> discard 乙档 / 丙档（批量授权）
```

## 变更记录

- 2026-11-12：初版（`close-reclaim-chain` P1）——三档授权、六类对象矩阵、四态账、单一兜底出口与「本轮 / 存量」分界。

**相关文件**：`./norms/AGENTS-deploy.md`（§八 归属 / §3.2 回收判据）、`./safety-redlines.md`（§三 删除判据与终态、§四 破坏性红线）、`./inventory-contract.md`（盘点输出）、`../worktree_branch_changes.py`（分支台账）、`../../and-feature-discard/references/discard-standards.md`（甲 / 乙 / 丙档执行细则）
