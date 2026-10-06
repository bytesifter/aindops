# Proposal

## Why

`./norms/AGENTS-test.md` §一 的分层只给了「运行成本 / 基础设施依赖」一根轴（单元 / 系统内 / 端到端），**没有「被测对象」维度**。测「仓库结构与契约」（层级依赖方向、禁用依赖、入口指针形态等）的守卫测试因此无归属；更严重的是，部分守卫以规范正文为断言对象，随正文演进必然过时——实测一批守卫因断言旧 `AGENTS.md` 内容集体变红，是构建期门禁开不起来的直接原因。与此同时，`§五` 语言专项的默认指针（"各语言 layout"）与 `§二` 的 `layout.test` 口径不一，属规范自身的一致性小缝。

## What Changes

- **修改** `./norms/AGENTS-test.md` §一：新增 §1.2「守卫 / 结构测试」——补「被测对象」维度，明确守卫测试按运行成本归单元层；[必须] 只断言结构 / 契约 / 指针；[禁止] 以规范正文（`AGENTS-*.md` 内容）为断言对象；[推荐] 与产品行为测试分开组织
- **修改** `./norms/AGENTS-test.md` §五：脚注默认指针与 §二 统一（测试分层默认指 `layout.test`，包结构默认指各语言 layout）
- 同步元数据（最后更新 / 版本 1.2 → 1.3）
- 纯规范正文变更，无行为 spec 变更，`.openspec.yaml` 声明 `skip_specs: true`（对齐 `AGENTS-openspec.md` §一 与根 `AGENTS.md` §六.9）

## Capabilities

### New Capabilities

无（本 change 为规范内容变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改任何 `openspec/specs/` 下能力）。

## Impact

- **规范体系**：`./norms/AGENTS-test.md` §一 新增 §1.2 + §五 指针统一 + 尾部元数据（对齐 §六.2）
- **程序项目**：守卫 / 结构测试获得明确归属与约束，"守卫复述规范正文导致过时"从实测问题升级为规范禁止项
- **无代码 / 无 API / 无 spec 变更**：不触碰 `openspec/specs/`、`skills/`、`cli/`
