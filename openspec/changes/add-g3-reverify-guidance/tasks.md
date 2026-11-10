# Tasks：G3 重验指引字段

## 1. 迭代自举（前置）

顺序注记（不跟踪）：迁址先行——工件滞留 `fill-concept-doc-norm-gaps` 的 worktree 期间，绑定基数 = 2（fail-closed）会先拦下该 change 自己的收口链，故迁址必须先于其收口执行；收口（解冲突 / merge / 重验 / admit）归 qualify 与 admit 流程，不是本 change 的任务。

- [x] 1.1 工件迁址先行：建本 change 自有 worktree（分支 `feature/add-g3-reverify-guidance`，基点 = `origin/master` 现值——与 fill-concept 余波零文件交叠），`openspec/changes/add-g3-reverify-guidance/` 四文件迁入并提交；验证：`worktree_branch_changes.py` 对新旧两 worktree 各报实有 change 集 = 1（旧 worktree 恢复单携带，绑定门禁解堵）
- [x] 1.2 迭代目录自举：在新 worktree 落 `dev-notes/feature/<YYYY.MM.DD>-add-g3-reverify-guidance/`（README 页脚身份锚 + 三件套；test-plan 表态按本轮改动面：unit needed——引擎与用例 TDD，systest / e2e not_needed——零入口与集群改动面）；验证：`worktree_merge_check.py --dir <新 worktree>` 的 `docs_triad` 全 ok
- [x] 1.3 收口同步门槛：待 `fill-concept-doc-norm-gaps` 收口合并进 master 后，新分支 `git merge master`（机械，预期零冲突——两 change 文件面不相交）；验证：master 首父链可见该 change 收口提交，且 merge 后新分支相对 master 树差异仅限本 change 自有工件（openspec 工件 + 迭代三件套；指纹口径含自有工件，字面「指纹一致」结构性不可满足），剔除自有工件段后 `code_fingerprint` 与 master 一致（实测 0cf4423a）——通过后方可开工第 2 组及之后任务

## 2. 引擎：reverify 块（TDD）

- [x] 2.1 先写单测（先红）：`skills/_shared/tests/test_worktree_merge_check.py` 新增用例组——阻断场景断言 `reverify` 四字段（`expected_fingerprint == code_fingerprint(dirpath)`、`needed_layers` 与声明面 + 表态一致、`machine_pointer` 取 fixture 装配面 `.opencode/machines/active`、`master_ahead_commits` 为数值），放行场景断言 `reverify is None`；验证：pytest 新用例失败（字段不存在）
- [x] 2.2 实现 `judge()` 结果体 `reverify` 块：层循环内收集激活层义务单位进 `needed_layers`（复用现算 `expected`，不重算），`allowed=false` 填充、`allowed=true` 为 `null`；验证：2.1 用例转绿，既有全量用例零回归
- [ ] 2.3 机器指针读取与降级：读工作树相对 `.opencode/machines/active` 单行去空白，缺失 / 畸形 → `null` + notes 提示（判定面零影响）+ 边界用例；验证：无装配面文件用例断言 `machine_pointer is None` 且 `allowed` 判定不变
- [ ] 2.4 主干落后数：经 `_git_ok` 执行 `git rev-list --count <分支>..master`，失败 / 无 master → `null` + 边界用例；验证：无 master ref 用例断言 `master_ahead_commits is None`
- [ ] 2.5 投影同构用例：纯文档豁免（`needed_layers` 全空）、表态段畸形（全层视同 needed）、声明面缺失（退化单位）三态断言指引块与判定路径同构；验证：三用例全绿
- [ ] 2.6 引擎 docstring 增 `reverify` 输出契约段（四字段语义、判定时刻快照语义、「不参与判定、不是豁免通道」声明）；验证：fixture 上跑 `python skills/_shared/worktree_merge_check.py` 输出 JSON 含 `reverify` 字段，人工核对 docstring 与实现一致

## 3. 双 skill 透传声明与版本

- [ ] 3.1 `and-feature-qualify`：`references/verify-standards.md` 门禁段加一句透传声明（阻断时 `reverify` 透传为重验事实基座，不参与判定、[禁止] 复述字段清单，契约权威指引擎 docstring）+ `SKILL.md` frontmatter `version` 提升；验证：`python skills/_shared/tests/check_skill_contracts.py` 退出码 0
- [ ] 3.2 `and-feature-admit`：`references/integration-standards.md` 门禁 / 未合并原因区加同构透传句 + `SKILL.md` frontmatter `version` 提升；验证：`check_skill_contracts.py` 退出码 0

## 4. 装配面同步与集成核验

- [ ] 4.1 经 `skills/_shared/local_copy_sync.py` 把本轮 `skills/` 镜像到本 worktree 装配副本 `.opencode/skills/`；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出码 0
- [ ] 4.2 集成核验：全量 `python -m pytest skills/_shared/tests/ -q` 退出码 0；`openspec validate add-g3-reverify-guidance --type change --strict` 退出码 0；验证：两命令退出码均 0，输出留痕

## Workflow follow-up

- 实施完成后按 and-feature-qualify 准出（分层测试证据回传迭代 `test-reports/` + 验证报告留痕），再经 and-feature-admit 收口合并。
- Archive the change after the project's review requirements are satisfied.
