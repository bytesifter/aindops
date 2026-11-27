# Proposal

## Why

同一主题（docs 布局全集）的权威在两处清单上不一致，读者与下游照默认值搭目录会搭出规范不认的布局。

- 规范侧已把 `reference/` 收入：`norms/core/AGENTS-docs.md:31`（子目录「条件必建」清单含 `reference/`）、`:122`（层 2 顶层规划层枚举含 `reference`）、`:46`（契约类文档落点 `docs/reference/contracts/`）。
- 默认值侧仍缺：`norms/agents-defaults.yaml:103-114` 的 `layout.docs` 树（getting-started / charter.md / architecture / technical / concepts / user-guide / api-reference / developer-guide / assets）无 `reference/`。而 `AGENTS-docs.md:31` 自己把「完整布局」的权威指给了 `layout.docs`——权威与被指方不一致。
- 项目 context 侧滞后：`openspec/config.yaml:19-20` 的「参照系」行仍只列 `charter.md`、`architecture/`、`user-guide/`；本仓实际已落 `docs/technical/`、`docs/concepts/`、`docs/reference/contracts/`，三者均未反映。AI 按 context 取落点即回落到旧三目录。

F-152 登记；复核（2026-11-27，本树）两处均成立。F-128 的「`docs/reference` 未在规范枚举」一项已由规范正文承载（`:31` / `:122`），故 F-128 关闭，其残余的「默认布局无挂靠位置」由本 change 吸收。

## What Changes

- `norms/agents-defaults.yaml` 的 `layout.docs` 树补 `reference/` 目录行（归类为参考文档——查表用，含 `contracts/` 子层），与 `AGENTS-docs.md` §1.2 的层 2 枚举对齐。
- `openspec/config.yaml` context 的「参照系」行补 `technical/`、`concepts/`、`reference/contracts/`，与 `AGENTS-docs.md` §1.8 的层 2 枚举对齐。
- 判据以 `norms/core/AGENTS-docs.md` §1.2 / §1.8 为准；[禁止] 在本 change 内改层 2 枚举、新增文档类型或改 `layout.docs` 其他段（`reference` 的类型裁决已由规范正文承载，不重开）。
- 不改 `docs/README.md` 的类型表（已声明 `reference` 为类型）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `norms/agents-defaults.yaml`（`layout.docs` 树一行）
- `openspec/config.yaml`（context 「参照系」一行）
- 分发面：`norms/` 随 `and update` 复制 → 下游项目按默认布局搭目录时会建 `docs/reference/`
- 校验：`check_norms.py` / `check_docs.py` / `check_declaration_keys.py` 复跑（`layout.docs` 属取值面，不触发 core 快照重生成）
- 台账承接：F-152（F-128 同批关闭）

## 上游引用

- docs 子目录必建 / 条件必建与层 2 枚举：`norms/core/AGENTS-docs.md` §1.2、§1.8
- 契约类文档落点：`norms/core/AGENTS-docs.md` §1.2（`docs/reference/contracts/`）
- 默认值分离原则：根 `AGENTS.md` §六.5（可迭代默认值集中 `agents-defaults.yaml`）
- 台账承接：F-152
