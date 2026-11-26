# Proposal

## Why

目标机 `/root/.andops/tmp/` 存量 5.4 MB / 23 项无任何回收动词覆盖：`bash deploy/deploy.sh prune --dry-run` 恒报「候选=空集 / `not_applicable`」，因为 `verb_prune` 的候选只来自应用镜像占用画像（`PRUNE_CANDIDATES`），本仓应用镜像清单为空因此永远空集；`andops_tmp_root()`（`:269`）虽已定义落点，但**没有枚举、没有年龄门、没有删除实现**。一次性域「用后即清」只对 `test --collect` 收证路径生效，历史非收证域与调试件没有归属通道。

影响：占盘量小但逐轮累积且无审计锚点——治理报告只能反复把同一批对象记「首次」，「下轮状态必须前进」的验收判据永远无法满足。

## What Changes

- `deploy/deploy.sh` `verb_prune` 增 `--scope images|tmp|all`（缺省 `images`，保持旧语义与 `not_applicable` 判据不变）；`tmp` 面按「域前缀 + 年龄门」枚举 `~/.andops/tmp/andops/*` 与根级一次性件，`--dry-run` 出清单（含年龄 / 大小 / 归属域），`--yes` 才删，逐条记因；非空域与无归属件只列不删。
- `norms/flow/AGENTS-deploy.md` §3.2 补 prune 的 tmp 面口径（可删性判据指向 `norms/core/reclaim-contract.md` 的「一次性域」行，不新增判据正文）。
- `norms/agents-defaults.yaml` `deploy:` 段增 `tmp_reclaim_age_days`（默认值，缺键入口内置兜底）。
- `deploy/tests/entry-contract.test.sh` 增 prune `--scope tmp` 用例（空集 / 有候选 dry-run / `--yes` 删除）。
- machines/active 声明的目标机真机验证：`--dry-run` 清单与 `--yes` 后清单递减。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 改入口 prune 动词面、流程口径与默认值，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 入口：`deploy/deploy.sh`（prune 动词面扩展，缺省行为不变）。
- 规范：`norms/flow/AGENTS-deploy.md` §3.2（口径指针）。
- 默认值：`norms/agents-defaults.yaml`（`deploy.tmp_reclaim_age_days`）。
- 测试：`deploy/tests/entry-contract.test.sh`。
- 目标机：`101`（`/root/.andops/tmp/` 存量首次可回收）。

## 触碰路径

```text
deploy/deploy.sh
norms/flow/AGENTS-deploy.md
norms/agents-defaults.yaml
deploy/tests/entry-contract.test.sh
```
