# Tasks

## 1. 共享地板：删除判据与终态

- [x] 1.1 改写 `skills/_shared/references/safety-redlines.md` §三 的"已入 git"为可判定的**可还原性判据**（无未跟踪文件 / 修改内容等于某 ref 可达 blob / 删除文件受 HEAD 跟踪），并写明"三条全满足即可删，脏不构成阻断"，验证：`python skills/_shared/tests/check_norms.py .` errors=0，且人工复核判据对 `quiet-knight` 的三条逐一命中
- [x] 1.2 在同一 §三 加入**删除终态四项核查**（git 注册 / 目录内容 / 目录节点 / OpenCode 记录）与三态判定（已收敛 / 空壳残留 → 清空目录 / 删除未生效 → 保留交看管），明确"仅空目录可清"与"禁止回落 `git worktree remove` / `--force`"，验证：`python skills/_shared/tests/check_no_action_verbs.py` 与 `check_skill_self_ref.py` 均 0 违规

## 2. admit 回收细则与入口指针

- [x] 2.1 改写 `skills/and-feature-admit/references/integration-standards.md` §四：删除流程改为引用地板判据 + 四态终检编排，去掉与地板重复的判据正文，验证：`git grep -n "可还原" -- skills/` 只在 `safety-redlines.md` 出现定义、admit 文件仅有指针
- [x] 2.2 同步 `skills/and-feature-admit/SKILL.md` 的"合并后回收"义务句为指针式表述（不复述判据），验证：`python skills/_shared/tests/check_skill_self_ref.py` 0 违规

## 3. admit 归档裁定（退役 capability）

- [x] 3.1 在 `integration-standards.md` §五 写入三态裁定：被取代 → `openspec archive --skip-specs` + 记 `superseded-by`；未覆盖 → 停下交人；其他报错 → 记异常，验证：改动后跑 `python skills/_shared/tests/check_norms.py .` errors=0，并逐条核对三态与 proposal 一致
- [x] 3.2 在 §五 写明"禁止把旧 delta 改写指向新 capability（会降级现行 spec）"与"`skip_specs` 不得与 `specs/` 并存（validate 冲突）"，验证：文字断言与 CLI validate 行为一致（对任一含 delta 的 change 运行 `openspec validate` 观察 conflict 提示，不修改对象）

## 4. tidy 孤儿记录兜底

- [x] 4.1 改写 `skills/and-env-tidy/references/governance-standards.md` 的 `orphan_records` 段：`purge` 项从"人工一次性指引"改为"清空壳 + 核验目录消失"，保留"非空 / 被活跃或当前会话引用 → keep"判据，验证：`python -m pytest skills/_shared/tests/test_worktree_classify.py -q` 全绿（判据未变）
- [x] 4.2 同步 `skills/and-env-tidy/SKILL.md` 的兜底义务句为指针式表述，验证：`python skills/_shared/tests/check_skill_self_ref.py` 0 违规

## 5. 副本同步与守卫

- [x] 5.1 将上述 `skills/` 改动同步到 `.opencode/skills/` 副本（`_shared`、`and-feature-admit`、`and-env-tidy`），验证：`python skills/_shared/tests/check_skill_copy_sync.py` 输出 0 处不一致
- [x] 5.2 跑全部守卫：`check_norms` / `check_no_action_verbs` / `check_skill_self_ref` / `check_skill_residue` / `check_declaration_keys`，验证：全部 0 违规

## 6. 集成验证

- [x] 6.1 运行 `python -m pytest skills/_shared/tests -q`，验证：全部通过、0 失败
- [x] 6.2 以只读方式对两份历史 change 输出归档裁定预演（取代者、拟用 `--skip-specs`、预计 spec 不变），验证：预演结论与 design D2 一一对应，不执行归档
- [x] 6.3 按可还原性判据对 `quiet-knight` 做只读预判（无未跟踪 / 修改 blob 可达 / 删除文件受跟踪），验证：三条结论写入验证记录，不执行删除

## Workflow follow-up

- 按项目流程产出测试计划与分层证据（`dev-notes/test-plans/`、`dev-notes/test-reports/`），交 `/and-feature-qualify` 准出。
- 收口后在 master 侧执行一次性 backlog 清理：先对第一份历史 change 实跑 `archive --skip-specs` 核对终态，再处理第二份；按 D3/D4 清 14 个空壳；按 D1 处置 `quiet-knight`。
- 清理完成后复跑 `and-env-tidy` 盘点，确认孤儿记录与空壳归零。
- 归档本 change。
