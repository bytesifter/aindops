# Design

## Context

台账现状：两本 md 既是事实又是读面，写入在机制之外（`ledger.py` 只读解析、消费方 skill / AI 直接编辑 md）；`ledger.py` 已有 score / plan / dispatch-plan / dispatch-verify / precommit 五个只读动词与行解析器（`parse_open_rows`），checker 有结构断言面。约束：本仓多 worktree 迭代模型（多树并发、合并不允许二进制冲突件）、Windows 宿主、git-native 哲学、消费方含 6 个 skill 与收口三件套。动机与症状见 proposal.md「Why」；存储形态裁决（仓内事件源 vs SQLite vs 外置 tracker）已在台账系统化裁决批定案并记入 D-27 行。

## Goals / Non-Goals

**Goals**

- 台账写入通道机制化：唯一写入口 `ledger.py append`，事件落盘即提交。
- 并发写互斥：check-and-set 撞车即停，杜绝整文件重写式互踩。
- 投影只读化：md 由 `render` 产出，事实唯一源 = 事件流。
- 校验升级：checker 从结构启发式升级为「投影 ≡ render(events)」全量对拍。
- 存量迁移守恒：迁移前后编号集 / 行数 / 状态分布逐项对拍。

**Non-Goals**

- 查询 / 派发 / 受理 / 复发语义的动词面（→ 同批 `ledger-query-dispatch`）。
- 体积预算测量（→ 同批 `repo-volume-budget`；本件只保证事件面按月分片可归档）。
- `lifecycle-object-contract` B 表动作面修订（收口链域，协调后另批，F-73 记因）。
- 外部 tracker 或跨机写入（裁决排除；本件限本机多会话并发）。

## Decisions

**D1 事件存储 = 按月分片 JSONL**（`dev-notes/ledger/events/events-YYYY-MM.jsonl`）
备选：单文件 JSONL（无归档切分点，体积治理无抓手，弃）；SQLite（真事务但二进制入 git 与多树合并结构性冲突，裁决排除）；外置 tracker（外部依赖与镜像漂移，裁决排除）。按追加时刻的当月分片，跨月自然切分、无迁移。

**D2 事件 schema（单行 JSON 对象）**

```json
{"ts":"2026-11-20T23:00:00+08:00","actor":"<skill 或会话标识>","type":"register","ledger":"F","id":"F-68","stage":"pre-dispatch","payload":{"列级字段或变更说明"},"lineage":{"first":"F-24","count":2}}
```

- `type` 闭集：`register` / `update` / `grade` / `close` / `dispatch` / `reject`（`reject` 为 D-15 预留落点）。
- `stage` 取值锚定收口阶段（F-73）：`pre-dispatch` / `dispatch` / `in-iteration` / `post-merge` / `governance`。
- `lineage` 可选：复发计数与首次编号（D-15 预留，本件只落字段不落语义）。

**D3 并发互斥 = check-and-set，非 OS 文件锁**
写前读目标事件文件的 mtime + 字节哈希 → append → 复核；任一不符即停、报冲突交人（不自动重试）。理由：Windows 混合宿主下跨进程文件锁行为差异大；CAS 窗口极小且 append-only 使最坏情形退化为末行交错（对拍可检出）。备选 `portalocker` 类 OS 锁（新增依赖 + 跨宿主差异，弃）。

**D4 写入即提交**
append 成功后 CLI 以**一次** `git add <本事件文件> <两本投影md>` + 单提交收尾（[禁止] `-A`），committer = ledger CLI；消息 `docs(ledger): <type> <id> -> <change 或状态>`。提交失败（如钩子红）→ 删除末行事件回退到 append 前字节偏移并报错。备选「人记得提交」（F-76 / D-12 已裁决否弃）。

**D5 投影 = 全量重放 render，非增量**
事件量级（9 天 55 次登记提交、开放 80+）下全量重放亚秒级，简单性与可对拍性优先。render 固定 UTF-8 无 BOM（F-97 教训）、行尾固定 LF。

**D6 checker 对拍 = 复算比对**
两本 checker 在既有结构断言之上，内嵌调用 render 逻辑复算投影，与现文件做字节级比对；不一致即 rc≠0 并报首差异行。结构启发式断言保留（迁移期与防御纵深）。

**D7 迁移 = 一次性脚本 + 守恒断言 + 原子切换**
逐行解析两本 md 开放行与索引段 → 转成 `register` / `update` / `grade` / `close` / `dispatch` 初始事件（含评分记法、承接三段、裁决注记）；守恒断言：编号全集相等、开放行数相等、状态分布相等、评分记法全量合规；通过后 md 由 render 首次产出，`git diff` 应为空（行尾差异按 D5 口径豁免并记因）。迁移在 feature 树执行，master 台账在本 change 合并前不动。

## Risks / Trade-offs

- [迁移窗口双头写] → 迁移原子切换（守恒不过即整体不落地）；切换公告 = 迁移提交本身；切换后 md 只读由 checker 对拍守卫。
- [CAS 窗口内竞态] → 失败即停交人、事件幂等键（ts+id+type）兜底重放；不自动重试避免静默覆盖。
- [消费方 skill 双通道期] → 本 change 内按「引擎 → checker → 迁移 → skill 接线」依赖序收尾，不跨 change 留双通道。
- [JSONL 人读弱于 md] → 投影 md 保留人读面；事件行单行 grep 友好；不提供事件浏览界面（Non-Goal）。
- [render 与 checker 两处实现漂移] → render 单一实现（`ledger.py`），checker 内嵌复用同一函数，不复制逻辑。

## Migration Plan

1. 本树开发：引擎（append / render + schema）→ checker 对拍 → 迁移脚本。
2. 迁移演练：以当前两本 md 快照跑迁移 + 守恒 + render 回读，绿后清场。
3. 正式迁移（本树内）：事件流落地、md 由 render 产出、单提交。
4. 合并入 master 时，master 台账在合并前保持冻结（锁定期的 9 行承接已入事件流首版）；admit T2 以事件流为准复核。
5. 回滚：删 `dev-notes/ledger/events/` + `git checkout` 迁移前 md（历史未动）；消费方 skill 接线任务逐个回退指针。

## Open Questions

（无——月切分、stage 初版枚举、行尾口径均已在 D1 / D2 / D5 定案；剩余命名类细节属 tasks 层。）
