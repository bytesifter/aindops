# Tasks

## 1. 判定基座与指针

- [x] 1.1 改 `skills/_shared/references/gate-rubric.md`：补 `waiver` 的「计划表态只豁免证据义务、T2 覆盖另记」与 profile 映射；`content_face` 的 `code` 口径不在本迭代，本 change 不消费；验证：`check_contracts.py` rc=0，文件含 `T2` / `waiver` / `profile`
- [x] 1.2 新增 `skills/_shared/tests/test_closeout_gate_rubric.py`：断言 `waiver` / profile 映射与契约口径一致；验证：`pytest` 全绿

## 2. 两份标准重构

- [x] 2.1 重写 `skills/and-feature-qualify/references/verify-standards.md`：保留入口 / 11 步序列 / 三态 / 停止 / 报告角色 / profile；三件套、G3、计划表态、部署、证据、回收、安全红线改指针；验证：每条指针 `grep` 命中，且无 `docs_triad` / G3 判据正文复述
- [x] 2.2 重写 `skills/and-feature-admit/references/integration-standards.md`：保留 5 段 + T2 序列 / 停止 / 报告角色 / profile；规则正文改指针；验证：指针可达，无 G3 / 三件套判据正文复述
- [x] 2.3 改 `skills/and-feature-qualify/SKILL.md` / `skills/and-feature-admit/SKILL.md`：义务章与标准同步（不再复述 gate 规则；`5+1` 指针指向 master 的 `reclaim-contract.md`；`code` 内容面不在本迭代）；验证：`check_skill_contracts.py` rc=0，两文件无重复判定段
- [x] 2.4 新增 `skills/_shared/tests/test_closeout_standards.py`：断言两份标准只含编排章、关键指针存在、无 `docs_triad` / `G3` 判据正文复述；验证：`pytest` 全绿

## 3. 门禁读面与 T2

- [x] 3.1 改 `integration-standards.md` / `admit SKILL.md`：门禁显式 `--dir <feature worktree>`，master 只做合并 / 归档 / 收口；验证：`grep -c "feature worktree\|--dir"` 命中，`check_skill_contracts.py` rc=0
- [x] 3.2 改 `integration-standards.md` §九：T2 用 `master-t2-<时间戳>` detached worktree @ `origin/master`，结束后按 `safety-redlines.md` §三 移除；验证：文件含 `master-t2` / `detached` / `origin/master`
- [x] 3.3 改 `integration-standards.md` §六 T2：证据提交前复跑 `check_issue_ledger.py` / `check_norms.py`，红则先修正；验证：文件含两条 checker 名与「红则先修」
- [x] 3.4 新增 `skills/_shared/tests/test_t2_standards.py`：断言三条口径（`--dir feature worktree` / 隔离树 / 复跑门禁）；验证：`pytest` 全绿

## 4. 模板、docs 与规范投影

- [x] 4.1 改 `skills/_shared/templates/qualify-report.md`：补 F-6 字段（`consistency-report.md` 引用、单 `profile`、可复核 CRITICAL 数、去除重复 `## 5.` 编号）；「内容面审计」节由本 change 落（原计划的 W2 前序不成立）；验证：模板含 F-6 字段，`test_integration_report_template.py` / 模板断言通过
- [x] 4.2 改 `docs/architecture/lines/delivery.md`：S3 缝补门禁读面 / T2 隔离 / waiver 分离；§6 补 admit 分支生命终点回收的 S3 例外；验证：`check_docs.py` rc=0，文件含三关键词
- [x] 4.3 改 `docs/technical/assessment.md`、`docs/user-guide/operator.md`：content face / profile、T1/T2 分栏与隔离；`docs/architecture/contracts/reclaim.md` 只校验与 W1 的 5+1 一致，不重复改正文；验证：`check_docs.py` rc=0，各文件命中关键词
- [x] 4.4 校验 `norms/AGENTS-skill.md` 的 `and-*` 归类清单：该文件已由前序 change 改为「清单唯一投影 = `docs/reference/mode-matrix.md`、[禁止] 维护计数」，故本 change 不改该文件（写死计数正是 F-40 的漂移源）。约定核对：`mode-matrix.md` 已含 `and-feature-assess`（`:14`）与 `and-workitem-ledger`（`:32`），其声明数与 `skills/and-*` 实有目录一致（按现值核对）；验证：`check_norms.py` rc=0（基线红除外），两项 grep 均命中
- [x] 4.5 改 `skills/_shared/templates/integration-report.md`：增「T2 豁免」行（层 / 理由 / 确认人 / 时间）与「T2 证据门禁」行（复跑 checker / 结果）；T2 只追加；验证：模板含两行，`test_integration_report_template.py` 通过

## 5. 集成与收口套件

- [x] 5.1 跨 change 一致性：`verify-standards.md` / `integration-standards.md` 引用 master 的 5+1 契约，不复制判据；验证：`grep -c "5 件回收 + 1 件交接\|duplicate"` 命中且无第二套阈值表
- [x] 5.2 跑 `check_contracts.py` / `check_docs.py` / `check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py`：全部 rc=0；验证：五条命令 rc=0
- [x] 5.3 跑全量单元 `python -m pytest skills/_shared/tests -q`：全绿、无新增失败；验证：pytest 汇总 0 failed
- [x] 5.4 同步运行期副本 `python skills/_shared/local_copy_sync.py` 后 `check_skill_copy_sync.py` rc=0；验证：副本一致

## Workflow follow-up

- 本 change 随迭代 `dev-notes/feature/2026.11.16-closeout-chain-hardening/` 交付，三件套随本迭代创建。
- 归档前 `openspec validate` 通过；`skip_specs: true`，不创建 specs。
- 准出 / 准入按新标准执行；T2 隔离与证据复跑由 `and-feature-admit` 落地；本 tasks 不含归档动作。
