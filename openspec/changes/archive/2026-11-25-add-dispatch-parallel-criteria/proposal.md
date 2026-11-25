# Proposal

## Why

批次派发的「能否并行」判断只存在于人的临时分析：`dispatch-plan` 只做总分降序取数，没有触碰面维度，也不留痕。错并行的代价已有实证——F-132 记录两分支各自携带台账登记提交，admit 时 `dev-notes/issues.md` / `dev-notes/backlog.md` 合并冲突，返工一轮。每次派发都要重做一次分析，结论随会话消失，下一轮无法复用。

## What Changes

- **声明面**：change 工件 `proposal.md` 新增机器小节 `## 触碰路径`（每行一个仓库根相对路径，支持 `dir/` 前缀与 `*` glob），作为「这条 change 动哪些文件」的单一权威声明。
- **取数增强**：`ledger.py dispatch-plan` 增 `parallel` 段——在途批次的声明路径集 × 候选行的路径集，输出 `conflicts` / `suggestion`（`parallel_ok` / `conflict_hint` / `undeclared`）。
- **候选路径来源**：从台账行「证据（短指针）」「影响」「去向」列的反引号路径机械抽取（标 `derived`）；已立 change 时以 `## 触碰路径` 小节为准（标 `declared`）。
- **留痕**：`dispatch` 事件 payload 增 `触碰路径集` 与 `并行判定`，批次判定进事件流，下批可直接复用。
- **skill 面**：`and-workitem-dispatch` 第 2 步呈现候选时 [必须] 展示并行判定与冲突路径；人确认仍是门，判定不阻断。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本 change 属派发引擎与台账契约实现面，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 引擎：`skills/_shared/scripts/ledger/ledger.py`（路径抽取、`parallel` 段、`dispatch` payload 键扩展）。
- 测试：`skills/_shared/tests/test_workitem_ledger.py` 增并行判定用例（有交集 / 无交集 / 未声明三态）。
- skill：`skills/and-workitem-dispatch/SKILL.md`（第 2 步呈现义务）、`skills/and-workitem-register/references/ledger-standards.md`（§八 取数判据补并行维度）。
- change 工件契约：`norms/AGENTS-openspec.md`（proposal 小节的机器可解析约定）与既有 change 工件（回溯可选，不强求）。

## 触碰路径

```text
skills/_shared/scripts/ledger/ledger.py
skills/_shared/tests/test_workitem_ledger.py
skills/and-workitem-dispatch/SKILL.md
skills/and-workitem-register/references/ledger-standards.md
norms/AGENTS-openspec.md
```
