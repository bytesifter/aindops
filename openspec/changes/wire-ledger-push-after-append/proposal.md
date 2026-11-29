# Proposal

## Why

台账写链的义务已经写成「落库含推送」，但**没有执行者**，于是每笔写动作都只留在本地：

- 标准侧义务已成文：`./skills/and-workitem-register/references/ledger-standards.md` §9.1-4「`rev-list --count origin/master..master > 0` → `push`……origin 不可达 → 记 `push deferred`，不阻断写动作，下一动作顺带补推」，§九 结论句「`ledger.py append` **自动提交**（committer = ledger CLI）」。
- 实现侧零命中：`skills/_shared/scripts/ledger/ledger.py` 全文无 `push` / `origin`（`commit_event` 只做 `git add` + `git commit`，`~1008-1050`；`grep` 两词零命中，2026-11-29 复核）。
- 后果（台账实录）：2026-11-26 一轮 14 笔 `docs(ledger)` 提交全部滞留本地（`origin/master..HEAD=28`）；本轮派发的 3 笔同样靠人工 `git push` 才发出。跨机协作窗口内他方读不到登记 / 关闭 / 派发，派发取数与关闭归口可能基于陈旧台账。
- 文字与实现两挂（标准说了、引擎没做、调用方靠记忆），正是 `ledger-standards.md` §9.2「落库验收」无法机械复核的根源。

**Why now**：本轮已实证「同批次内 append 3 笔 + 人工 push」的补救形态；把推送做成引擎行为可以一次性消掉这条人工记忆义务。

## What Changes

- **引擎承接推送（修法 ①）**：`commit_event` 成功后新增 `_push_ledger`——`git -C <root> push` 当前分支（有 upstream 才推；无 upstream → `skipped_no_upstream`），并在每次写动作顺带补推此前 `deferred` 的提交（`push` 语义天然覆盖 0..N 提交，无需单独 re-push 队列）。
- **失败语义分两档（不混同）**：
  - **完整性失败**（渲染 / `git add` / `git commit`）= 既有回退：移除本次事件行并报错（保持现状）；
  - **可见性失败**（push 非 fast-forward / 无权限 / 网络不可达）= **不回退**，记 `push: {attempted: true, ok: false, status: "deferred", reason}`，[禁止] `--force`，写动作仍判成功落库。
- **结果面可见**：`append` CLI 输出新增 `push` 段（`pushed` / `deferred` / `skipped_no_upstream` + `reason`）；`commit_event` 返回体同字段，供调用方在报告里写明「本地已提交、远端待补推」。
- **标准面把执行者写实**：`ledger-standards.md` §9.1-4 补「由引擎在 append 内执行（committer 侧）；deferred 不回退、下一动作顺带补推」；§9.2 落库验收补 `git rev-list --count @{upstream}..HEAD` 为零的机械判据。`and-feature-admit` 的台账归口条「append 即自动提交推送」因本 change 成为事实，只补一条指针到 §9.1-4，[禁止] 复述判据。
- **Non-goal（修法 ② 不采纳）**：不把推送义务改回调用方。理由：引擎是唯一写入口，义务放调用方等于没有唯一承担者——这正是当前失败的形态；措辞让步只把「文实两挂」变成「文实一致但义务失守」。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——本 change 补实现与措辞落点，台账事件闭集与四态语义均不改）

## Impact

- `skills/_shared/scripts/ledger/ledger.py`（`commit_event` / `_push_ledger` / `append` CLI 输出）
- `skills/and-workitem-register/references/ledger-standards.md`（§9.1-4 执行者与失败语义、§9.2 验收判据）
- `skills/and-feature-admit/SKILL.md`（台账归口条补指针）
- 台账承接：F-176（本 change）
- 测试：`skills/_shared/tests/test_ledger_push.py`（新，本地 bare 仓作 origin fixture）

## 上游引用

- 落库义务与提交语义：`./skills/and-workitem-register/references/ledger-standards.md` §九（引用基准 = 仓库根，下列同）
- 推送判据与 `deferred` 语义：同文件 §9.1-4
- 写入口与事件闭集：同文件 §十
- 产物必达（落库的判据依据）：`./skills/_shared/references/base-definition.md` §二
- 失败纪律（[禁止] `--force`）：`./skills/_shared/references/safety-redlines.md` §三
- 先例：change `ledger-event-store`（事件面与提交即落库）、`ledger-write-chain`（写链 D1-D4）

## 触碰路径

```text
skills/_shared/scripts/ledger/ledger.py
skills/and-workitem-register/references/ledger-standards.md
skills/and-feature-admit/SKILL.md
```
