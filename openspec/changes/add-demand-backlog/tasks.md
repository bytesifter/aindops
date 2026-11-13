# Tasks

> 文档影响：本 change 主体即文档与规范变更（`docs/charter.md` 改名、`dev-notes/backlog.md` 新增、规范五文件、根 README、config.yaml），文档任务已并入各功能点组（`AGENTS-docs.md` §三 映射：愿景 / 台账行同步更新）。specs 按 skip_specs 跳过。

## 1. 需求台账（checker TDD 对 + 台账本体）

- [x] 1.1 编写需求台账 checker 测试 `skills/_shared/tests/test_check_demand_backlog.py`：覆盖编号格式唯一不复用、状态闭集（待立项 / 已立项(<change>) / 暂缓(<复议触发点>) / 已拒绝(<理由>)）、暂缓行必含复议触发点、已拒绝行必含理由、索引段行含关闭依据、通过样例（先例 `test_check_issue_ledger.py`）。验证：pytest 该文件红（实现未存在）
- [x] 1.2 实现 `skills/_shared/tests/check_demand_backlog.py`（纯标准库，缺省路径 `dev-notes/backlog.md`，用法对齐 `check_issue_ledger.py`）。验证：1.1 全绿；对 `dev-notes/issues.md` 跑出结构错误（防误用）
- [x] 1.3 新建 `dev-notes/backlog.md`：头部写定位（对内、常驻、[禁止] 在 feature worktree 修改）+ 登记判据（现状不对 = 问题去 issues.md；方向 / 能力缺失 = 需求进本表）+ 状态闭集与生命周期 + 五维打分指针（`norms/AGENTS-priority.md`）；开放表登记 `D-01..D-05`（取数 = `docs/roadmap.md` §七 5 条，按判据打分，校准锚 `openspec/changes/archive/2026-11-12-declare-priority-rules/design.md` §D9）；索引段空表起。验证：`python skills/_shared/tests/check_demand_backlog.py` 退出 0
- [x] 1.4 文档：`dev-notes/README.md` 常驻台账索引补 `backlog.md` 一行。验证：读回确认行存在且指向文件存在

## 2. 立项材料归位（charter 改名 + 引用面，同一提交内完成改名与改指）

- [x] 2.1 文档：`git mv docs/roadmap.md docs/charter.md`；§七 未完成清单删除改指针（指向 `dev-notes/backlog.md` 与 `dev-notes/issues.md`）；头部定位段改写为「立项材料」并加双指针（运营期条目见 backlog / issues，防回流）；尾部 `版本` 递增、`最后更新` 刷新。验证：`Test-Path docs/roadmap.md` 为 False、charter 存在、§七 无条目表、git log 显示改名保留历史
- [x] 2.2 文档：规范引用面五文件——`norms/AGENTS-project.md` §6.3 愿景落点改 `docs/charter.md`；`norms/AGENTS-docs.md` §1.2 目录树条目、§三 映射行、§1.8 常驻台账页例外扩为两处；`norms/AGENTS-glossary.md` 指针批量改 + 新增「需求台账」「立项材料」词条（指针式）；`norms/agents-defaults.yaml` `layout.docs` 与 `layout.dev_notes` 两行；`norms/retired-names.yaml` 登记 `roadmap` → `charter`。验证：`check_norms.py .` 退出 0
- [x] 2.3 文档：外围引用面——`openspec/config.yaml` context 两行、`skills/and-upstream-audit/lint.py` 愿景层 pattern `roadmap` → `charter`、`docs/architecture/business.md`、`docs/getting-started/quick-start.md`、`docs/technical/skill-system/README.md`、`docs/user-guide/ops-skills-manual.md`、根 `README.md`、`dev-notes/issues.md` 头部指针。验证：全仓 grep（排除归档 change、`dev-notes/` 历史迭代与治理快照、retired-names 登记行）`roadmap` 零命中
- [x] 2.4 文档：`norms/AGENTS-priority.md` 扩展——§一 适用对象加 `D-xx`（`dev-notes/backlog.md`）；§六 档位语义扩为三种（问题 P0 = 阻断无在途该开工 / 台账需求 P0 = 下次立项优先 / 迭代需求 P0 = 本次必达）；§七 记法补台账行落点；§九 加载入口表加 `backlog.md` 头部指针行；尾部版本递增。验证：`check_norms.py .` 退出 0；全文无「任务」适用对象（Non-Goals 不越界）

## 3. 集成校验

- [x] 3.1 测试：跑收口守卫套件——`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/test_check_demand_backlog.py`、`openspec validate add-demand-backlog --strict`（skip_specs 生效）。验证：全部退出 0
- [x] 3.2 文档：交叉引用自检——charter 双指针、backlog 头部指针、issues.md 指针、glossary 新词条四处的目标路径互相可达且与实际文件名一致。验证：逐路径 `Test-Path` 为 True

## 4. 评分列化联动适配（design D9，merge master 融合）

- [ ] 4.1 编写台账 checker 评分列测试：`test_check_demand_backlog.py` VALID 样例与造坏样例改为 8 列（编号 / 需求 / 证据 / 影响 / 评分 / 优先级 / 状态 / 去向），新增 `test_bad_score_rejected`（评分列非原子记法 `SCORE_RE ^\d{1,3} \[\d,\d,\d,\d,\d\]$` 即拒）。验证：pytest 红（checker 仍 7 列）
- [ ] 4.2 实现 `check_demand_backlog.py` 8 列与评分断言（`OPEN_HEADER` 加「评分」列 + `SCORE_RE` 对齐 `check_issue_ledger.py` 同款）。验证：4.1 全绿
- [ ] 4.3 文档：`dev-notes/backlog.md` 开放表 8 列化，`D-01..D-05` 评分迁入独立列（原子记法），D 维理由注记留「证据」列；头部记法句同步。验证：`python skills/_shared/tests/check_demand_backlog.py` 退出 0
- [ ] 4.4 文档：`norms/AGENTS-priority.md` 融合——§一适用对象含 `D-xx`、§六三种语义 ∪ F-34 裁决行并存、§七「台账需求行」改写为评分列口径、§九就近行保留、尾部版本 0.3。验证：`check_norms.py .` 退出 0；`check_issue_ledger.py` 退出 0（wire 侧断言不回退）
- [ ] 4.5 文档：三件套判据句同步——迭代 `requirements.md` R-1 / R-4 判据补评分列口径、`test-plan.md` 通过标准同步。验证：`worktree_merge_check.py` `docs_triad` 全 ok
- [ ] 4.6 测试：守卫套件全绿——pytest `test_check_demand_backlog.py`、`check_norms.py .`、`check_skill_contracts.py`。验证：全部退出 0

## Workflow follow-up

- 按 `and-feature-qualify` 收口为准出（不在本 tasks 内指派）。
- 准入后按 `and-feature-admit` 归档（master 分支执行）。
