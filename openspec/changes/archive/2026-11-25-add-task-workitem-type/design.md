# Design

## Context

- 本 change 依赖 `add-workitem-roadmap-model` 落地的 `LEDGER_SPECS` 册注册表与 `retype` 事件（同迭代先实施）。参照该 change `design.md` D1 / D4。
- 现状两本台账均带评分列与派发语义：`check_issue_ledger.py` / `check_demand_backlog.py` 都断言评分原子记法；`dispatch-plan` 从两册取候选。
- `backlog.md` 文件头第 4 行已写「是否需要修改立项材料是需求与（将来）任务的分界」，T 类型的落点约定先于类型存在。

## Goals / Non-Goals

**Goals**

- T 册可写可渲染，且**不污染**派发与定级：无评分列、`dispatch-plan` 不取 T、`and-workitem-grade` 不适用 T。
- T 与 M / D / F 的关系可表达（「关联」列），为将来立项提供上游钩子。
- 甄别清单中的 T 候选可在本 change 内完成重定。

**Non-Goals**

- 不给 T 定评分、不做优先级分带（T 的排序 [推荐] 按登记时间倒序）。
- 不把 T 接进收口 / 准出门禁（T 不进迭代三件套与证据链）。
- 不改 M 册与两本既有台账的列结构。

## Decisions

### D1 T 册独立文件而非进 backlog 的「类型」列

沿用 `add-workitem-roadmap-model` D2 的裁决方向（用户裁定新增常驻台账）。T 册列为 `编号 | 任务 | 关联 | 证据（短指针） | 状态 | 去向`，索引段 `编号 | 结果 | 一句话 | 依据（change / 理由） | 日期`。

- 理由：T 无评分列，与 D 册共用表头会让「评分列必填」断言对 T 行失效，checker 出现条件分支。
- 备选：D 册增「类型」列（D/T）——同一 checker 内两套列语义，否决。

### D2 T 不参与定级与派发

`dispatch-plan` 的册集合固定排除 T；`EVENT_CHANGE_KEYS` 对 T 只接受 `状态` / `去向`；`and-workitem-grade` 的适用面在 `SKILL.md` 入参章写明「T 不适用」。

- 理由：探讨类事项一旦可派发，就会重演「塞进 D」的判型失真，只是换个册。
- 约束：T 行若需推进，合法路径是 `已转(<change 或 M/D/F 编号>)`，由人把内容改写成 D 行或直接立项。

### D3 T 状态闭集与终态

`待办` / `进行中` / `已转(<change 或 M/D/F 编号>)` / `已完成(<依据>)` / `已拒绝(<理由>)`。

- `已转` 与 `已完成` / `已拒绝` 入索引段；`已转` 的「依据」[必须] 指向真实编号或 change 名。
- 理由：T 的价值是「不丢失」，终态只需表达去向，不需要修 / 立项语义。

### D4 「关联」列的解析口径

「关联」写 M / D / F 编号（逗号分隔，可空）。checker 断言：非空时每个编号 [必须] 在对应册可解析（开放表或索引段），否则红。允许 `待登记:` 前缀表示尚未登记的候选。

- 理由：与 M 册「子项」列同构（跨册引用可解析），避免两套引用语法。

### D5 T 候选重定由本 change 执行

`add-workitem-roadmap-model` 的甄别清单标出 T 候选；本 change 在其后用 `retype` 事件把候选行搬入 T 册（编号保留、前缀改），「关联」列按原行内容或清单建议填写。

- 约束：一次重定一条事件；重定后原册投影行消失、T 册出现同名编号；[禁止] 批量重写事件流。

## Risks / Trade-offs

- [Risk] T 册成为「什么都往里塞」的垃圾桶 → checker 只做结构断言，判型质量靠登记时的判据段 + 人复核；`ledger-standards.md` 写明 T 判据三条（学习 / 探索 / 未到时机）。
- [Risk] T 与 D 边界模糊导致反复重定 → 甄别清单对边界行标「存疑待裁」，不自动重定。
- [Trade-off] T 无评分使「先做哪条」无机械排序 → 人为挑选，属可接受成本（T 本就不承诺节奏）。

## Migration Plan

1. 依赖 `add-workitem-roadmap-model` 的册注册表与 `retype` 已合并入本树。
2. 注册 T 册 + 空投影 → 新增 checker → `precommit` 四册绿。
3. 按甄别清单执行 T 候选 `retype`。
4. 规范面同步（§1.8 四处、`layout.dev_notes`、objects.md、四个台账 skill）。
5. 回滚：注册表条目与 T 投影可 revert；已重定的 T 行需追加反向 `retype`。

## Open Questions

无。
