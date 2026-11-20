# Tasks

## 1. 查询动词面

- [x] 1.1 `ledger.py query`：五维过滤（ledger / status / domain / priority / score 阈值）+ id 列表，JSON stdout；验证：单测覆盖各维组合与空集形态
- [x] 1.2 `ledger.py stats`：开放数 / 状态分布 / 按月净增（事件 ts 重放）/ 在途数 / 派发批次链；验证：fixture 事件集 stats 快照比对，月切分边界用例
- [x] 1.3 查询面文档：`cli` 侧或 `ledger.py --help` 动词说明与输出 schema 注释；验证：`--help` 输出与单测断言一致

## 2. 派发面事件源化

- [x] 2.1 `derive_in_flight` 改重放 dispatch / close 事件流（D2），md 状态列不再作判据源；验证：单测「有 dispatch 无终态 = 在途 / close 后不在途 / carry 终态识别」，与旧实现结果对拍 fixture
- [x] 2.2 `dispatch-plan` / `dispatch-verify` 消费新在途源，输出结构不变；验证：以本批九行事件重放，plan 候选集与锁定现场一致（九条不再出现在候选）

## 3. 受理判定动词

- [x] 3.1 `ledger.py accept`：四问判据结构化（范围 / 理念 / 证据强度 / 在途同源）→ 四态 finding + 依据指针，结果经 append 写回（D3）；验证：四态各一 fixture 用例，拒绝态必须带被拒对象 id 否则引擎拒收
- [x] 3.2 受理判据落 `ledger-standards.md`（四问正文与四态处置）+ `and-workitem-register` 登记预检接线（先 accept 后 append register）；验证：SKILL 与 references 指针到位、契约守卫 rc=0、演练一次真实登记预检留痕

## 4. 复发与拒绝落点

- [x] 4.1 lineage 语义化：close 带 resolution、reopen 计数 +1 保首次编号（D4），投影去向列带「复发<count>（首次 <first>）」前缀（实现注记：编号列保持纯 ID 以兼容 checker ID_RE，design D4 已记）；验证：fixture「close → 同源 register」链投影快照，count 与 first 正确
- [x] 4.2 问题侧状态闭集扩「已拒绝(<change 或 理由>)」+ 拒绝行投影索引段 + checker 闭集断言同步（D5）；验证：拒绝行 checker 绿 / 非闭集值仍红；`AGENTS-priority.md` D2 取数协议补 lineage.count 指针（判据数值不动，独立提交）

## 5. 集成验证

- [x] 5.1 全链回归：query / stats / accept / dispatch-plan / append / render 全动词单测 + 两本 checker + precommit 全绿；验证：命令序列 rc=0 留痕
- [x] 5.2 真实场景演练：以本批次（`ledger-systemization` 九行）事件流跑 stats 与 dispatch-plan，输出与锁定现场一致；验证：演练 JSON 留痕入 test-reports

## Workflow follow-up

- 同树实施顺序：`ledger-event-store` 先行，本件其后（硬依赖）。
- 归档（admit）后按承接关闭复核 D-11 / D-15 两行（经 `ledger.py append close`，resolution 引用本 change）。
