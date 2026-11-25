# Proposal

## Why

同一条派发动作被两侧规范要求出不同的树名与分支名：`norms/AGENTS-openspec.md` §「分支兜底」要求 DSH 宿主 `create_worktree` 的 name [必须] 传 **change 名**、分支写 `feature/<change>`；`skills/and-workitem-register/references/ledger-standards.md` §8.1 要求批次派发建**一棵** `<feat_dir>` 树、分支 `feature/<feat_dir>` 承载 N 条 change。按前者执行即违派发标准，按后者执行即违 openspec 条；批次形态只能靠 `git worktree add` 绕行，`dispatch-verify` 的「三名一致」校验也与 openspec 条的字面冲突。

## What Changes

- **裁决方向**：改规范侧。`norms/AGENTS-openspec.md` 的「分支兜底」段增**批次派发例外**——批次派发（一次派发把 ≥1 条台账项锁进同一迭代）场景下，树名 = `<feat_dir>`、分支 = `feature/<feat_dir>`，change 与分支的对应关系由迭代页脚 `**change 清单**` 声明承载（该条自身 §「迭代与 change 的关系」已声明「worktree / 分支与 change 无绑定」）。
- 单 change 场景保留原规则（DSH `name` = change 名、分支 `feature/<change>`），不弱化身份锚。
- 两处互指：openspec 条指 `ledger-standards.md` §八；派发标准 §8.1 指回 openspec 条，[禁止] 各自复述对方判据。
- 判定机械化：批次树判据 = `feat_dir` 与任一 change 名不等 ∧ 台账存在指向该树的承接行；该判定已由 `ledger.py dispatch-verify` 的「三名一致」断言覆盖，本 change 不再新增守卫。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本 change 只裁决规范条款，纯规范面，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 规范：`norms/AGENTS-openspec.md` §「分支兜底」段（增例外与判据，保留单 change 规则）。
- 随包标准：`skills/and-workitem-register/references/ledger-standards.md` §8.1（加指针，不复述）。
- 无代码改动；`skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py` 应保持 rc=0。

## 触碰路径

```text
norms/AGENTS-openspec.md
skills/and-workitem-register/references/ledger-standards.md
```