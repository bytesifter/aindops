# Proposal

## Why

自有 skill 的加载面没有任何预算门（D-45）：29 个 `skills/aind-*/SKILL.md` 合计 **240.5KB**（最大 `aind-worktree-audit` 18.5KB、`aind-env-tidy` 13.7KB），`description` 合计 10,713 字（单条最大 774 字）。分发到多项目后加载面线性放大；当前无预算，膨胀只能靠人盯。原分析（`dev-notes/analysis/20261130-token-cost-anatomy/README.md`）已指出「当前账单影响小，价值在防未来膨胀」。

## What Changes

- 新增 `skills/_shared/tests/check_skill_budget.py` 与基线 `skill_surface_budget.json`：
  - 存量 skill：`SKILL.md` 字节数 / `description` 字数 **不得增长**（基线棘轮）；
  - 新增 skill：硬上限 `3072` 字节 / `200` 字；
  - 总量：全部 `SKILL.md` 字节和不得增长；
  - `--update` 按当前状态重写基线（有意增改须在 change 中说明理由）。
- 新增单测 `test_check_skill_budget.py`（增长 / 新增上限 / 基线内通过）。
- `AGENTS-skill.md` 增 §八「加载面预算」：基线棘轮 + 新增上限 + 长期目标（3KB / 200 字对存量分批收敛）。
- 基线初始值 = 当前 29 个 skill 实测（240.5KB / 10,713 字）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；检查器与规范文本，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，skill 行为不变。）

## Impact

- `skills/_shared/tests/check_skill_budget.py`、`skill_surface_budget.json`、`test_check_skill_budget.py`、`norms/core/AGENTS-skill.md` §八。
- 存量 skill 当前全部合规（基线即现状）；后续只拦增长与新增超限。
- 无 docs 改动；`.dsh` 镜像同步。

## 触碰路径

```text
skills/_shared/tests/check_skill_budget.py
skills/_shared/tests/skill_surface_budget.json
skills/_shared/tests/test_check_skill_budget.py
norms/core/AGENTS-skill.md
```
