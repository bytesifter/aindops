# Proposal

## Why

D-41 指出「模板与规范职责分裂」：9 份 skill 模板共 95 处模态标记（`governance-report.md` 单份 58 处），模板头部自称「报告结构的唯一权威」，`AGENTS-docs.md` §1.8 又说「骨架即规则正文、不迁出」；`check_norms` 只扫 `norms/`，模板内规则不进规范审计面；模板与规范双向渗透，后续每个报告结构变更轮都要重新争论权威归属。

## What Changes

**裁决：不整体搬迁模板规则，改「结构 / 判据」二分 + 前向禁令。**

- `AGENTS-docs.md` §1.8「模板双根」条：把「骨架即规则正文」改为「**骨架即结构契约**」；明确模板 = 结构权威 + 机械读骨架，**模板内 [禁止] 新增判据正文**（判据归 `norms/` 或消费 skill 的 `references/`）；存量模态句随该模板下一次修订迁移，不单独回改历史模板。
- `skills/_shared/templates/README.md`：增「职责边界（D-41）」——模板结构权威保留；新增判据正文禁止；存量随修订迁移。
- **不迁移 95 处存量模态句**：整体搬迁会把「骨架 + 判据」拆到两处，门禁读骨架、审计读判据，双源更难对拍；成本高且收益低于「前向禁令 + 随修订迁移」。
- 两文件页脚 / 版本更新；`.dsh` 镜像同步。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；职责边界裁决 + 规范文本，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，模板与门禁行为不变。）

## Impact

- `norms/core/AGENTS-docs.md` §1.8、`skills/_shared/templates/README.md`、`.dsh` 镜像。
- 无模板正文改动、无 checker 改动；`check_norms` 0 error / 12 warning 不变。
- **裁决记录**：模板结构权威保留（不迁 norms）；判据正文前向禁止新增；存量随触及迁移。D-41 的「整体回归纯骨架」未被采纳，理由见 design。

## 触碰路径

```text
norms/core/AGENTS-docs.md
skills/_shared/templates/README.md
```
