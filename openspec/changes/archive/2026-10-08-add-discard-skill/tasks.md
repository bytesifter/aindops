# Tasks

## 1. 迭代层权威需求

- [x] 1.1 新增 `dev-notes/requirements/add-discard-skill/README.md`：背景、问题、决策 D1–D5（新 skill 而非模式 / 入口与硬顺序 / 已合并删除姿势 / 对象与动作 / 破坏性红线）、边界。验证：文件存在，proposal 的 Why/What 可在其中找到对应条目，无复述规范正文。

## 2. 已合并分支删除姿势修正 + 红线正名

- [x] 2.1 修改 `skills/and-tidy/references/governance-standards.md` §四：兜底删除序列改为「先探上游（`%(upstream)`），有则摘上游配置，再删本地分支」；明写非 `--force` / 非绕过、`git` 仍拒绝即停。验证：§四 序列完整、无 `-D`/`--force`；未合并分支仍被拒。
- [x] 2.2 修改 `skills/and-admit/references/integration-standards.md` §四：删本地分支改用与 2.1 相同姿势（同一坑）。验证：§四 文本一致，未合并仍拒。
- [x] 2.3 修改 `skills/_shared/references/safety-redlines.md`：为「删**已证并入 master** 的本地分支」补允许姿势的正名；并把 `and-discard` 与三件套**并列**纳入 §一 执行入口 与 §三 不可逆动作，新增破坏性授权条款。验证：`python skills/_shared/tests/check_no_action_verbs.py` 退出 0（新增行不得含非 `[禁止]` 的动作字面量）。
- [x] 2.4 姿势验证：在临时 git 仓库构造「分支已并入 master 但领先其 upstream」→ 确认原始 `git branch -d` 被拒；应用新姿势后删除成功；再构造「未并入 master」→ 确认仍被拒（安全网未拆）。验证：三段命令输出符合预期。

## 3. 新增 and-discard skill

- [x] 3.1 新增 `skills/and-discard/SKILL.md`：frontmatter（`name`/`version`/`description` 含反触发/`metadata.requires.bins`）；章节含 目标、执行入口（master worktree）、入参、安全红线（永久）、义务（读 tidy 报告→逐个归纳→人挑选→逐对象复验→受控删除→报告）、停止（目标塌）、标准驱动（指针 `references/`）、反触发、与共享模块协作边界。验证：文件存在、章节齐全、正文 ≤500 行。
- [x] 3.2 新增 `skills/and-discard/references/`（行为标准唯一权威，随 skill 分发）：候选来源与报告定位（最新且头部标识为 `and-tidy` 的报告）、报告=菜单非通行证、逐对象复验规则、删除对象清单（本地 worktree/本地分支/远端分支/会话/seed 派生）、删除序列、远端删除单独确认、排除当前会话所在 worktree、报告要求。验证：`references/` 非空且含上述规则；不含对其他 skill `references/` 的正文复述。
- [x] 3.3 新增采用声明 `openspec/specs/and-discard/spec.md`：由本 change 的 `specs/and-discard/spec.md` 在归档时并入（新能力）。验证：`openspec validate --strict --change add-discard-skill` 通过（归档后主 spec 含 Purpose）。

## 4. 副本与命令同步

- [x] 4.1 运行 `and update`（或标准入口）同步 `.opencode/skills/**`，新增 `.opencode/commands/and-discard.md`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出 0；`.opencode/skills/and-discard/` 与源逐文件一致；`.opencode/commands/and-discard.md` 存在。

## 5. 文档与登记

- [x] 5.1 更新 `docs/ops-skills-manual.md`：一览表与生命周期加入 `and-discard`（master 入口、硬顺序于 `and-tidy` 之后、受控废弃）。验证：文档含 `and-discard` 行与流程位；grep 无「三件套」旧口径遗漏。
- [x] 5.2 更新 `docs/process-vision.md` §五 能力现状：将受控废弃列入「已建」。验证：§五 出现该能力条目。
- [x] 5.3 按需更新 `AGENTS.md` §二 触发层/技能登记与 `norms/AGENTS-glossary.md`（若需 pointer）。验证：无失效指针；`python skills/_shared/tests/check_norms.py` 退出 0。

## 6. 集成验证

- [x] 6.1 `openspec validate --strict --change add-discard-skill` 通过；`openspec show add-discard-skill` 可读。
- [x] 6.2 运行 `skills/_shared/tests/` 全部守卫：`pytest skills/_shared/tests` 退出 0；`check_no_action_verbs.py` / `check_skill_copy_sync.py` / `check_declaration_keys.py` / `check_norms.py` 均退出 0。
- [x] 6.3 干跑演练（只读）：在 `D:/code/myagent` 对两个未合并 feature（`feature/retire-local-secret-file`、`feature/test-execution-rehoming`）跑 `and-discard` 的「读候选 + 逐个归纳 + 复验」三段，确认不删除、只产出候选与丢失清单。验证：演练后 myagent 分支/工作树状态不变；产出候选清单与归纳结果。
