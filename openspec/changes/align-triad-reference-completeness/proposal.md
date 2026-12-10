# Proposal

## Why

三件套「互引可检」与「豁免留痕」两条口径存在歧义，已在两个历史迭代上留下账面瑕疵（F-199 / F-200）：

1. **逐项引用的边界**：`AGENTS-docs.md` §1.8 只写「test-plan [必须] 以 `R-<n>` 标识引用其覆盖的需求项」，未判区间写法。`2026.12.09-naming-term-convergence` 的 test-plan 用「R-1…R-8」「R-1…R-4、R-8」区间承载，R-5..R-7 无单项出现——按一种读法合规，按另一种读法缺项，审计无法复现。
2. **确认人格式**：模板写「人判 + 依据 + 确认人 + 时间」，未定义确认人可否写角色。`2026.12.09-checker-consistency` 的 `e2e not_needed` 只写「人确认：2026-12-09，建议理由采纳」，无姓名——无法追溯谁批准了跳层。

两处都是**判据文本**问题，不是历史文档的造假；按 §1.8「产出义务」的存量不追溯原则，修口径、不改历史迭代。

## What Changes

- `AGENTS-docs.md` §1.8「齐备」条：
  - test-plan [必须] **逐项**引用覆盖项——每个 `R-<n>` 单独出现，`R-1…R-8` 区间只作说明、不替代逐项；
  - `not_needed` 的确认人 [必须] 非空——优先姓名，无姓名登记写「会话用户」+ 日期；
  - 明写「本判据对存量迭代不追溯，存量偏差记口径不改历史文档」。
- `skills/_shared/templates/dev-notes/test-plan.md` 表态段说明同步补确认人格式（姓名 / 「会话用户」+ 日期）。
- 历史迭代 `2026.12.09-naming-term-convergence` / `2026.12.09-checker-consistency` 的 test-plan **不改**：按存量不追溯，偏差在本 change 的验收说明里留痕。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；判据文本修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，门禁行为不变：只是把既有判据的两种读法收敛为一种。）

## Impact

- `norms/core/AGENTS-docs.md` §1.8、`skills/_shared/templates/dev-notes/test-plan.md`、`.dsh/` 镜像。
- 无代码 / checker 实现改动；未来迭代按新口径写 plan，存量不回改。

## 触碰路径

```text
norms/core/AGENTS-docs.md
skills/_shared/templates/dev-notes/test-plan.md
```
