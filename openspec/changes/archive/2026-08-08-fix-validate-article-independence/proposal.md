## Why

`validate-article` skill 在可移植性上有两处耦合缺陷，破坏其作为"可整体复制分发单元"的独立性：

1. `SKILL.md:103` 引用「遵循 D8」——D8 定义在 change 内部的 `design.md`，skill 生命周期远长于 change，归档后成为悬空引用，且 D8 本身是冗余间接层。
2. `SKILL.md` description 与 Step 0 硬编码 `articles/`、`docs/` 目录——这是单个项目的个人约定，非通用标准，换项目即失效。

skill 作为用户级共享能力，应自包含、不依赖任何 change 内部编号或外部规范文件路径。

## What Changes

- 删除 `SKILL.md` 中的「遵循 D8」引用，将语言策略直接内联进 SKILL.md，不再指向任何 change 内部设计编号。
- 删除 `SKILL.md` 中对 `articles/`、`docs/` 目录的硬编码断言，改为「用户显式给出路径为主，`articles/`、`docs/` 仅作可选兜底」。
- 更新 `references/article-types.md` 中可能存在的 myagent 项目引用（如有）。
- 同步更新 `add-validate-article-skill` change 中受影响的 spec 需求描述（若该 change 已归档则更新归档 spec，否则更新 change 内 spec）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `validate-article`: 修改「跨项目可用」需求——输入定位从「在 articles/ 或 docs/ 下定位」改为「用户显式指定路径为主，可选兜底扫描」，消除对单一项目目录约定的依赖；并确保 skill 自包含，不引用 change 内部设计编号或外部规范文件路径。

## Impact

- 修改 `skills/validate-article/SKILL.md`（语言策略内联 + 输入定位逻辑）
- 不涉及 `lint.py`（L1 确定性逻辑无行为变化）
- 不涉及 `references/scoring-rubric.md` / `red-lines.md`
- 需同步 `sync.sh` 重新部署到 `~/.config/opencode/skills/validate-article/`
