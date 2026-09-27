# Proposal

## Why

`organize-norms-directory` 将 AGENTS-*.md 从仓库根移入 `norms/` 子目录后，`and-norm-audit` skill 的 Step 0 存在**同目录假设**："确认存在 `AGENTS.md` 与 `AGENTS-*.md`"——重构后 AGENTS.md 在根、AGENTS-*.md 在 norms/，两者不再同目录。该 skill 在 AndOps 仓库执行审计时 Step 0 会失败。需要将 skill 的规范定位从"假设同目录"改为"经 AGENTS.md 路由表定位规范文件"，符合 skill 自身声明的"规范驱动、不写死路径"原则。

## What Changes

- 修改 `skills/and-norm-audit/SKILL.md` Step 0：从"确认存在 `AGENTS.md` 与 `AGENTS-*.md`（同目录假设）"改为"读根 `AGENTS.md` 路由表（§二 层归属表），经其路径定位 `AGENTS-*.md`（如 `norms/AGENTS-x.md`）与 `agents-defaults.yaml`"
- 同步 `references/audit-dimensions.md`：确定性检查（§六.4 引用目标存在）从"`./AGENTS-x.md` 是否存在"改为"按路由表解析路径后判断目标存在"
- 不改其他 4 个 audit/validate skill（已核实它们只读 AGENTS.md 路由表定位适用规范，无同目录假设）
- 不改变审计维度的判定语义，只改规范文件的定位方式

## Capabilities

### New Capabilities

<!-- 无 -->

### Modified Capabilities

- `norm-audit`: 规范定位从"假设与 AGENTS.md 同目录"改为"经根 AGENTS.md 路由表解析规范文件路径"，消除对 norms/ 目录重构的依赖

## Impact

- 修改：`skills/and-norm-audit/SKILL.md`（Step 0）、`skills/and-norm-audit/references/audit-dimensions.md`（引用目标检查）
- 不修改：其他 skill、规范正文、cli、docs
- 依赖：`organize-norms-directory` 完成（AGENTS-*.md 已在 norms/，路由表指向 norms/）
