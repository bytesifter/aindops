# Proposal

## Why

台账「只进不出」：登记 / 定级 / 关闭有能力（`register` / `grade` / `close`），**派发没有**——`ledger-contract.md` §三 生命周期里写了「派发」这个步骤名，却没有任何能力承载它。后果三次实证：① F-82 / F-83 已被 `recycle-chain-convergence` 迭代承接，台账仍挂「待修」，下一轮取数会把在途项重新选进来；② 「下一批做什么」每轮靠人翻 42 行台账 + 现场考古（D-11：台账只进不出、开口净增长）；③ 「树 / 分支 / change 是否真的存在」全凭 AI 临场对账，无机械判据。

## What Changes

- **`and-workitem-ledger` 增 `dispatch` 流程 mode**（全程 master worktree），六步序列：
  1. 取数（机械：开放集解析 → 按 `AGENTS-priority.md` 排序取前 `priority.pick_n` → 与在途集 / 文件面对账 → 逐条弃选理由）；
  2. 候选 + 理由 → **人确认是否开始**（唯一人工确认点，门）；
  3. 写台账：`已派发(<change>)`，「去向」列记 `承接: <迭代>/<worktree>/<branch>`（三名按幂等键从 change 名派生）；
  4. checker → 独立提交（`docs(ledger): dispatch <编号> → <change>`）→ push——**锁定成功的判据 = 提交已推送**；
  5. 建 worktree + `feature/<change>` 分支（失败 → 异常记账，台账行保留，名字确定性派生修复后重试）；
  6. 会话迁入新树，交回 `/opsx-propose` 立 change。
- **取数机械核心下沉 `scripts/ledger.py`**：开放集解析、排序、`priority` 默认值消费、dispatch 前机械校验（master 自检、worktree / branch / change 三名一致）。
- **checker 增承接格式断言**：`check_issue_ledger.py` 的 `已派发` 行、`check_demand_backlog.py` 的 `已立项` 行，「去向」须含 `承接:`；存量 F-08 / F-09 两行随本轮迁移。
- **文档面同步**：`mode-matrix.md` +1 行、`governance.md` 台账生命周期补「派发」动作、`AGENTS-docs.md` 台账直接写者清单加 `and-workitem-ledger`。
- `AGENTS-openspec.md` §六 **不改**：三段式迁移检查已覆盖「专属树已存在 → 迁入」，dispatch 建树后 propose 原地继续。

## Capabilities

### New Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- `skills/and-workitem-ledger/SKILL.md`、`references/ledger-standards.md`、`scripts/ledger.py`；
- `skills/_shared/tests/test_workitem_ledger.py`、`check_issue_ledger.py`、`check_demand_backlog.py`；
- `skills/_shared/references/ledger-contract.md`；
- `docs/reference/mode-matrix.md`、`docs/architecture/lines/governance.md`、`norms/AGENTS-docs.md`；
- `.dsh/skills/` 镜像（`local_copy_sync.py` 生成）；
- 上游台账行（D-11 / F-82 / F-83 状态推进）归 master 侧单写者，不在本 change 任务内；
- 姐妹 change：`commit-ledger-writes`（把本 change 立的提交标杆收拢到 register / grade / close）。
