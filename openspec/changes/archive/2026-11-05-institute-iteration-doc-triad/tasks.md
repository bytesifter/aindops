# Tasks：institute-iteration-doc-triad

## 1. 规范条款（判据先行）

- [x] 1.1 `norms/AGENTS-docs.md` §1.8 补 proposals 产出义务条款（迭代为单位、落点 `dev-notes/proposals/<迭代名>/`、向前生效不追溯）；验证：条款与 :173 requirements 触发条款同构，模态用 [必须]/[禁止]/[推荐]
- [x] 1.2 §1.8 新增对齐语义小节：机械判据（同名目录 + 非空 + R 项互引）与语义判据（R 项 → 技术决策 → needed 层通过标准的链覆盖，AI 判定留痕）分写；验证：措辞与 design D1/D2 一一对应，未写引擎字段名；`check_norms.py` 对该文件通过

## 2. 引擎扩展（docs_triad + 排除项）

- [x] 2.1 `skills/_shared/worktree_merge_check.py` 新增三方案存在性检查（同名目录 + 非空阈值 + 互引 grep），输出 `docs_triad` 字段，任一 missing/broken 即门禁 fail；验证：`test_worktree_merge_check.py` 新用例覆盖全齐/缺一/空壳/互引断四态
- [x] 2.2 `FINGERPRINT_EXCLUDES` 加 `dev-notes/governance/`；验证：新用例断言治理报告变更不影响树指纹，requirements/proposals/test-plans 变更仍影响指纹
- [x] 2.3 对当前 worktree 存量跑一次只读门禁，确认现有 change 判定结果与预期一致；验证：运行输出留档

## 3. skill 门禁接入（按指针纪律写）

- [x] 3.1 `and-feature-qualify/SKILL.md` [门禁] 区加三方案校验步骤：判据指针句「见 AGENTS-docs.md §1.8」+ 调引擎 `docs_triad` + 语义对齐 AI 判定留痕；验证：无判据正文复述（守卫复述检查通过）
- [x] 3.2 `and-feature-admit/SKILL.md` 加同语义校验（准入时刻重判）；验证：同上
- [x] 3.3 `openspec/config.yaml` context 的 dev-notes 清单补 `test-plans/`、`proposals/`；验证：清单与 dev-notes 实际目录一一对应

## 4. 集成验证

- [x] 4.1 收口套件全量跑（worktree_merge_check 含 docs_triad 用例 + check_norms + 守卫）；验证：全绿，证据指纹入库
- [x] 4.2 端到端演练：以一个测试 change 走 qualify 门禁（先缺 test-plans 被拦 → 补齐后过）；验证：fail-closed 与放行两态均有运行证据

## Workflow follow-up

- 按 qualify 流程走本 change 准出（本 change 自身的三方案文档即首个按新契约落地的正面样本）。
- 准出后执行 and-feature-admit 完成准入。
- 此后在途迭代的补课义务按新契约向前生效。
