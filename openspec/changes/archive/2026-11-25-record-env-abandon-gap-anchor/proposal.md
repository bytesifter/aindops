# Proposal

## Why

`docs/reference/skill-map.md` §6.3 的导语（`:150`）声明「每行 有 / 缺 + 指针」，且缺口行「废弃（意图入口）」已存在于 `:186`（标 `(缺)`，指向 `charter` §七 / `loops` §4），但该行没有台账锚——环境环「意图驱动废弃入口」的实际承接是台账 D-22（`add-iteration-abandon-skill`，待立项）。机制层清单因此与台账脱节：读者知道缺什么，但不知道谁在承接、进展在哪。

## What Changes

- `docs/reference/skill-map.md` §6.3「废弃（意图入口）」行补台账锚 `D-22`（含一句话承接口径）。
- 不动其它行、不改导语格式。

## Capabilities

本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）；本 change 属参考文档一行补齐，置 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- `docs/reference/skill-map.md` 一行。

## 触碰路径

```text
docs/reference/skill-map.md
```
