# Proposal：add-modality-guard-and-spec-version-sync

## Why

2026-10-23 对 skill 体系的实测审计发现两处「守卫看不见」的漂移面，二者都位于确定性校验的盲区，随规则密度上涨会持续恶化：

1. **skill 层模态无守卫（发现 A）**：norms 的模态统一（`[必须]/[禁止]/[推荐]`，禁 SHALL/MUST）由 `check_norms.py` 硬校验，但校验域仅 `norms/`；`skills/` 下的 SKILL.md 与 references/ 实测混入 7 处 SHALL（6 处边界声明 + 1 处实质规则 `verify-standards.md:117`），无任何检查器覆盖，只能靠人审。
2. **行为契约式 spec 设计内漂移（发现 C）**：契约式 spec（`and-feature-qualify` / `and-feature-admit` 各 6 条、`and-machine-manage` 12 条 requirement）复述行为正文，且其自身场景声明「行为正文变更不同步 spec」——references 演进后，spec 内的复述文本静默过时。`check_skill_contracts.py` 的指针式检查（I3）只验证「不复述声明存在」，不验证复述文本是否仍为真。

## What Changes

- **守卫扩展**（`skills/_shared/tests/check_skill_contracts.py`，顺延现有 I1–I3 编号）：
  - **I4 模态统一**：`skills/**/*.md` 与 `skills/**/*.py`（含 `_shared/`；豁免 `_shared/tests/` 守卫脚本自指内容）模态只用 `[必须]/[禁止]/[推荐]`；`SHALL`/`MUST` 出现即报（md 侧代码块与行内代码豁免）。
  - **I5 spec 版本对齐**：`openspec/specs/and-*/spec.md` 携带 `对齐版本: <v>` 声明时，[必须] 等于对应 `SKILL.md` frontmatter 的 `version`；requirement 数 >1 的行为契约式 spec [必须] 携带该声明。
- **存量修正**：13 处 SHALL/提及改写为等义方括号模态，语义不变——md 层 7 处（5 处边界/调用方义务、1 处实质规则「SHALL 作为 G3 输入」→「[必须] 作为 G3 输入」、1 处 `and-norm-audit` 维度表字面提及改写为「模态词检查」）；`_shared/` 3 个共享脚本 docstring 6 处（扩域决策 2026-10-24）。
- **规范增补**（`norms/AGENTS-skill.md`）：§四 增补 skill 产物模态统一条；§五 增补对齐版本声明条——行为正文变更 [必须] 提升 SKILL.md `version` 并同步受影响 spec 的对齐版本行。
- **spec 对齐行**：3 份行为契约式 spec（`and-feature-qualify` / `and-feature-admit` / `and-machine-manage`）Purpose 末补「对齐版本: <当前 version>」；8 份纯指针式 spec（1 条 requirement）不强制携带，携带则同受 I5 校验。
- 不变更：`check_norms.py` 管辖域（仍限 `norms/`）、CLI 行为、各 skill 行为语义（SHALL 改写为等义方括号模态）。

## Capabilities

### New Capabilities

（无——本 change 为守卫工具与规范文本变更，不新增 skill 行为契约。）

### Modified Capabilities

（无——未改动任何 `openspec/specs/` 下的行为 requirement；契约式 spec 仅追加对齐版本声明行，属元数据，按 AGENTS.md §六.9 本 change 走 `skip_specs: true`。）

## Impact

- **代码**：`skills/_shared/tests/check_skill_contracts.py`（新增 I4/I5 判定）；`skills/_shared/tests/test_check_skill_contracts.py`（补用例）。
- **规范**：`norms/AGENTS-skill.md`（§四 / §五 各增一条，更新元数据）。
- **skill 文本**：md 7 个文件 7 处（`and-feature-discard` / `and-feature-qualify` / `and-env-tidy` / `and-env-ready` / `and-machine-manage` 的 references、`_shared/references/gate-contract.md`、`and-norm-audit` 字面提及）+ `_shared/worktree_gate.py` / `worktree_merge_check.py` / `worktree_ops_gate.py` docstring 6 处改写。
- **spec 文件**：3 份契约式 spec 各加 1 行对齐版本。
- **风险**：守卫上线后存量未清会转红——任务顺序保证「先清存量、后上守卫、终检全绿」。
- **残余风险（接受）**：版本是声明不是证明——skill 侧忘 bump version 时 I5 失效；该缝隙由 `and-norm-audit` / `and-design-system-audit` 的语义审计人判兜底，详见 design.md。
