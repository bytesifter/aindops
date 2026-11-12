# Tasks

> 单文件台账 `dev-notes/issues.md` + 常驻页规则 + roadmap 指针 + 单写者口径 + 最小 checker。

## 1. 迭代与规范落点

- [x] 1.1 建迭代目录 `dev-notes/feature/2026.11.11-issue-ledger-redesign/`：`README.md`（页脚 `**批次**：2026.11.11`、`**change 清单**：issue-ledger`、`**内容面**：code`，并按入口兼容注记补 `**分支**：issue-ledger-redesign`）+ `requirements.md` / `design.md` / `test-plan.md` 三件套；验证：`python skills/_shared/worktree_merge_check.py --dir . --iteration 2026.11.11-issue-ledger-redesign` 的 `docs_triad` 四项全 `ok`
- [x] 1.2 `norms/AGENTS-docs.md` §1.8 增「常驻台账页」规则（`issues.md` 为非动作目录/非动作实例、单文件、活台账、master 侧 skill 可更新、closed 索引、不参与门禁）；`norms/agents-defaults.yaml` 的 `layout.dev_notes` 增 `issues.md` 一行；`dev-notes/README.md` 总账增常驻页说明（不复述台账正文）；验证：`python skills/_shared/tests/check_norms.py .` 退出 0，且 `grep -n 'issues.md' norms/AGENTS-docs.md norms/agents-defaults.yaml dev-notes/README.md` 各命中
- [x] 1.3 `openspec/config.yaml` 的 `context` 目录总图补 `dev-notes/issues.md` 一行；验证：`openspec context`（或读回文件）含该行且与 norms 落点一致

## 2. 台账落地与存量迁移

- [x] 2.1 新建 `dev-notes/issues.md`：文件头承载定位 / 登记纪律 / 生命周期 / 列与状态闭集（领域 `入口|skill|规范|环境|回收`、优先级 `P0|P1|P2`），开放表 + 已关闭索引；验证：`python skills/_shared/tests/check_issue_ledger.py .` 退出 0
- [x] 2.2 迁移存量 28 条：19 待修 + 2 已派发 + 4 暂缓入开放表（补领域/优先级/去向），3 已关闭（F-11 / F-17 / F-18）入已关闭索引；`F-xx` 原号保留；验证：台账 ID 集合 = `F-01`…`F-28` 且无重复，关闭项带关闭依据
- [x] 2.3 `docs/roadmap.md` §7.1 删表改为一句指针（指向 `dev-notes/issues.md`），§十治理约定同步，文件尾 `版本` 递增；验证：roadmap 匹配 `^\| F-` 行数为 0、指针目标存在、版本较改动前 +1

## 3. skill 标准：单写者口径

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` §八改为「qualify 在报告写实施发现 + 去向 / 待登记清单，不改台账」；验证：`python skills/_shared/tests/check_skill_contracts.py` 退出 0
- [x] 3.2 `skills/and-feature-admit/references/integration-standards.md` §八改为「准入时汇总登记进 `dev-notes/issues.md`，归档该 change 时关闭其派发项并移入已关闭索引」；验证：同上退出 0，且两处义务互指不复述台账 schema
- [x] 3.3 跑 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills` 镜像；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 0 处不一致

## 4. 守卫与回归

- [x] 4.1 新增 `skills/_shared/tests/check_issue_ledger.py`（ID 唯一、状态闭集、已派发必有 change、开放表不含已关闭、领域/优先级闭集、已关闭索引有依据）与 `test_check_issue_ledger.py`（正例 + 造坏样例）；验证：`python -m pytest skills/_shared/tests/test_check_issue_ledger.py -q` 全绿，checker 对迁移后文件 rc=0
- [x] 4.2 全量守卫回归：`check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_verification_pipeline.py` / `python -m pytest skills/_shared/tests -q`；验证：五条退出码全 0
- [x] 4.3 迭代三件套语义对齐（R 项 → 技术决策 → needed 层通过标准）与测试计划表态（`unit: needed`，`systest` / `e2e: not_needed` 各带理由）；验证：`worktree_merge_check.py` 的 `docs_triad` 全 `ok`、表态段可解析

## Workflow follow-up

- 准出：`and-feature-qualify`（分层证据 + 推送）。
- 准入：`and-feature-admit`（合并 / 归档 change / 关闭原本 change 派发的 F 项）。
- 迁移后复盘：观察单文件规模与单写者是否被遵守；超阈值再议拆节（不在本 change）。




