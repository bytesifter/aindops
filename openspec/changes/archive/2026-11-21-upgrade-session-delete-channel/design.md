# Design：会话删除通道升级

## Context

动机见 `proposal.md`。当前事实（均为实读）：

- 对象与 owner：`session` 是 `host` 对象（`lifetime=ephemeral`），动作 `archive-session`（phase `admit` / `tidy`，executor admit / tidy 经宿主工具 + 人回退）、`delete-session`（phase `discard`，executor `and-feature-discard`）。见 `skills/_shared/references/lifecycle-object-contract.md:86`、`:99`。
- 删除判据只在两处：`skills/_shared/references/safety-redlines.md:31`（宿主工具唯一合法通道、前置已归档、默认 dry-run）与 `skills/and-feature-discard/references/discard-standards.md:74`（dry_run 预览 → 显式执行）。
- 授权形态：会话与 stash 统一走甲档「逐对象授权」（`discard-standards.md:34`）；乙档（批量清单 + 一次授权）目前只给「已合并且可还原」的 git 载体。
- 宿主拒绝语义：`session-live`（会话仍在运行）宿主拒绝删除——现状只记 `blocked-host`，无重试口径。
- 会话不可还原（D3=5）：删除只清宿主记录，不删工作树与分支；「代码工作已入 git」因此是删除前的安全前置。

## Goals / Non-Goals

**Goals**

- 归档与删除在同一治理轮内可完成，不再为一批会话多起一轮 discard。
- 授权形态与成本成比例：已归档、已入 git 的会话走批量授权；未入 git 的降逐对象。
- `session-live` 有可判定的重试口径，不无限重试也不静默丢弃。

**Non-Goals**

- 不新增 skill，不改 `and-feature-discard` 的定位（仍为受控废弃主入口、仍负责存量兜底）。
- 不改 A 表的对象类型 / 生命周期 / owner（`session` 仍是 host 对象）。
- 不改「宿主工具是唯一合法通道」这条地板，也不放开直接删 `~/.dsh/sessions`。
- 不做会话内容的迁移或导出。

## Decisions

### D1 删除动作下沉 tidy（`delete-session` 的 phase / executor 扩为 tidy）

- 理由：归档由 tidy 做，删除紧随其后才有意义；现状把删除专有给 discard，等于强迫每批会话多付一轮治理 + 一次逐对象授权。
- 备选：保持「只在 discard 删」——否决：22 条积压与终态不可达是既有实测，继续保留只会复现。
- 代价：tidy 从「可恢复动作」扩展到「不可恢复动作」，必须以授权门与复验兜底（D2 / D3）。

### D2 授权形态：批量清单 + 一次授权 + 逐条复验

- 清单来源：治理报告稳定小节 `## 已归档会话（可删候选）`（`archivedSessionIds` 命中且目录仍在）。
- 授权：一次人工授权覆盖整批（对齐乙档形态），授权记录写报告（对象数、理由、时间）。
- 执行：逐条 `delete_session(dry_run:true)` 预览 → 显式执行 → 复验目录消失；任一条失败只锁该条，不中止整批。
- 备选：逐对象授权——否决：已归档会话同质、价值低、数量大（当前 22 条），逐条授权的沟通成本远超风险差异。
- 红线不降：`[禁止]` 把「可删候选」读作授权；`[禁止]` 未经授权执行。

### D3 「代码工作已入 git」前置的定义与降档

- 判定输入：盘点引擎对该会话关联工作树的输出（未提交 / 未跟踪 / 忽略件是否可还原，`safety-redlines.md` §三 的两档证据标签）。
- 规则：清单内全部会话均满足 → 批量授权；任一条不满足 → 该条摘出、降逐对象授权（形态同甲档，执行前逐条展示丢失清单）。
- 理由：删除会话只清宿主记录，若其工作树还有未入 git 的内容，删掉会话等于断掉唯一归属线索。

### D4 `session-live` / `blocked-host` 重试口径

- 宿主拒绝 → 报告记 `blocked-host(<原因>, <session-id>)`，对象保留在候选清单。
- 下一轮 tidy 自动复查一次（不改授权、只重试）；仍拒绝 → 保持 `blocked-host` 并在报告标注「已复查 N 轮」。
- 备选：立即轮询重试到成功——否决：运行中的会话结束时间不可判定，会形成空转。
- 备选：永久丢弃该对象——否决：会静默丢失回收对象。

### D5 契约最小改动，判据正文不外移

- `lifecycle-object-contract`：只改 B 表 `delete-session` 行的 `phase`（`discard` → `discard / tidy`）与 `executor`（增 `and-env-tidy`），并同步 DAG 注释与变更履历。
- `reclaim-contract` §一：会话段改口径，指向 `safety-redlines.md` §二（判据正文不外移，遵守单一权威）。
- `safety-redlines.md:31`：仅补「tidy 亦经此通道、授权形态见消费 skill」的指针句。
- `inventory-contract` 能力表与履历：dsh 一行补「删除通道已具备并可被 tidy 消费」。

### D6 discard 保留同通道（存量兜底）

存量（多轮前归档、或 tidy 未覆盖）仍由 discard 删除，共用 D2 的批量形态与 D3 的降档规则；`discard-standards.md:100` 的执行序列（dry_run → 显式）不变。

## Risks / Trade-offs

- [tidy 获得不可恢复动作，误删风险上升] → 三重门：已归档前置（可恢复）+ 代码工作已入 git + 批清单一次授权 + 逐条 dry_run 预览 + 逐条复验；任一缺失即降逐对象或保留。
- [批量授权被读作「全批一次删」] → 报告必须逐条列 id 与状态；执行按条推进，失败只锁该条。
- [契约面多（inflight 镜像副本）] → 以 `_shared` 为权威、skill 侧只留指针；同步 `.dsh/skills` 副本并跑 `check_skill_copy_sync.py`。
- [下游项目 tidy 行为突变] → 属 BREAKING，写进迭代三件套「下游承接项」，并在 `AGENTS-docs` 侧无需改动（行为归属 skill）。

## Migration Plan

1. 改 `lifecycle-object-contract` B 表与履历（先把契约改对）。
2. 改 `reclaim-contract` / `safety-redlines` 指针口径。
3. 改 `and-env-tidy/SKILL.md` 会话义务 + `governance-standards.md` 处置段。
4. 改 `discard-standards.md` 授权形态与执行序；同步两个 inspect 镜像副本。
5. 同步 `.dsh/skills` 副本；跑 `check_skill_contracts.py` / `check_contracts.py` / `check_skill_copy_sync.py`。
6. 存量兜底：本轮不主动删存量（等下一轮 tidy / discard 按新形态执行）。
