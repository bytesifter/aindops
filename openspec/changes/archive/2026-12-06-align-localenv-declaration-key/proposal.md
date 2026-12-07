# Proposal

## Why

localenv 的声明面键**三处不一致**，且项目声明被静默忽略：实现读 `skills.aind-localenv`（`config.ps1:222`，逐键 `skills.aind-localenv.<key>`），但 `aind-localenv-clean` 的 SKILL.md 文档写 `skills.aind-localenv-clean.*`、`aind-localenv-migrate` 写 `.migrate.*`（回退 `.clean.*`）——用户照文档声明不会生效；退役键告警只认更早一代的 `skills.and-host-govern`；一致性测试 D5 只读 `.opencode/aindops.yaml`（本仓装配面是 `.dsh/`）→ 整段断言静默跳过。结果：项目的 `deny_list`（硬地板）、`age_days`、`scan_depth` 实际全走内置兜底，且无任何提示，声明面不可复核。

## What Changes

- **唯一键 = `skills.aind-localenv`**：clean / migrate 共用同一节（deny_list 是两者共用地板）；文档与 references 统一改到该键，删除「`.aind-localenv-clean.*` / `.aind-localenv-migrate.*`」的旧表述；单键覆盖形态 = `skills.aind-localenv.<key>`。
- **退役键告警闭集化**：`config.ps1` 的退役检测从单值 `skills.and-host-govern` 扩为四值闭集（`and-host-govern` / `and-host-clean` / `and-localenv-govern` / `and-localenv-clean`）；命中任一即 warn 并提示迁移到 `skills.aind-localenv`（旧键不解析）。
- **一致性测试读声明面根并 fail-closed**：`docs-consistency.test.ps1` 的 D5 依次解析 `.dsh/aindops.yaml` → `.opencode/aindops.yaml` → `.opencode/andops.yaml`（过渡兼容）；断言 `skills.aind-localenv` 存在、四个旧名 0 命中；找不到声明面 → 显式失败（[禁止] 静默跳过）。
- **声明面确认**：本仓 `.dsh/aindops.yaml` 已用 `skills.aind-localenv`（无需改键）；仅验证与旧名清零。
- **不变面**：不改 catalog、清理 / 迁移行为、参数默认值与兜底值；不改 `aind-localenv-clean` / `aind-localenv-migrate` 的能力边界。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 是变更工作台、不设能力规格（`AGENTS.md` §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 实现（声明面读取）：`skills/_shared/localenv/scripts/lib/config.ps1`（退役键闭集）。
- 测试：`skills/_shared/localenv/tests/docs-consistency.test.ps1`（D5 声明面根解析 + 断言）。
- 文档：`skills/aind-localenv-clean/SKILL.md`、`skills/aind-localenv-migrate/SKILL.md`（键名）；两份 skill 的 `references/` 中涉及声明键的行一并核对。
- 声明面：`.dsh/aindops.yaml`（确认 + 旧名清零）。
- 副本：`.dsh/skills/` 镜像随改。

## 触碰路径

```text
skills/_shared/localenv/scripts/lib/config.ps1
skills/_shared/localenv/tests/docs-consistency.test.ps1
skills/aind-localenv-clean/SKILL.md
skills/aind-localenv-migrate/SKILL.md
skills/aind-localenv-clean/references/
skills/aind-localenv-migrate/references/
.dsh/aindops.yaml
.dsh/skills/
```
