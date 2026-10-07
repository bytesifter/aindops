# Proposal

## Why

`./norms/AGENTS-test.md` §1.2「守卫 / 结构测试」把**不运行程序即可判定**的静态检查（AST 扫源码判依赖方向、读 `AGENTS.md` / `config.yaml` 判文档内容、断言两处声明一致）归入**测试主题**，这是一次**范畴错误**：测试的内涵是「运行程序、观测行为、比对预期」，静态结构分析与文档一致性属于另外两种机制。上一轮 `add-guard-test-norms` 只堵了"以规范正文为断言对象"这一条，实测仍在漏——某程序项目一批守卫断言的其实是**项目自己的** `AGENTS.md` / `config.yaml`，现行措辞罩不住，照旧集体变红、构建期门禁开不起来。

同时，团队已声明的基线（程序项目 `ai-native-process-test-framework` spec：测试判据来自**产品需求**、不来自实现细节；`AGENTS-test.md` §一：测试按"便宜在本地"分层）与现行 §1.2 相互矛盾。继续给"守卫测试"打补丁是头疼医头；应当从**测试的对象与范围**这一根上重定。

## What Changes

- **修改** `./norms/AGENTS-test.md` §一：标题由「测试分层」改为「测试对象、范围与分层」，开头立框架四段——对象（运行时行为）/ 判据（产品需求）/ 范围（本项目 × 迭代 × 回归锁）/ 归口（静态结构约束归分析工具、声明一致性归外部审计与 §4.2 归档检查）。
- **删除** `./norms/AGENTS-test.md` §1.2「守卫 / 结构测试」整节（**BREAKING**：取消"守卫测试"这一类别名；该节无任何入边引用，删除不留悬空锚）。
- **修改** `AGENTS.md` §二 路由表：`AGENTS-test.md` 行的「用途」补"对象与范围"，保持层归属声明与实际一致（§六.1）。
- **修改** `./norms/AGENTS-code.md` L36：一句主题枚举与 §一 新主题对齐（一致性）。
- 同步 `./norms/AGENTS-test.md` 尾部元数据（最后更新 / 版本 1.3 → 1.4，对齐 §六.2）。
- 纯规范正文变更，无行为 spec 变更，`.openspec.yaml` 声明 `skip_specs: true`（对齐 `./norms/AGENTS-openspec.md` §一 与根 `AGENTS.md` §六.9）。

## Capabilities

### New Capabilities

无（本 change 为规范内容变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改任何 `openspec/specs/` 下能力）。

## Impact

- **规范体系**：`./norms/AGENTS-test.md`（§一 换题 + 立框架 + 删 §1.2 + 元数据）、`AGENTS.md`（§二 路由行）、`./norms/AGENTS-code.md`（L36 枚举对齐）。
- **下游程序项目**：守卫 / 结构测试的无归属状态由框架收敛——静态结构检查改走分析工具（如 `AGENTS-code.md` 既有 `golangci-lint` 先例）、声明一致性走外部审计与归档检查；**存量守卫的迁移由各项目自行处置，不在本 change**。
- **无代码 / 无 API / 无 spec / 无 skill 变更**：不触碰 `openspec/specs/`、`skills/`、`cli/`。
