# Tasks

> 两件事：① 在 `docs/roadmap.md` 落下「已知问题（状态快照）」表（12 行，数据见 `design.md` D2）；② 把「发现即登记」义务落到两个收口 skill 标准。不修表中任何条目。

## 1. roadmap 表落地

- [x] 1.1 在 `docs/roadmap.md` §七 内新增 `### 7.1 已知问题（状态快照）`：表头三句声明（快照 / 关闭以去向为准 / 不参与门禁）+ 按 `design.md` D2 的 12 行表；验证：`Select-String -Path docs/roadmap.md -Pattern '^\| F-0'` 命中 9 行（`F-01`…`F-09`）、`Pattern '^\| F-1[0-2]'` 命中 3 行（`F-10`…`F-12`），合计 12 行，且每行列数 = 6
- [x] 1.2 在 `docs/roadmap.md` §十 治理约定补一条：问题表为快照、状态以「去向」列为准、不参与门禁与验收；验证：读回 §十 确认该句存在且未复述 §7.1 的表 schema
- [x] 1.3 刷新 `docs/roadmap.md` 尾部元数据：`版本` 1.0 → 1.1、`最后更新` → 2026-11-11；验证：尾两字段存在且日期与本次改动一致（根 `AGENTS.md` §六.2）

## 2. skill 标准：发现即登记

- [x] 2.1 在 `skills/and-feature-qualify/references/verify-standards.md` §八 增一条义务：本轮发现的缺陷 [必须] 登记入 `docs/roadmap.md` §7.1 或标 `暂缓` + 复议触发点，[禁止] 仅在验证报告中留「实施中发现」而不给去向；验证：`python skills/_shared/tests/check_skill_contracts.py` 退出 0
- [x] 2.2 在 `skills/and-feature-admit/references/integration-standards.md` §八 增同义一条（措辞不复述 2.1 的判据正文，只指针到 `docs/roadmap.md` §7.1 的表头声明）；验证：同上守卫退出 0，且两处均无重复判据正文

## 3. 校验

- [x] 3.1 守卫回归：`python skills/_shared/tests/check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_verification_pipeline.py` 全退出 0；验证：四条退出码均为 0
- [x] 3.2 表自检：`F-xx` 编号唯一且不重排、`状态` 取值 ⊆ {待修, 已派发, 暂缓, 已关闭}、每条 `暂缓` 均带可判定的复议触发点；验证：人工逐行核对并用 `grep -c '^| F-'` 与行数比对
- [x] 3.3 交叉引用自检：`design.md` D2 表与 `docs/roadmap.md` §7.1 的 `F-xx` 编号、状态、去向三列逐行一致；验证：两处 `F-0x/F-1x` 行做 diff（列数不同允许，取值必须一致）

## 4. 迭代与门禁

- [ ] 4.1 建迭代目录 `dev-notes/feature/2026.11.11-record-known-issues/` 与三件套（`requirements.md` / `design.md` / `test-plan.md`），页脚声明 `**批次**：2026.11.11` + `**change 清单**：record-known-issues` + `**内容面**：code`；验证：`python skills/_shared/worktree_merge_check.py --dir . --iteration 2026.11.11-record-known-issues` 的 `docs_triad` 全 `ok`
- [ ] 4.2 页脚 `**分支**` 兼容注记按现有入口行为补齐（入口仍按该行解析 `test-reports/`）；验证：`bash -n deploy/deploy.sh` 无语法错 + 门禁不报「页脚不符」
- [ ] 4.3 重跑门禁（`--profile delivery`）；验证：`iteration_binding.status=ok`、`docs_triad` 全 `ok`，仅如实记账 `task_completeness`

## Workflow follow-up

- 本 change 完成并准出后按 `and-feature-admit` 归档；归档时同步把 `docs/roadmap.md` §7.1 中 `F-08` / `F-09` 两行的去向状态刷新为实际结果。
- 表中 `F-01`–`F-03`、`F-05`–`F-07`、`F-10` 各自去向 change 立项时，[必须] 以本表编号作引用键，不再另建编号体系。

## 5. 补充（用户确认后追加）

- [x] 5.1 把 F-02 根因结论写入其「影响」列，并新增 F-13（换机隐含前提）；同步 design.md D2 至 13 行；验证：roadmap 与 design 两处 F- 行数均 13 且逐行一致
