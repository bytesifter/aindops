# Tasks

## 1. 推送实现（先测后实现）

- [x] 1.1 新建 `skills/_shared/tests/test_ledger_push.py`（本地 bare 仓做 origin fixture，见 design D6）：先写「推送成功」场景——`append` 后 `push.status == "pushed"`、`pushed_commits >= 1`，且 bare 仓 `rev-parse master` 等于本地 HEAD。验证：实现前红（返回体无 `push` 段），实现后 `pytest skills/_shared/tests/test_ledger_push.py -q` 该场景绿。
- [x] 1.2 实现 `_push_ledger(root)`：`@{upstream}` 解析 → `ahead` 计数（`rev-list --count @{upstream}..HEAD`）→ `ahead==0` 记 `skipped_nothing_to_push`，否则 `git push`；返回 `{attempted, ok, status, reason, ahead_before, pushed_commits}`。验证：1.1 绿；`Select-String ledger.py 'rev-list --count'` 与 `'push'` 均有命中且只在 `_push_ledger` 一处。
- [x] 1.3 接入 `commit_event`：提交成功后调用并把 `push` 段并入返回体；`append` CLI 的 JSON 输出含该段。验证：1.1 绿；手工跑 `python skills/_shared/scripts/ledger/ledger.py append --event <fixture事件>` 输出含 `"push"` 键。

## 2. 失败语义与关停开关

- [x] 2.1 扩 `test_ledger_push.py` 两个场景：① non-FF（bare 仓先另推一笔）→ `push.status == "deferred"`、`ok` 仍为 true、事件行仍在且 `git log -1` 为 `docs(ledger):`；② `origin` url 指不存在路径 → `deferred` 且 `reason` 非空。验证：实现前红；实现后两场景绿，并断言**未**调用 `--force`（stub 记录 argv，无 `--force` 子串）。
- [x] 2.2 扩测无 upstream / 开关两场景：③ 无 upstream → `skipped_no_upstream`；④ `--no-push` 与 `ANDOPS_LEDGER_NO_PUSH=1` → `skipped_by_request`；⑤ `--no-commit` → 输出无 `push` 段。验证：实现后全绿；⑥ `--no-commit` 后 `git log -1` 未新增 `docs(ledger)` 提交。
- [x] 2.3 实现 `--no-push` 参数与环境变量分支 + 完整性失败路径不变（渲染 / add / commit 失败仍回退事件行）。验证：2.1-2.2 全绿；额外场景「`git commit` 失败」（构造 index 冲突）断言 `rolled_back=true` 且事件行被移除。

## 3. 标准面与镜像

- [x] 3.1 改 `skills/and-workitem-register/references/ledger-standards.md` §9.1-4：补「推送由引擎在 `append` 内执行（committer 侧）；完整性失败回退、可见性失败记 `deferred` 不回退；[禁止] `--force`」；§9.2 落库验收补 `git rev-list --count @{upstream}..HEAD` 为 0 的机械判据与 `deferred` 例外口径。验证：`python skills/_shared/tests/check_skill_contracts.py .` rc=0，且文本可检出 `skipped_no_upstream` 与 `deferred`。
- [x] 3.2 改 `skills/and-feature-admit/SKILL.md` 台账归口条：保留「append 即自动提交推送（committer = ledger CLI）」句并补 §9.1-4 指针，[禁止] 复述判据正文。验证：`check_skill_contracts.py .` rc=0；该条只含指针与动作句。
- [x] 3.3 同步镜像：`python skills/_shared/local_copy_sync.py` 后 `python skills/_shared/tests/check_skill_copy_sync.py .` rc=0。

## 4. 集成验证

- [x] 4.1 全量守卫：`check_issue_ledger.py` / `check_demand_backlog.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_norms.py` 全部 rc=0；`pytest skills/_shared/tests -q` 全绿。验证：逐条命令与 rc 记入本迭代 `test-reports/`。
- [x] 4.2 真链复算（fixture，不写台账）：用本地 bare 仓 fixture 跑「连续两笔 append」——第一笔推送成功后第二笔仍 `pushed`，且 bare 仓 HEAD 与本地一致；再在第二笔前把 bare 仓推进一笔（模拟他方提交）→ 第二笔 `deferred` 且本地提交保留，随后手动 `git pull --rebase` 再 append → `pushed`。验证：三次 `push.status` 序列（`pushed` / `deferred` / `pushed`）与每步 `git rev-list --count @{upstream}..HEAD` 记入 `test-reports/`。

## Workflow follow-up

- 真机写链复算（在 master 侧落一笔事件 + 推送 + 校验 `origin/master..master == 0`）由准入轮或下一次 master 侧写动作顺带完成——[禁止] 在本 feature 树写台账（§9.2 落点纪律）。
- 归档后由 master 侧关闭 F-176（依据 = 本 change + 真机复算证据）。
