# Proposal

## Why

AndOps 品牌统一要求 skill 命令全部以 `and-` 前缀命名，与 CLI（`and install`/`and update`）和品牌（AI Native for DevOps）一致。当前 6 个 skill 命名不统一（`audit-*` 与 spec ID `*-audit` 错位、`validate-article`、`worktree-manage` 无前缀），且 skill 目录名与 openspec 主 spec ID 不一致——需要统一为 `and-*` 并三者对齐（skill 目录 / SKILL.md name / spec ID）。

## What Changes

- 6 个 skill 目录重命名，统一 `and-` 前缀，**skill 目录名 = SKILL.md name = spec ID 三者对齐**：

| 现 skill 目录 | 现 spec ID | 新统一名 |
|--------------|-----------|---------|
| audit-norms | norm-audit | `and-norm-audit` |
| audit-design-system | design-system-audit | `and-design-system-audit` |
| audit-implementation | implementation-audit | `and-implementation-audit` |
| audit-openspec | openspec-upstream-audit | `and-openspec-upstream-audit` |
| validate-article | validate-article | `and-validate-article` |
| worktree-manage | worktree-manage | `and-worktree-manage` |

- 各 `SKILL.md` frontmatter `name` 同步更新
- openspec 主 spec 目录 `openspec/specs/<旧ID>/` 重命名为 `<新ID>/`（spec 内容不变，仅 ID/路径）
- 历史 change 中的 skill 引用**保留**（不改历史）；当前生效的 command/skill 注册清单（`andops-cli` 的注册表）用新名
- skill 内部 references/engine 等文件随目录移动，内容不改

## Capabilities

<!-- skip_specs: true —— 纯标识/路径重命名，不改任何 skill 行为契约（spec 内容不变，仅 ID 变化） -->

### New Capabilities

<!-- 无：skill 行为契约未变，仅标识重命名 -->

### Modified Capabilities

<!-- 无：spec 内容（需求文本）不变，仅 capability ID/目录名变化 -->

## Impact

- 重命名目录：`skills/` 下 6 个 skill 目录 + `openspec/specs/` 下对应 spec 目录
- 修改：6 个 `SKILL.md` 的 frontmatter `name`
- 联动：`andops-cli` 的 skill 注册清单（apply 该 change 后同步）、已部署的 command 文件（`and update` 重新生成）
- 不修改：skill 行为内容（references/engine）、spec 需求文本、历史 change
- 风险：其他项目若引用旧 skill ID（`worktree-manage` 等）会失效——README/迁移说明提示
