# Tasks

> 文档影响：`skills/and-feature-admit/references/integration-standards.md`、`skills/and-feature-admit/SKILL.md`（停止清单一条）、`skills/_shared/templates/integration-report.md`、`docs/roadmap.md` §7.1。
> 迭代级三件套由本迭代统一建立，见 `fix-declaration-residue` 任务 0.1（同一 worktree / 同一迭代，两 change 同批验收）。

## 1. 判定器（TDD）

- [x] 1.1 写 `skills/_shared/tests/test_worktree_merge_form.py`，覆盖 design D6 八例（no-ff / ff / rebase+FF / 第二父错 / before 被移动 / 历史 ok / 历史 FF / 不可判），先红。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_form.py -q` 失败，红因 = 模块不存在或判定缺失，红名单存档到迭代 `test-reports/baseline/`。
- [x] 1.2 实现 `skills/_shared/worktree_merge_form.py`：`--dir` / `--feature` / `--before` / `--json`；`precheck` 三态（pending / already_merged / bypassed）与 `postmerge` 两态（ok / invalid），不可判统一 `undecidable`；退出码 0 / 1 / 2。验证：1.1 全绿。
- [x] 1.3 模块 docstring 写死「退出码语义 + 不可判 [禁止] 当通过 + 判定只读」。验证：`python skills/_shared/worktree_merge_form.py --help` 与 docstring 一致，`git` 只读命令无写副作用。

## 2. 准入标准与报告

- [x] 2.1 `integration-standards.md` §四：补「记录 `before` / `feature` → precheck → `merge --no-ff` → postmerge」顺序与停纪律（非 0 停：不回收、不归档、不收口、不发布；`already_merged` 不重复合并；`bypassed` 拒绝「先入主干后补票」）。验证：`python skills/_shared/tests/check_skill_contracts.py` 0 命中；文本含 0/1/2 三出口处理。
- [x] 2.2 §五：归档前对「已合并」对象跑历史形态判定，`bypassed` 不归档并记原因。验证：同上；该段只指针判定器，不复制判定表。
- [x] 2.3 `integration-report.md` 合并结果列改 `已合并(--no-ff, <merge_sha>，形态 ok)` / `形态异常(<reason>)`，填写规则声明「形态结论 [必须] 来自判定器输出，[禁止] 手填」。验证：模板声明检查通过，列语义与标准 §四一致。
- [x] 2.4 `and-feature-admit/SKILL.md` 停止清单补一条「合并形态异常（HEAD 非 `--no-ff` 合并提交 / 已入主干无合并提交）」；第 52 行 `--no-ff` 义务不动。验证：`check_skill_contracts.py` 0 命中；`git diff` 可见第 52 行未改。

## 3. 台账

- [x] 3.1 `docs/roadmap.md` §7.1 F-05 行改 `已派发(enforce-admit-merge-form)`，去向同名。验证：状态在闭集内，表结构不变，与 F-19 行互不覆盖。

## 4. 集成验证

- [x] 4.1 `python -m pytest skills/_shared/tests -q` 全绿（含新模块与既有 `test_worktree_merge_check.py` 不回归）。验证：退出 0、无新增 skip。
- [x] 4.2 临时 git 仓按 D3 顺序演练两条路径：`--no-ff` 合并 → postmerge `ok`；FF → precheck `bypassed`。输出存档到迭代 `test-reports/`。验证：两条输出与 D6 期望逐字段一致，退出码 0 / 1。
- [x] 4.3 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/` 技能副本；守卫三件套（`check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py`）退出 0。验证：0 处不一致、三条 rc=0。
- [x] 4.4 目标机 systest 不回归（本 change 无新 shell 测试；判定器随 `_shared` 复制面过 28 套件）。验证：`summary.json` `status=pass`。

## Workflow follow-up

- 合入 master 后由 `and-feature-admit` 归档本 change；F-05 的首次真实触发在**下一轮** admit 的合并步骤，收口报告记「形态判定首次实跑」。
- 历史已发生的绕过只留报告、不回写 master 历史；若发现 `bypassed` 对象，交人决定恢复或废弃。
