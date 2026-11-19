# Proposal

## Why

`and-version-release` 是占位桩（`version 0.0.0`，被调用即停）。只要它的目录在，DSH 就会为它生成 `/and-version-release` 命令——一个**存在但不可用**的入口，与「发布环本轮不做」的决定冲突。占位应该活在文档里（能力规划），而不是活成一条命令。

## What Changes

- **删除 `skills/and-version-release/` 目录**（含 `.dsh/skills/` 镜像副本、manifest 条目、`mode-matrix.md` 的 `release` 行）。
- **移除 checker 的占位桩专项**：`check_skill_contracts.py` 的 `PLACEHOLDER = "and-version-release"` 分支与相关断言一并删除。
- **文档引用改写**：`docs/architecture/system-model.md` §3、`docs/reference/loops.md` §5 中「`and-version-release`（占位）」改为「发布能力（未实现，见 `docs/reference/skill-map.md` 占位）」；正文仍保留发布环的职责与门描述。
- **占位事实保留**：`docs/reference/skill-map.md` 的发布占位行（release / approve / deploy / rollback）是唯一记录处，不改口径。
- **不登记旧名**：这是删除不是改名，`retired-names.yaml` 不新增条目；活跃面引用由本 change 一并清掉。

## Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

## Impact

| 面 | 触点 |
|---|---|
| skill 目录 | 删除 `skills/and-version-release/`；`.dsh/skills/` 镜像同步删除 |
| 清单 | `.dsh/.andops-manifest.json` skills 去 1 项；`docs/reference/mode-matrix.md` 删 `release` 行 |
| 守卫 | `check_skill_contracts.py`（`PLACEHOLDER` 专项）、`check_skill_residue.py`、`check_skill_copy_sync.py` |
| 文档 | `system-model.md` §3、`loops.md` §5、`docs/README.md` 文档清单（若曾列该 skill） |
| 命令面 | 少一条 `/and-version-release` |
| 依赖 | 与 `split-skills-single-mode` 顺序相关：拆分后 skill 数 28，本 change 后 27；`add-iteration-draft` 后回到 28 |
