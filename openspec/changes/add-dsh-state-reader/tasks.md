# Tasks

> 执行口径（本 change 全局适用）：本 change [必须] 在**独立的 feature worktree**（分支 `feature/add-dsh-state-reader`）内实施——与 `add-dsh-target` 同处一个 worktree 会让合并门禁的 `branch_binding` 数到 2 个 change 而判违规（fail-closed）。python 测试一律用 `python -m pytest`；直接 `python test_xxx.py` 会因 pytest 文件不含 `__main__` 而静默退出 0（假绿）。

## 0. 开工前置

- [x] 0.1 新建独立 feature worktree 并迁入（分支 `feature/add-dsh-state-reader`），基线取 `master`（含 `add-dsh-target` 合入后的提交）；验证 `git branch --show-current` 为该分支、且 `git diff --name-only master...HEAD` 只含本 change 目录
- [x] 0.2 跑既有基线：`python -m pytest skills/_shared/tests -q` 与 `bash` 类守卫全绿，确认起点无回归；验证两侧退出码 0（pytest 398 全绿；shell 29 套件 28 绿，`dashboard-catalog` 仅「jq 可用」前置因本机缺 jq 失败——runner 载体有 jq，非代码回归）

## 1. DSH 源的数据结构与探测

- [x] 1.1 编写 DSH 源的单测：mangled 目录名到 cwd 的投影与 `identity.cwd` 校验、目录名碰撞记 `ambiguous`、项目不存在记 `not-found`；样例 [必须] 同时覆盖 `session-<id>/` 与裸 UUID `<id>/` 两种目录（后者首帧断言 `origin=subagent`、`parentSession`、`delegationDepth≥1`）；验证 `python -m pytest skills/_shared/tests/test_dsh_source.py -q` 红后绿
- [x] 1.2 实现 `skills/_shared/dsh_source.py`（项目锚点解析 + 会话目录清单），只读、零解压（仅读首帧与投影 JSON）；目录枚举 [必须] 同时接 `session-<id>/` 与 `<id>/`，首帧 `parentSession` / `origin` / `delegationDepth` 映射为 `parent_id` / 来源；验证 1.1 转绿
- [x] 1.3 编写存储版本用例：`session.v4` 正常、`session.v5` 记 `format-unknown` 并降级；覆盖 top-level 与 subagent 两种目录形态；验证 `python -m pytest skills/_shared/tests/test_dsh_source.py -q` 全绿

## 2. 会话面与归档态

- [x] 2.1 编写会话投影读取用例：投影存在（标题 / 统计 / cwd）、投影缺失但目录存在（`cache-miss` + 目录兜底）、两者都缺（`not-found`）；投影与目录均须覆盖 `session-<id>` 与裸 UUID `<id>` 两种形态；subagent 的 `parentSession` 取首帧、不依赖投影；验证 `python -m pytest skills/_shared/tests/test_dsh_sessions.py -q` 全绿
- [x] 2.2 实现投影读取与目录兜底合并逻辑（同一 session id 只出力一条，来源标 `projcache` / `dir-scan`）；id 归一 [必须] 先剥可选 `session-` 前缀，subagent 输出带 `parent_id`；验证 2.1 转绿
- [x] 2.3 编写归档态用例：`workspace.json` 的 `global.archivedSessionIds` 命中记为已归档、未命中记为活跃、文件缺失记为 `unknown`；subagent 不在 workspace 登记 → 父会话归档态继承、父不可解析记 `unknown`（[禁止] 默认活）；workspace 读取须兼容 `tables.workspaces[<id>].sessionIds` 空格串形态；验证 `python -m pytest skills/_shared/tests/test_dsh_sessions.py -q` 新增用例全绿
- [x] 2.4 实现归档态读取与 `time_archived` 语义映射（top-level 查 workspace；subagent 按父继承 / 父缺失记 `unknown`）；验证 2.3 转绿
- [x] 2.5 编写闲置口径用例：取 `session.v4.jsonl.zstd` 的**文件** mtime 换算天数、断言实现未使用目录 mtime、`idle_source` 取值（`file-mtime` / `table` / `unknown`）；top-level 与 subagent 两种形态均适用；验证 `python -m pytest skills/_shared/tests/test_dsh_sessions.py -q` 全绿

## 3. 工作树面（git 原生）

- [x] 3.1 编写工作树解析用例：`git worktree list --porcelain` 输出解析为路径 / 分支 / HEAD / detached 四字段，linked worktree 判据复用既有 `detectLinkedWorktree` 口径；验证 `python -m pytest skills/_shared/tests/test_git_worktrees.py -q` 全绿
- [x] 3.2 实现工作树读取并让输出带 `worktree_source: git`；与 opencode `worktree` 表字段并存时以 git 为准并记因；契约 `worktree_source` 取值新增 `git`，DSH 下无宿主注册表 → `unregistered_worktrees=null`、E3 按 N/A（[禁止] 空表当「全量未登记」）；验证 3.1 转绿

## 4. 源链接入与契约

- [x] 4.1 编写源链用例：dsh 装配面命中时先跑 DSH 源、失败逐级降级且 `source_reasons` 记因；opencode 装配面命中时行为与改造前一致（回归断言）；验证 `python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 全绿（新增用例 + 既有用例）
- [x] 4.2 在 `worktree_inventory.py` 接入宿主探测与 DSH 源链，输出结构保持 `inventory-contract` 契约不变；验证 4.1 转绿
- [x] 4.3 扩写 `skills/_shared/references/inventory-contract.md`：DSH 源端点（`session-<id>` / 裸 `<id>` 双形态、`global.archivedSessionIds`、`tables.workspaces[].sessionIds` 空格串）、四对象映射表（含 subagent → `parent_id` / 归档态继承）、`session_source=dsh` 与 `source_reasons` 的 DSH 取值、`cache-miss` / `ambiguous` / `format-unknown` 三个记因值；同步 `worktree_source` 枚举新增 `git` 与 E3「无注册表 → N/A」判据（该字段本身已存在，[禁止] 重复新增）；验证契约里每个新增取值都能在引擎输出中找到（跑一次 `--json` 抽样核对）

## 5. 消费方判据

- [x] 5.1 改 `and-worktree-audit`（SKILL.md + `audit-standards.md`）：一审入口表述从「`opencode db` SELECT」改为「盘点引擎按宿主源链」，判据指针指向契约；E3 判据补「`worktree_source=git` 时注册表不可得 → N/A，[禁止] 按空表差集」；验证该两文件不再复述 db 查询细节（`Select-String 'opencode db'` 计数为 0），`check_skill_contracts.py` 全绿
- [x] 5.2 改 `and-env-tidy`（SKILL.md + `governance-standards.md`）：闲置阈值与项目锚点表述按源链口径；E3 / 注册表对账同步「`worktree_source=git` → 无注册表，N/A」与 subagent 归档态 `unknown` 口径；验证 `.opencode` 与 `opencode db` 字面量清零、契约指针存在
- [x] 5.3 改 `and-feature-discard`（`discard-standards.md`）：会话回收增「DSH：`N/A（dsh 不支持 会话删除）`，引导人工」分支，[禁止] 直接删 `~/.dsh/sessions` 文件；验证标准中两种宿主处置均可检索到，且无删除文件动作
- [x] 5.4 更新报告模板 `worktree-audit-report.md` 与 `governance-report.md` 的取值枚举（`idle_source` / `worktree_source` / `N/A`），头部口径允许 DSH 的 `dsh` 版本（无 opencode 版本 / 表名时记 `N/A`）；验证模板渲染一例报告无占位残留

## 6. §六 身份链补步与降级判据

- [x] 6.1 在 `norms/AGENTS-openspec.md` §六「分支兜底」条款段补 DSH 宿主建树步骤（name 传 change 名 → `git switch -c feature/<change>` → 确认非空分支名），并把 §六「降级」条款改写为可执行判据（哪项检查、记什么状态、fail 还是 skip）；验证 `python skills/_shared/tests/check_norms.py .` 无新增错误
- [x] 6.2 编写身份链用例：分支 `feature/<change>` + 迭代目录后缀 `<change>` + 页脚全 ref → `resolve_iteration` = ok；分支为 `<change>`（无前缀）→ 仍为 missing（证明补步是必要而非可选）；验证 `python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿

## 7. 能力登记表

- [x] 7.1 新增能力登记表（opencode / dsh × sessions / worktrees / app-state），落点与权威在 `inventory-contract.md`；验证契约中表与 D6 设计一致，且三个消费方 skill 均以指针引用它
- [x] 7.2 编写登记表消费用例：写能力缺失 → `N/A` 记因；写能力存在但读取失败 → 红；验证 `python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 新增用例全绿

## 8. 集成验证

- [x] 8.1 在 andops 自仓（DSH 装配）跑一次 `and-worktree-audit`，工作树清单与 `git worktree list` 逐条一致、`source_reasons` 含 `dsh-projcache` 或 `dir-scan`；对照改造前记录说明差异仅限新增来源
- [x] 8.2 跑守卫套件：`check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全部退出 0
- [x] 8.3 跑盘点相关全量单测：`python -m pytest skills/_shared/tests -q` 全绿（含新增的 `test_dsh_source` / `test_dsh_sessions` / `test_git_worktrees`）
