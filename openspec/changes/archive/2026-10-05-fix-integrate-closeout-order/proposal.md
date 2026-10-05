# Proposal

## Why

`and-integrate` 的 master 收口（M 链）当前**不收敛**、发布点错位。实测（myagent master，2026-10-05 两轮集成报告）：

- **归档做了却提交不了**：Step 3 归档三个 complete change 后 master 工作区变脏；Step 4 M 链因条件②「项目级无 in-progress change」不满足（master 上残留一个 in-progress change）而**跳过**——归档产物永久滞留。
- **锚点自毁**：条件③「有 complete/archived 锚点」读的是 `openspec list`；而 `openspec archive` 恰好把 complete change 移出 `changes/`（进 `archive/`，不再被 list）。**前一步把后一步的凭据吃掉** → 跳过一次后锚点永久消失。
- **发布挂错位置**：Step 2 合并后立即 push，Step 4 再 push 一次；且发布挂在「条件提交」上。`git merge` 本身是提交、工作区**不脏**，故若本轮无归档可提交，条件①不满足 → Step 4 整步跳过 → **合并永远推不出去**。

根因是一句话：**收口（merge / archive / commit / push）本应是一个原子事务，却被拆成「作业点 + 条件发布点 + 读被作业改过的状态做门控」三截。**

## What Changes

- **退役硬门控②**：master 上存在 in-progress change **不再**阻断收口/发布（按「无害残留」接受，不额外报告）。
- **锚点③降为提交信息锚点（采样定死）**：来源 = **本轮合并/归档的对象**（Step 3 动作已知）；[禁止] 引用 post-archive 的 `openspec list`（归档会消费掉 complete，导致锚点自毁）。锚点仅用于 commit message 与语义，不再作硬门控。
- **单发布点**：Step 2 合并**只本地** `merge --no-ff`，[禁止] 合并后 push；发布统一在收口末步。
- **发布与提交解耦**：收口末步 = `git add -A` → 若脏则 commit（message 锚定本轮处理对象，无则记「历史滞留收口」）→ **若 HEAD 领先 `origin/master` 则 push**（发布不挂在「脏」上）。修正「合并后工作区干净 → 步骤跳过 → 合并推不出去」的洞。
- **同步判定引擎与标准**：`skills/_shared/worktree_classify.py`（master 提交判定去 in-progress 门控）、`skills/and-integrate/SKILL.md`（Step 2 / Step 4）、`skills/and-integrate/references/integration-standards.md`（§六 M 链）。
- 本 change 为 **skill 行为标准变更**：`.openspec.yaml` 声明 `skip_specs: true`（行为正文在 `references/`，不动采用声明 spec）。

## Capabilities

### New Capabilities

无（skill 行为标准变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（`and-integrate` 的 spec 为「采用声明 + 指针」，行为正文变更不同步 spec）。

## Impact

- **skills/**：`skills/and-integrate/SKILL.md`（Step 2 去 push、Step 4 收口重定义）、`skills/and-integrate/references/integration-standards.md`（§六 M 链）、`skills/_shared/worktree_classify.py`（master 提交判定）。
- **生成物**：`.opencode/skills/` 由后续 `and update` 再生（不在本 change 手改）。
- **不涉及**：`norms/`、`cli/`、项目 `deploy/`、其他 skill（`and-verify` / `and-local-governance` 的职责与流程不变）。
- **遗留（不在本 change）**：master 上已滞留的归档产物需一次性提交排空（人工或下一次收口），本 change 只保证之后收敛。
