# Proposal

## Why

规范正文里对「实况」的断言（版本格式、计数、路径）没有任何机械对拍：根 `AGENTS.md` §六.6 立了「规范事实纪律」，但执行全靠自觉。本轮已实证三类失真——§六.2 的版本分派与 29 份 `SKILL.md` 实况冲突（29/29 用 frontmatter `x.y.z`，仅 3/29 有结尾页脚）；计数断言把声明位与措辞写死；规范正文的计数示例停在 14 / 16 / 17，且 `norms/defaults/` 退役层名仍被 `norm-ownership-contract.md` 引用（本轮只读探测：仓内前缀路径 199 处、11 处不存在，其中含退役层名）。

## What Changes

- **版本分派改写**（`AGENTS.md` §六.2）：结尾「最后更新 / 版本」字段 [必须] 约束**规范正文 / 标准 / `docs/`**；`skills/**/SKILL.md` 的版本唯一锚 = frontmatter `version`（`x.y.z`），不要求结尾字段。**BREAKING**：3 份双锚 `SKILL.md`（`aind-feature-assess` / `aind-requirement-harvest` / `aind-worktree-audit`）删页脚。
- **计数示例去数字**（`norms/core/AGENTS-skill.md` §7.2）：`[禁止] 维护第二份清单或 14 / 16 / 17 计数` → `[禁止] 在本文件维护第二份清单或计数`，消除会过期的载体。
- **计数断言改声明驱动**（`check_norms.py`）：声明位缺失 → 记 note 不报 error；声明位存在 → 强断言目录数，措辞不再成为红因。
- **新增 `norm-path-existence` 规则**（`check_norms.py`）：规范正文反引号内的**仓内产物路径**必须存在；外置落点（`norms/project/` 等）与示例白名单豁免；退役层名（`norms/defaults/`）单独记 note。首版 `warning`，同一 change 内收敛后转 `error`。
- **存量清理**：`norms/defaults/` 引用清零；`skills/_shared/norms_resolver.py` docstring 层目录对齐 `core / flow / team`。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 规范正文：根 `AGENTS.md` §六.2、`norms/core/AGENTS-skill.md` §7.2、`norms/core/norm-ownership-contract.md`
- 守卫：`skills/_shared/tests/check_norms.py`（规则注册 + 计数断言改造 + 新规则）与单测
- 产物：3 份 `SKILL.md` 页脚、`skills/_shared/norms_resolver.py` docstring
- 文档页脚：`docs/reference/mode-matrix.md`、`docs/reference/skill-map.md`
- 下游副本随包更新；无 spec 级行为变化

## 触碰路径

```
AGENTS.md
norms/core/AGENTS-skill.md
norms/core/norm-ownership-contract.md
skills/_shared/norms_resolver.py
skills/_shared/tests/check_norms.py
skills/_shared/tests/test_check_norms.py
skills/_shared/tests/test_check_norms_skill_checks.py
skills/aind-feature-assess/SKILL.md
skills/aind-requirement-harvest/SKILL.md
skills/aind-worktree-audit/SKILL.md
docs/reference/mode-matrix.md
docs/reference/skill-map.md
```
