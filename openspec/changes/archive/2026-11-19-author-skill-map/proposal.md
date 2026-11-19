# Proposal

## Why

目标 skill 清单与五环图已经在固化轮写进了 `docs/reference/skill-map.md`（含 28 个可调用 skill、远期占位、命名口径），但：

1. 它**没有 change 归属**——不在任何 change 的交付物里，准出时无从核对；
2. 它写的是**目标态**，而当前树仍是 17 skill；拆分（`split-skills-single-mode`）完成后必须逐名对齐；
3. 五环图只在 reference 出现，`docs/architecture/system-model.md` 与 `loops.md` 仍是最初的文字描述，需要在 reference 里把「图 ↔ 表」对齐，避免两处口径漂移。

## What Changes

- **把 `docs/reference/skill-map.md` 收口为本 change 的正式交付物**：与拆分后的 28 个目录逐名一致（含 `.dsh/skills` 与 manifest）。
- **五环图与现状段对齐**：定义 / 实现 / 环境三张闭环图按最终 skill 名更新；发布 / 运营留白段保留；图上标注「现状（日期）」。
- **占位口径复核**：远期占位只作为「能力行」存在——不出现 `and-` 目录名、不写 `/` 命令形态、不计入 `mode-matrix`。
- **文档地图登记保持**：`docs/README.md` 的四处登记（类型表 / 阅读路径 / 目录树 / 文档清单）已在固化轮完成，本 change 只复核不重复添加。
- **不新增架构正文**：`system-model.md` 仍是架构单一权威；skill-map 只做查表，不复制模型正文。

## Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

## Impact

| 面 | 触点 |
|---|---|
| 文档 | `docs/reference/skill-map.md`（对齐 28 目录、图更新）、`docs/README.md`（复核登记） |
| 守卫 | `check_docs.py`（文档地图链接与体例） |
| 依赖 | 必须在 `split-skills-single-mode`（拆出 28）与 `move-version-placeholder-to-docs`（删 1）、`add-iteration-draft`（加 1）之后执行最终对齐 |
| 不覆盖 | `mode-matrix.md`（归 split change）、各 skill 行为 |
