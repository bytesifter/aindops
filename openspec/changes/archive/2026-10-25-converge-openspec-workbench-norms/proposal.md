# Proposal: converge-openspec-workbench-norms

## Why

工作台体例规范存在三处形态瑕疵（2026-10-25 remove-specs 探索链发现，其中一处在其实施中已被实证）：① **主题错置**——tasks.md 组织规则（任务内容边界、收口指派禁令、闭环触发归上层、功能点配对、三类任务归类）的权威源落在 `norms/AGENTS-test.md` §4.1「TDD 原则」，而其第一句即「每个 OpenSpec 变更的 tasks.md……」——这是变更工作台产物组织规则，不是测试规则；② **适用场景判据缺失**——规范定义了 openspec 的身份边界、产物纪律、流程分治与装配要求，唯独未定义「什么工作该开 change」，正向判据缺失使「工作台不装流程编排」只剩排他面、没有正向面；③ **身份残留**——`AGENTS-openspec.md` 标题仍为旧名「OpenSpec Skill 协作契约」，内容早已是引擎边界 + 工作台体例。

## What Changes

- **适用场景判据（宽解，已裁定）**：`AGENTS-openspec.md` §一 增「适用场景」条款——openspec change 承载**迭代交付类工作**（有实现物、有验证物的工作单元：能力 / 规范 / 文档 / 工具的演进皆属之，即业务实现与业务测试）；[禁止] 承载流程编排（判据见 tasks 组织规则）与纯探索（探索走会话探索模式，结论落 design.md 或另立 change）。
- **tasks 组织规则迁家**：将 `AGENTS-test.md` §4.1 的 tasks.md 组织规则正文（任务内容边界、收口指派禁令、闭环触发归上层、功能点配对、三类任务归类、TDD 循环排列）迁至 `AGENTS-openspec.md` §二（该节现为「见 AGENTS-test §四.1」的委托指针，迁家即反转委托方向）；`AGENTS-test.md` §4.1 保留章位改为指针，不再承载该主题正文（单一权威，宪法 §六.7）。
- **标题去旧名**：`AGENTS-openspec.md` 标题与自我描述由「OpenSpec Skill 协作契约」改为「OpenSpec 变更工作台规范」。
- **引用面同步**：`AGENTS-openspec.md` §三钩子表「依据」列及其他 norms 中指向「AGENTS-test.md §四.1」的 tasks 组织引用，改指新权威位置。

## Capabilities

### New Capabilities

（无。本 change 为规范正文组织调整与判据增补，无 spec 级行为变化；`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无。规范文件变更按宪法 §六.9 走 change 流程且不建 spec delta。）

## Impact

- **文件**：`norms/AGENTS-openspec.md`（标题、§一 增条款、§二 由指针变权威正文、§三钩子表依据列、元数据）、`norms/AGENTS-test.md`（§4.1 改指针、元数据）。
- **机械校验**：`check_norms.py` 须保持 0 errors（章号连续性 / 引用锚解析 / 模态纪律）。
- **行为不变**：不新增守卫脚本，不改任何 skill / cli 行为；规则实质内容零变化——只动「规则住在哪」与「补一条缺失的判据」。
