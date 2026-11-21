# Tasks：撤出指纹排除面改动，回归准入基线

## 1. 实现面回退

- [x] 1.1 `skills/_shared/worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 与注释块恢复为 master 基线（5 段：`test-reports` / `governance` / `archive` / `docs` / `articles`），不保留 `changes` 与 `lifecycle.json`；验证 `python -c "...FINGERPRINT_EXCLUDES..."` 输出 5 段
- [x] 1.2 `skills/_shared/tests/test_worktree_merge_check.py` 删除本批新增的 active-change / lifecycle 用例，并恢复 `:639` 断言的基线表述；验证 `python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿
- [x] 1.3 `norms/AGENTS-test.md` §3.2 代码指纹段恢复 master 基线表述（排除面 5 段、`docs` / `articles` 按 F-27 处理）；验证 `python skills/_shared/tests/check_norms.py .` rc=0
- [x] 1.4 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills` 镜像；验证 `python skills/_shared/tests/check_skill_copy_sync.py` rc=0
- [x] 1.5 回退提交：`git add` 上述文件并提交，message 说明「回退本批引擎改动至 master 基线」；验证 `git status` 干净

## 2. 守卫与测试

- [x] 2.1 跑四个守卫：`check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py`；验证 前三个 rc=0、第四个 0 处不一致（`check_skill_contracts` 若红须先确认是否为 master 既有红并留痕）
- [x] 2.2 跑全量 `python -m pytest skills/_shared/tests -q`；验证 全绿（回退后应与 master 基线一致）

## 3. change 工件撤出

- [x] 3.1 删除 `openspec/changes/converge-fingerprint-exclude-face/`（内容已在 `06387278` / `69fa0702` 历史中）；验证 目录不存在且 `openspec list --json` 只剩 3 个 change
- [x] 3.2 迭代 `README.md` 页脚 `**change 清单**` 改为 `upgrade-session-delete-channel, converge-unclean-target-worktree-reclaim, defer-fingerprint-exclude-face`；验证 与 `openspec list` 的 change 集合一致
- [x] 3.3 `requirements.md` 增加「## 已撤出」段：R-1 / R-2 原文 + 撤出理由 + 承接去向（F-93 / F-79 回池 + 缺陷项），并从「需求清单」移除；验证 需求清单与页脚 change 集合对得上
- [x] 3.4 `design.md` 决策摘要补一条「D6 撤出指纹排除面（本批不实现 scheme 修复）」并指向本 change；`test-plan.md` 的覆盖映射删去 R-1 / R-2；验证 `docs_triad` 四项仍 `ok`（`python skills/_shared/worktree_merge_check.py --dir . --ref HEAD`）

## 4. 台账回写（master 侧，交 `and-workitem-register`）

- [x] 4.1 产出「待回写清单」：F-93 / F-79 → `待修`（清空 `承接` 三段，去向前注明「原 change 已撤出」）；验证 清单两条且带证据指针
- [x] 4.2 产出「待登记清单」：指纹口径不可观测缺陷（并入 F-67 或新立 F 项），含形式化定义、四个子缺陷、实测三值（`901f4ce` / `a2cdfab` / `e4daaf0`）与报告锚点；验证 清单一条且去向前置明确
- [x] 4.3 在 master worktree 执行登记与回写（独立提交 `docs(ledger): …`），并 push；验证 `check_issue_ledger.py` rc=0 且 F-93 / F-79 状态为 `待修`
- [x] 4.4 回写与登记结果回填本迭代 `test-reports/qualify-report.md` 的「已知缺陷记录」节；验证 报告含关闭 / 回写结论

## 5. 重取证与收口

- [x] 5.1 目标机供给：fetch 分支 + `git worktree add ~/.andops/worktrees/andops/feature/reclaim-and-fingerprint-scope`（若已存在则 `git reset --hard` 到分支尖端）；验证 目标机工作在正确尖端
- [x] 5.2 经入口取证：`deploy.sh test --layer unit --app andops` / `--app cli` / `--layer static --env test --branch feature/reclaim-and-fingerprint-scope`；验证 三条 rc=0，`summary.json` 指纹为回退后的树
- [x] 5.3 回传与清理：证据回传迭代 `test-reports/`（文件集合相等、逐件 sha256 相等），目标机 `git clean` 后 `git status` 为空；验证 回传验收三项
- [x] 5.4 双引擎对拍：用 master worktree 的引擎判本树 `--dir <本树>` 与用本树引擎判自身，两者 `allowed` 与期望指纹一致；验证 同口径（记录两组指纹）
- [x] 5.5 更新 `qualify-report.md`（撤出记录 / 新指纹 / 双引擎对拍结论）→ 提交 → 推送；验证 尖端与 `origin` 一致

## Workflow follow-up

- 回 `and-feature-admit`（master worktree）：准入门禁应变绿；admit 归档后按承接关闭 F-94 / F-38，F-93 / F-79 保持 `待修`。
- 下一轮前置：先落地指纹 scheme 缺陷修复，再重提 F-93 / F-79。
