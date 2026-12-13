# Proposal

## Why

`norms/core/AGENTS-audit.md:40` 声明「白名单豁免形态见 `./norms/agents-defaults.yaml` `audit.tree_view.whitelist` 段（§六.5）」，但取值面 `norms/agents-defaults.yaml` 的 `audit.tree_view` 段（:539-556）实际仅含 `shingle_similarity` / `shingle_ngram` / `candidate_pool_cap` / `scan_scope` / `exclude` 五键，无 `whitelist` 键——P3 断层「权威面声称存在而缺失」（台账 F-212）。引擎侧按可选段解析（`skills/aind-project-audit/scripts/tree_view.py:51` 缺省 `whitelist_patterns=[]`、`:98-100` 缺段即空表），2026-12-13 审计三轮 29 条孤立候选全部 `whitelisted=false`，豁免机制空转；检查格子 C7（`AGENTS-audit.md:111`）`blocked_by=白名单` 同被卡。

## What Changes

- `norms/agents-defaults.yaml` `audit.tree_view` 段补种 `whitelist:` 键，收编三类孤立豁免 pattern：`cli/templates/**`（CLI 运行时装配消费）、`skills/_shared/templates/**`（分域细则行内反引号路径引用消费）、`skills/_shared/references/declaration-contract.md`（生成快照机制）。
- `audit.tree_view.exclude` 键（已存在）补 `cli/node_modules/`（gitignored 依赖件本不该进节点集，落 exclude 更准）。
- 引擎零改动；`AGENTS-audit.md:40` 声明句不动（补种后声明自洽）。
- `AGENTS-audit.md` C4 / C7 格子随行注记「whitelist 已就位」（视 apply 阶段探查结果定）。

## Capabilities

本仓 OpenSpec 不设 specs（`AGENTS.md` §六.9），本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

- 无。

### Modified Capabilities

- 无。

## Impact

- 涉改文件面：仅 `norms/agents-defaults.yaml`（+ 视 apply 阶段探查结果的 `norms/core/AGENTS-audit.md` C4 / C7 注记）。
- 消费方 `skills/aind-project-audit/scripts/tree_view.py` 读取该段（:98-100 解析、:240 fnmatch 匹配），本 change 不改引擎代码。
- 生效后影响：C4 孤立扫描 29 条候选按四类豁免 / 排除归零；C7（条款无高相似双写）白名单阻塞解除。
- 关联追踪：Q-4 (c) 类的引擎建边精度问题（行内反引号引用不建边）单独立项，不阻塞本 change。
