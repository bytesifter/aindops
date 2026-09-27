# Tasks

## 1. 共享盘点逻辑层（_shared）

- [x] 1.1 在 `skills/_shared/` 新增盘点模块（worktree 清单经 `GET /api/worktree?projectID=`、会话清单经 `GET /api/session?project=`、feature 分支经 `git for-each-ref refs/heads/feature/*`，均带 projectID 过滤），并验证对当前应用能输出完整清单（与 `opencode api` 实测结果一致）
- [x] 1.2 在 `skills/_shared/` 新增分类判定模块（活跃可固化 / 超龄可清理 / 游离态 / 无沙箱 / 非 feature 分支，阈值默认 15 天、可参数覆盖），并验证对构造样例能产出正确分类与判定依据
- [x] 1.3 在 `skills/_shared/` 新增门禁模块（当前应用限定、当前会话自保护），并验证自保护能硬性排除调用会话
- [x] 1.4 为三个共享模块各补充 `references/` 契约说明（数据源端点、命令、路径归一化规则），并验证说明与实际调用一致

## 2. and-worktree-analyze（新 skill）

- [x] 2.1 新建 `skills/and-worktree-analyze/SKILL.md`：只读盘点当前应用全部 worktree/会话/分支，调用共享盘点模块，验证分析输出含全部对象且未修改任何对象
- [x] 2.2 在 SKILL.md 实现分类展示输出契约（五类分组 + 判定依据 + 阈值），调用共享分类模块，验证对当前应用输出符合契约格式
- [x] 2.3 在 SKILL.md 声明「产物不落盘、仅对话上下文传递」，验证执行过程不产生任何中间文件
- [x] 2.4 编写并验证 analyze 自测用例：对当前应用跑一遍，输出无报错、分类齐全

## 3. and-worktree-cleanup（由 and-stale-cleanup 改名演化）

- [x] 3.1 新建 `skills/and-worktree-cleanup/SKILL.md`（删除旧 `skills/and-stale-cleanup/`）：声明依赖 `and-worktree-analyze` 前置盘点，验证未运行 analyze 时 skill 先执行盘点再进入清理
- [x] 3.2 实现候选判定：feature 分支已合并 master（`git merge-base --is-ancestor`）+ 各时间维度独立超龄（默认 15 天、可参数覆盖），验证对构造样例的判定与 spec「各时间维度独立超龄」一致
- [x] 3.3 实现确认后级联清理（worktree remove → branch -d → session delete，每写操作单独确认；branch -d 失败即停不用 -D；脏 worktree 指引先固化），验证对受控测试仓库完整流程与 spec 场景一致
- [x] 3.4 将旧 `and-stale-cleanup/references/`（api-contract、defaults）迁移/改写进新 skill，验证引用的端点与命令仍可用

## 4. and-worktree-solidify（由 and-worktree-manage 改名演化）

- [x] 4.1 新建 `skills/and-worktree-solidify/SKILL.md`（删除旧 `skills/and-worktree-manage/`）：声明依赖 `and-worktree-analyze` 前置盘点，验证未运行 analyze 时 skill 先执行盘点再进入固化
- [x] 4.2 实现单 worktree 作用域 + 提交（确认后 `git add -A` + `git commit`）+ 落分支（游离态经确认 `git switch -c`，已有分支跳过），验证与 spec「单 worktree 作用域限定 / 提交未提交工作 / 落分支经用户确认」一致
- [x] 4.3 实现合并默认直接执行：`git merge-tree master HEAD` 预判无冲突即直接 `git merge master`（无需再确认），有冲突/报错即停并给出解决建议，验证对无冲突分支合并自动完成、对冲突分支停下探索
- [x] 4.4 实现推送远端（无跟踪 `push -u`、有跟踪普通 push，确认后执行），验证两种场景
- [x] 4.5 将旧 `and-worktree-manage/references/branch-naming.md` 迁移进新 skill，验证分支名规则引用仍生效

## 5. 引用更新与收尾

- [x] 5.1 全仓 grep `and-worktree-manage` 与 `and-stale-cleanup` 旧名，更新所有引用（AGENTS 索引、文档、其他 skill 反触发引用），验证 grep 无残留旧名（spec REMOVED delta 除外）
- [x] 5.2 确认 `skills/_shared/skill_cache.py` 既有逻辑与新共享模块无冲突，必要时调整并验证不影响既有 skill
- [x] 5.3 端到端验证三 skill 同会话串行：analyze 分类 → cleanup 清理一条候选（确认后）→ solidify 固化一条活跃（合并默认执行），验证流程贯通
- [x] 5.4 `openspec validate --changes --strict` 通过；归档同步后 `openspec/specs/` 含 3 个新能力、不含 2 个旧能力
