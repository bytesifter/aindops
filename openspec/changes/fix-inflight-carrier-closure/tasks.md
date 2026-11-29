# Tasks

## 1. 载体四态（先测后实现）

- [x] 1.1 扩 `skills/_shared/tests/test_workitem_ledger.py`：临时仓构造四种现场——① 树与分支都在（`live`）；② 树不在、`refs/heads/feature/<feat_dir>` 在（`dangling`）；③ 两者皆无（`stale`）；④ `承接: 历史…`（`legacy`）——断言 `_classify_carrier` 的 `state` / `worktree_exists` / `branch_exists` 三值。验证：实现前四条断言红（函数不存在即报错），实现后 `pytest skills/_shared/tests/test_workitem_ledger.py -q` 全绿。
- [x] 1.2 实现 `_classify_carrier(master_root, info)`：判定顺序 legacy → live → dangling → stale；分支全集用**一次** `git for-each-ref --format=%(refname:short) refs/heads/feature/` 采集后比对，[禁止] 逐条开子进程。验证：1.1 四条断言全绿；`Select-String ledger.py 'for-each-ref'` 命中一次且函数内无循环调用 git。
- [x] 1.3 接入两个在途派生入口（`derive_in_flight_from_events` / `derive_in_flight`）：`carriers` 逐条加 `carrier_state`，`anomalies` 按态给文案（`dangling`：树缺失、分支在；`stale`：载体已回收）。验证：`test_workitem_ledger.py` 新增断言——两入口对同一现场产同构 `carriers`（含 `carrier_state`），且 `stale` / `legacy` 不产 `dangling` 文案。

## 2. 取数口径（候选 / `stale_in_flight` / `legacy_in_flight`）

- [x] 2.1 扩 `skills/_shared/tests/test_dispatch_parallel.py`：断言候选 = 状态可派发 ∪（`in_flight` ∩ `stale`）；`stale` 候选必带 `carrier_state: "stale"` 与理由「承接失效（载体已回收）→ 可重派」，且保留原 `status`；`dangling` 行**不**入候选、仍在 `in_flight`。验证：断言在实现前红（现状 `stale` 行只进 `rejected`），实现后 `pytest skills/_shared/tests/test_dispatch_parallel.py -q` 全绿。
- [x] 2.2 实现 `plan_dispatch` 过滤改写 + `carriers` 透传：`in_flight` 只收 `live` ∪ `dangling`；`stale` 行进候选并带标记。验证：2.1 断言全绿；对同一现场跑 `dispatch-plan` 两次输出稳定（幂等）。
- [x] 2.3 实现 `stale_in_flight` 段：逐条 `{id, change, archived, recommendation, archive_path}`——`archived` 判据 = `openspec/changes/archive/` 下存在目录名后缀 `-<change>` 的项（[禁止] 只按日期前缀判）。验证：`test_dispatch_parallel.py` 断言「归档命中 → `recommendation=close` 且 `archive_path` 非空」「未命中 → `redispatch`」两例。
- [x] 2.4 实现 `legacy_in_flight` 段：逐条带 `id` 与原去向文本；不参与候选、不参与 `in_flight`。验证：`test_dispatch_parallel.py` 断言 legacy 行只出现在 `legacy_in_flight`，`rejected` 里不重复出现。

## 3. parallel 在途侧口径

- [x] 3.1 扩 `test_dispatch_parallel.py`：断言批批次集合 = `live` ∪ `dangling`；`stale` / `legacy` 不出现在 `parallel.in_flight`；`dangling` 批次带 `tree_missing: true`。验证：实现前红（现状整批被跳过），实现后全绿。
- [x] 3.2 实现 `parallel_snapshot` 过滤：按 `carrier_state` 选批，`dangling` 批次标 `tree_missing`；`suggestion` 语义不变（`undeclared` 仍只提示）。验证：3.1 断言全绿；`suggestion` 三值在 fixture 中至少覆盖两值。

## 4. 写入口：legacy 拒收

- [x] 4.1 扩 `test_workitem_ledger.py`：断言 `validate_event` 对 `type=dispatch` 且 `payload.去向` 以 `承接: 历史` 开头的事件返 `invalid` 并带可读 findings；对迁移前形态的历史事件读取仍放行（`parse_carrier` legacy 分支不变）。验证：实现前红、实现后全绿。
- [x] 4.2 实现 `validate_event` 新增断言（只拒新增，不改读取）。验证：4.1 全绿；`python skills/_shared/scripts/ledger/ledger.py append --event <构造文件>` 对该形态返回 rc=1 且台账未落盘（`git status --porcelain dev-notes` 为空）。

## 5. 标准面与镜像

- [x] 5.1 改 `skills/and-workitem-register/references/ledger-standards.md` §八.1：取数判据补「承接四态（`live` / `dangling` / `stale` / `legacy`）+ 候选 = 可派发状态 ∪ `stale` + `stale_in_flight` 出口分流（`close` / `redispatch`，人门）」；§十 补「`dispatch` 事件 [禁止] 写 `承接: 历史…`」。验证：`python skills/_shared/tests/check_skill_contracts.py .` rc=0，且文本可检出 `carrier_state` 与 `legacy_in_flight` 两个词。
- [x] 5.2 改 `skills/and-workitem-dispatch/SKILL.md` 取数义务：补「先读 `carrier_state`；`stale` 行按 `recommendation` 处置（`close` → 交 `and-workitem-close`，`redispatch` → 本 skill 派发）」；[禁止] 复述 §八 判据正文。验证：`check_skill_contracts.py .` rc=0；该文件只出现指针与动作，不含判据正文。
- [x] 5.3 同步镜像：`python skills/_shared/local_copy_sync.py` 后 `python skills/_shared/tests/check_skill_copy_sync.py .` rc=0。

## 6. 集成验证

- [x] 6.1 全量守卫：`check_issue_ledger.py` / `check_demand_backlog.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_norms.py` 全部 rc=0；`pytest skills/_shared/tests -q` 全绿。验证：逐条命令与 rc 记入本迭代 `test-reports/`。
- [x] 6.2 真现场复算：在本仓 master 上跑 `dispatch-plan`（三册全量），对照 2026-11-29 基准——`in_flight` 由 11 收窄、`stale_in_flight` 5 条（F-95 / D-19 / F-151 / F-45 / F-06，均 `redispatch`）、`legacy_in_flight` 2 条（F-08 / F-09，均 `close`）。验证：输出与基准逐条对齐，差异须逐条解释并记入 `test-reports/`。

## Workflow follow-up

- 存量处置清单（5 `redispatch` + 2 `close`）交 master 侧执行：重派走 `and-workitem-dispatch`，关闭走 `and-workitem-close`；[禁止] 在本 feature 侧写台账。
- 归档后由 master 侧关闭 F-184（依据 = 本 change + 6.2 复算证据）。
