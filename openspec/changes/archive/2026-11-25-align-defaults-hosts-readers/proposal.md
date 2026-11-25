# Proposal

## Why

`norms/defaults/agents-defaults.yaml:416` 的注释断言「唯一权威：`declaration_root.py` / `declaration_root.sh` / `cli/src/hosts.ts` 读此段」，但实测 `cli/src/hosts.ts:22` 是硬编码 `HOST_PROFILES` 表、全文无 yaml 读取；且两者字段集不同——`hosts` 段只有 `dirs` / `marker`（声明面根候选），`HOST_PROFILES` 多出 `commandsSubdir` / `machinesSubdir` / `manifestFile`（装配面布局）。未核实的事实性判断被写成规则注释，违反 `AGENTS.md` §六.6。

## What Changes

- 改 `agents-defaults.yaml` `hosts` 段注释：只声明真实读者（`declaration_root.py` / `declaration_root.sh`），删去 `cli/src/hosts.ts` 的不实断言。
- `hosts` 段与 `HOST_PROFILES` 各自声明职责并互指：`hosts` 段 = 声明面根候选目录（供声明面解析）；`HOST_PROFILES` = CLI 装配面 profile 的唯一权威（供分发布局）。
- `cli/src/hosts.ts` 头注补「本表权威地位 + 与 `norms/defaults/agents-defaults.yaml` `hosts` 段互指」；`cli/README.md` 补一句互指。

## Capabilities

本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 属注释与文档面，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- `norms/defaults/agents-defaults.yaml`（一段注释）
- `cli/src/hosts.ts`（头注）
- `cli/README.md`（一处互指）

无行为变更、无分发变更。

## 触碰路径

```text
norms/defaults/agents-defaults.yaml
cli/src/hosts.ts
cli/README.md
```
