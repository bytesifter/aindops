# Design

## Context

前置 `ledger-event-store`（同批）交付事件 schema（`type` 闭集含 `reject`、`stage`、`lineage` 字段已预留）、`append` / `render` 与投影对拍。本 change 在事件面之上建「用」的面：查询、派发取数、受理判定、复发计数。现状可复用件：`ledger.py` 的 `parse_open_rows` / `plan_dispatch` / `derive_in_flight`（后者现从 md 状态列派生在途，本件改为事件源）。治理线约束：Gate=无，受理判定是 assess 不是 gate（动机见 proposal.md「Why」）。

## Goals / Non-Goals

**Goals**

- 吞吐可测：派发批次链、开放净增长、在途集全部可由事件流查询复现。
- 受理判定判据化：四问（范围 / 理念 / 证据强度 / 在途同源）→ 四态（受理 / 合并 / 拒绝 / 暂缓），依据留痕。
- 复发可计数：跨关闭行的 lineage 承接，D2 标签有取数锚。
- 问题侧拒绝有落点。

**Non-Goals**

- 事件存储 / 写入互斥 / 迁移（→ `ledger-event-store`，本件只消费）。
- 体积预算（→ `repo-volume-budget`）。
- 受理判定升级为门禁（治理线 Gate=无，明确不做）。
- 台账 UI 或交互式浏览（CLI JSON 面）。

## Decisions

**D1 查询面 = `query` + `stats` 两动词，JSON stdout**
`query` 过滤维度：ledger（F/D）、status、domain、priority、score 阈值、id 列表；`stats` 输出开放数 / 按状态分布 / 按月净增（从事件 ts 重放）/ 在途数 / 派发批次链。全量 JSON stdout（量级 KB 级）；与 D-24 的「分片输出」方向同源但无依赖，未来接入其索引落盘形态不破坏本面。备选 SQLite 查询（存储裁决已排除）。

**D2 在途派生改事件源**
`derive_in_flight` 改为重放 `dispatch` / `close` 事件流：有 dispatch 无 close/carry 终态 = 在途。md 状态列降级为投影显示，不再作为在途判据源。理由：状态列是派生面，以派生面为判据源是本次重构前的根因之一。

**D3 受理判定 = `accept` 动词产出 finding，不阻断**
输入：候选登记（含证据指针）；执行：四问逐条判（范围归属 → 收 norms 还是 config context；理念冲突 → 锚 charter §二产品身份；证据强度 → 指针可指认性；在途同源 → 事件流 lineage / 同 id 同证据查重）；输出：四态 finding + 每态依据指针，判 `合并` / `拒绝` 时必须给出被合并 / 被拒对象 id。结果经 `append` 写回事件流（type=update + payload.acceptance）。判据文本落 `ledger-standards.md`，引擎只做结构化承载。

**D4 复发 = lineage 语义化，编号永不换**
close 事件 payload 带resolution（一句话 + 依据指针）；后续同源登记（accept 判「复发」）append type=register + `lineage: {first: <首次编号>, count: <n+1>}`——首次编号永久保留，旧行不重写；`AGENTS-priority.md` D2 取数协议增「计数 = lineage.count」指针（判据正文不动）。
实现注记（2026-11-20，apply 揭示）：design 原拟「投影开放行显示 `F-xx(复发n)` 编号形态」与既有 checker `ID_RE`（编号列纯 `F-\d{2,}` 断言）冲突——复发注记改放**去向列前缀**「复发<count>（首次 <first>）；」，编号列保持纯 ID；D2 指针同口径。

**D5 拒绝落点 = 状态闭集扩元 + 索引段**
问题侧闭集「待修 / 已派发(<change>) / 暂缓 / 已关闭(...)」扩「已拒绝(<change 或 理由>)」；拒绝行走索引段（同已关闭形态），投影与 checker 同步（checker 闭集断言同步扩元）。需求侧已有「已拒绝」，两册语义对齐。

## Risks / Trade-offs

- [受理判据形式化空转] → accept 输出强制依据指针字段；register 预检接线使判据成为登记必经（tasks 4.1）。
- [事件重放与 md 投影口径漂移] → 复用 change 1 的 render / 对拍机制，本件不新增投影实现。
- [reject 闭集扩元的下游误读] → ledger-contract 同批修订 + checker 断言同步，投影视图与文档一处改。
- [query 维度蔓延] → 初版五维闭集，扩维走 change（Non-Goal 保护）。

## Migration Plan

前置：`ledger-event-store` 已完成迁移且投影对拍绿。本件无数据迁移，只有行为切换（derive_in_flight 事件源化 + register 查重接线），逐任务可独立回退（git 层面）。合并序：本 change 在 change 1 之后合并（同树同批，tasks 对齐）。

## Open Questions

（无——accept 判据细则落 tasks 3.x 逐条落标准；其余选型均已定案。）
