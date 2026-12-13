# Proposal：add-audit-conformance-dimension

## Why

审计能力 v1.2 的机械主力是树模型系（§2.1 词族 + `tree_view.py`，承载 C4 / C5 / C7 / C11 / N3 / I2 机械面），「项目实现符合 norms」的符合性维度缺位：AINDops 面向项目现实的义务条款散落在各规范正文里，检查矩阵没有系统的「义务 vs 现实」判定组——三轮审计（2026.12.11 / smoke / 12.13）的发现面集中在树结构合理性，符合性只能零散带过（N1 / C1 等近似格），语义面也没有统一的判定细则。

## What Changes

- **AGENTS-audit.md 新增组「符合性面」**：进 §3.1 组闭集；格子 = 义务簇断言，判据一律**指针**引 norms 条款锚（`文件 §锚`）——不造第二份义务投影、不复述义务正文（`AGENTS.md` §六.7 / §六.10）。
- **符合性语义模型入规范**：义务三态判定（符合 / 不符合带证据指针 / 不适用——条款条件未命中）；规范基址解析（自查 = root 含 `norms/` 布局；下游项目 = 经根 `AGENTS.md` 指针解析 AINDops 规范源，解析失败 fail-closed）——同一套格子，andops 自查与下游项目共用，不区分两个能力。
- **aind-project-audit 判定面补齐**：新增 `references/conformance-face.md`（义务抽取口径 / 三态判定 / checker 适用性判定 / 证据指针纪律）；SKILL.md 组点名清单加 符合性面。
- **机械格指针消费既有合规层**：格子引擎绑定复用 `skills/_shared/tests/` 既有 checker（check_norms / check_issue_ledger / check_demand_backlog / check_contracts / check_docs / check_trigger_load 等），零新引擎；新增一个守卫测试守住「格子引擎绑定可执行 + SKILL.md 点名清单与组闭集一致」。
- **查重边界**：对 N / D / I 组已沉淀格逐格核对归属，符合性面只收未覆盖的义务簇（`AGENTS-audit.md` §3.1 P4 自指：新增格子前查重）。

## Capabilities

### New Capabilities

（无——本仓不设 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `norms/core/AGENTS-audit.md`：§3.1 组闭集加 符合性面；§三 新增符合性面格子表；§一/§二 补符合性语义与规范基址解析；元数据 bump（1.2 → 1.3）。
- `skills/aind-project-audit/`：SKILL.md 组点名清单与义务行；`references/conformance-face.md` 新增。
- `skills/_shared/tests/`：新增守卫测试（矩阵格子引擎绑定可执行性）。
- `.dsh/skills/` 装配副本同步（`check_skill_copy_sync` 守卫覆盖）。
- 下游消费面：无 CLI / 分发行为变更；审计报告结构不变（符合性面判定行进现有「各格判定板」，报告落点与循环对账五态照旧）。
- 下游承接项：本变更为纯新增维度，**无失效条文**，无退役声明义务。
