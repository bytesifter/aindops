# Design

## Context

登记写入口是 `ledger.py append`：schema 校验 + 幂等 + CAS + 提交，但不调用两个台账 checker；`precommit` 才封装 `check_issue_ledger.py` / `check_demand_backlog.py` 做投影对拍与结构断言。§七 纪律四针对「登记时人写上一行」的复核义务；§十 针对「落库后 / 收口时」的机械断言。原句把前者写成「无机械校验阶段」，在读者看来像全局断言，与 §十 冲突。

## Goals / Non-Goals

**Goals:**

- 用「时点」区分两条规则：登记时无即时校验、precommit / 收口有机械断言。
- 保留纪律四的实操义务（顺带复核上一行记法）。
- `check_norms` 不新增 advisory。

**Non-Goals:**

- 不改 checker 实现、不改 `append` 行为、不改评分权重。
- 不新增第三条纪律或改 §七 其它条。

## Decisions

### D1 用「即时 / 收口时点」而不是删掉其中一句

删纪律四会让登记动作失去「上一行记法」的人工复核提示；删 §十 的 checker 断言会低估机械兜底。正确做法是把两句绑定到不同时点。**备选**：把 §十 改成「仅提示」——与 `precommit` 实际阻断不符。

### D2 只改纪律四，不动 §十

§十 已是 checker 的权威表述；在纪律四处补「时点不同」即可消歧。§十 不再重复纪律四的义务，避免第二处维护。

## Risks / Trade-offs

- **时点边界仍靠人判**：`append` 与 `precommit` 之间可能隔着多次写入；纪律四的「顺带复核」仍是人工义务，无法机械化为「每次 append 前跑 checker」（会拖慢单条写入）。本 change 明确这是设计选择，不是漏洞。
