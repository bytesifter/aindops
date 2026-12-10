# Proposal

## Why

同一份 `pick_n` 语义在规范内有互斥的两说：`norms/flow/AGENTS-priority.md` §一 把「取数上限」列为落在 `agents-defaults.yaml` 的数值之一（`:15`），而同文件 §六 明写「全量展示、`pick_n` 只作推荐批次提示位、无硬上限」（`:22`、`:101`），`norms/agents-defaults.yaml:406` 的注释也写「非过滤；批次条数由人挑，无硬上限」。派发取数与定级消费方按 §一 读会以为存在截断上限，按 §六 读则不会——同文件两说，判据不确定。

## What Changes

- `norms/flow/AGENTS-priority.md` §一（`:15`）「取数上限」改为**「取数提示位」**，与 §六 / `agents-defaults.yaml` 注释同词，消除唯一矛盾源。
- 不改任何判据数值（`priority` 段的权重、分带切线、`pick_n` 取值一律不动）。
- 验收判据机械可检：`grep "取数上限"` 在 `norms/` 全域 **0 命中**。

## Capabilities

（无——单处措辞与同词化；`skip_specs: true`，依据 `AGENTS.md` §六.9）

## Impact

- **规范**：`norms/flow/AGENTS-priority.md:15`（一处措辞）。
- **装配副本**：`.dsh/` 与 `.opencode/`（若存在）下的 skill 副本不含该文件（norms 不复制进项目，只持指针），无副本同步面。
- **消费方**：`aind-workitem-grade` / `aind-workitem-dispatch`（引用 §一 / §六，措辞统一后无歧义）。

## 触碰路径

```
norms/flow/AGENTS-priority.md
```
