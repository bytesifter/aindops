# Design

## Context

- `docs_triad()`（`worktree_merge_check.py:1646`）返回四态 `ok | missing | unfilled | structure | unreadable | template-broken | exempt` 与 `reasons[]`；缺件 reason 现只给补课**落点**（`:1680-1683`），`cross_refs` 断裂给断点明细（`:1712`）。
- `reasons[]` 被准出第 5 门与合并门禁**原样透传**（`judge()` 的 `reasons.extend(triad["reasons"])`），是唯一能到达执行者眼前的面。
- 生产者 `and-iteration-draft`：三件套缺失时创建草案（不覆盖既有文件），表态三行留空待人物确认（`draft-standards.md` §三 / §四）。
- 准出标准第 5 门现状：「任一非 `ok` / `exempt` → 按 `reasons` 的补课路径补齐后重跑」——没有指向生产者。

## Goals / Non-Goals

**Goals**：缺件时门禁给**可执行**补课方式（含生产者调用与人的确认点）；准出标准有对应义务；三件齐备时不产生噪音。

**Non-Goals**：不改 `docs_triad` 的判定语义与 fail-closed；不让门禁自动起草；不改 `and-iteration-draft` 的只读边界与「不代人选表态」。

## Decisions

### D1 指引进 `reasons`，用固定常量一条

在 `docs_triad` 结果聚合后判定：若四子项任一非 `ok` / `exempt`，`reasons` 追加**一条**固定指引：

> 三件套补课方式：`/and-iteration-draft`（输入 change 工件 + 本轮 diff）起草 → 人确认分层表态 → 重跑门禁；手写仅在无 change / 无法派生时经人判。

- 理由：`reasons` 已是执行者唯一可见面，加一行即接线；不新增字段避免消费方改契约。
- 备选：在输出 JSON 增 `remedy` 字段——否决：双源（reason 与 remedy 谁权威），且消费方要同步改。

### D2 只在「确实有缺口」时追加，且只追加一条

- 理由：避免每个缺件各带一遍指引造成刷屏；三件齐备时零提示（防「已齐备也提示缺件」的误读）。
- 判据：`any(result[k] != "ok" for k in ("requirements","design","test-plan","cross_refs") if result[k] != "exempt")`。

### D3 标准侧只加义务行，不改门禁语义

`verify-standards.md` §三 第 5 门补：三件套缺 → [必须] 先 `and-iteration-draft` 起草（草案不覆盖既有文件）→ 人确认分层表态 → 重跑；[禁止] 以手写补齐当默认路径。

- 理由：门禁仍是 fail-closed；「谁来补」是编排义务，落标准而非判据。

### D4 不自动起草

- 理由：引擎只判不产；自动起草会让门禁写产出物，违反判定器「文件 ≡ HEAD blob」自校验的前提；且表态必须人确认（§1.3），自动起草只是把人工点前移、还会制造「门禁替人表态」的假象。

## Risks / Trade-offs

- [Risk] 指引文案与 `and-iteration-draft` 的实际入口漂移 → 缓解：文案只写 skill 名与输入面（change 工件 + diff），不写参数细节；入口变更由该 skill 自身维护。
- [Trade-off] 手写通道仍保留 → 接受：无 change 的迭代确实无法派生草案，硬禁会把合法场景堵死。

## Migration Plan

1. 引擎加常量与追加逻辑；
2. `test_worktree_merge_check.py` 两态用例（缺件含指引 / 齐备不含）；
3. `verify-standards.md` 义务行；
4. 在本迭代实跑一次缺件场景确认文字可读。

回滚：删除常量与追加逻辑即回现状。
