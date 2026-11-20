# Tasks：指纹排除面收敛

## 1. 引擎与守卫

- [x] 1.1 `skills/_shared/worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 增 `changes` 与 `lifecycle.json`，同步上方注释块（写清四类语义：证据目录 / 治理报告 / 归档与活跃 change / 交付文档与 C 表；并写清「按段名匹配，仓内无第二处同名目录」）；验证 `python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿
- [x] 1.2 新增用例：临时仓库造 `openspec/changes/demo/tasks.md`、`dev-notes/feature/x/lifecycle.json`、`dev-notes/feature/x/design.md`、`openspec/changes/archive/y/proposal.md` 四路径 → 改前两者与 archive 均不改指纹，改迭代 `design.md` 必改指纹；验证 四态断言全绿
- [x] 1.3 更新 `skills/_shared/tests/test_worktree_merge_check.py:639` 的既有断言（排除面清单与语义注释），不弱化「三件套计入」的覆盖；验证 断言与实现一致

## 2. 规范与标准正文

- [x] 2.1 `norms/AGENTS-test.md:139` 重写代码指纹段：产品本体（`skills/` / `norms/` / `cli/` / `deploy/`）计入、`docs/` / `articles/` 不计入、三件套计入、活跃 change 工件与迭代 C 表不计入；验证 `python skills/_shared/tests/check_norms.py .` rc=0
- [x] 2.2 全文检索「排除面」与「保持计入」的其它表述，消除第二处口径；验证 grep 无冲突句
- [x] 2.3 `skills/and-feature-qualify/references/verify-standards.md` 中排除面引用改为指向 `norms/AGENTS-test.md` §3.2（不复述清单）；验证 `python skills/_shared/tests/check_skill_contracts.py` rc=0

## 3. 迭代产物与验证

- [x] 3.1 同步 `.dsh/skills` 副本；验证 `python skills/_shared/tests/check_skill_copy_sync.py` rc=0
- [x] 3.2 跑全量守卫；验证 `pytest skills/_shared/tests -q` 全绿，`check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` 全 rc=0
- [x] 3.3 实测生效：本迭代在取证前勾一项 `tasks.md`，前后两次 `code_fingerprint` 相等；改一个 `skills/` 文件后指纹必变；验证 两轮对比留痕
- [x] 3.4 迭代三件套「下游承接项」写明下游证据重取义务；验证 与 `requirements.md` / `design.md` 一致

## Workflow follow-up

- 准出报告写「实施发现 + 待登记清单」，交 admit 归口（本批次台账承接行为 F-38 / F-79 / F-93 / F-94）。
