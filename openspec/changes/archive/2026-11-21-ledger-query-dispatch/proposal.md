# Proposal

## Why

事件面落地（`ledger-event-store`，同批前置）解决了「怎么写」，但「怎么用」的缺口仍在台账现状中失血：

- **D-11（59/P1）**：台账只进不出——开放 80+ 条持续净增长，「已派发」只是状态值，无派发动作 / 节奏 / 上限的取数面；每次派发取数靠 `dispatch-plan` 全量排序，下一批总在旧项里打转；吞吐无锚点（派发批次链不可查询）。
- **D-15（52/P1）**：受理判定全凭临场——登记时类型之外的范围 / 理念冲突 / 证据强度 / 在途同源判断无判据无留痕；复发计数跨关闭行丢失（F-38「F-24 复发」、F-39「F-18 复发」只有散文）；`AGENTS-priority.md` D2「每轮必现 / 净增长」标签无计数支撑；问题侧状态闭集无「已拒绝」落点。

依赖：本 change 消费 `ledger-event-store` 的事件 schema（`type=reject`、`stage`、`lineage` 字段已预留）与投影面。

## What Changes

1. **查询动词面**：`ledger.py query`（按台账 / 状态 / 领域 / 优先级 / 评分阈值过滤排序，JSON 输出）与 `ledger.py stats`（开放数、净增长率、在途数、派发批次链）——D-11 的吞吐锚点。
2. **派发面接事件流**：`derive_in_flight` 从「解析 md 状态列」改为重放 dispatch 事件，在途集成为事件流查询结果；派发节奏（批次链）可由 `query type=dispatch` 复盘。
3. **受理判定动词**：`ledger.py accept`（assess 非 gate，治理线 Gate=无）——输入候选行，按判据（范围归属 / 理念冲突 / 证据强度 / 在途同源）产出受理 / 合并 / 拒绝 / 暂缓四态 finding 与依据，写回事件流（D-15）。
4. **复发语义**：`lineage` 字段语义化——close 事件带 resolution；reopen 时 `lineage.count+1`、`first` 保持首次编号、证据追加；`AGENTS-priority.md` D2 取数协议可引用计数（D-15）。
5. **拒绝落点**：问题侧状态闭集扩「已拒绝(<change 或 理由>)」，投影索引段支持拒绝行，checker 同步（D-15）。
6. **消费方接线**：`and-workitem-register` 查重改读事件流 lineage 与同源判定；派发六步第 1 步取数改 `stats` + `query`。

## Capabilities

### New Capabilities

（无——本仓不设 specs（`AGENTS.md` §六.9），`skip_specs: true` 已声明。）

### Modified Capabilities

（无——无 spec 级行为变化。）

## Impact

- **代码**：`skills/_shared/scripts/ledger/ledger.py`（+ `query` / `stats` / `accept` 动词，`derive_in_flight` 事件源化）、两本 checker（拒绝索引段 + lineage 投影列）。
- **标准**：`ledger-standards.md`（受理判据四问 / 复发记法）、`ledger-contract.md`（状态闭集扩「已拒绝」）、`AGENTS-priority.md` D2 取数指针（判据数值不动）。
- **消费方**：`and-workitem-register`（查重 → accept 预检）、`and-workitem-dispatch`（取数面）、收口三件套关闭动作（resolution 字段）。
- **依赖**：硬依赖 `ledger-event-store`（同批先实施）；与 D-24（盘点分片输出）方向同源但不依赖。
- **风险**：受理判据语义化不足退化为形式（判据落标准 + accept 输出必须带依据指针）；事件流重放性能（量级小，全量重放亚秒级）。
