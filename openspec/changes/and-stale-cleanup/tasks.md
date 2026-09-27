# Tasks

## 1. Skill 脚手架

- [x] 1.1 创建 `skills/and-stale-cleanup/` 目录与 `SKILL.md` 骨架（对齐 `and-worktree-manage` 结构：frontmatter 含 name/version/description/metadata.requires.bins，含 `references/` 子目录），验证：目录与文件存在，frontmatter 字段齐全
- [x] 1.2 在 SKILL.md 中定义双模式选择规则（分析默认 / 清理显式）与「本 skill 不做提交/合并/推送」的反触发声明，验证：与 `and-worktree-manage` 的 SKILL.md 反触发逐条对照无重叠

## 2. 门禁与范围限定

- [x] 2.1 实现 master 门禁检查（`git symbolic-ref --short HEAD` 解析为 master）：清理模式强制、分析模式放宽为只读，验证：在 master worktree 与游离态 worktree 分别调用，行为符合 spec 的「master 工作区执行门禁」
- [x] 2.2 实现当前应用限定：从当前会话获取 projectID，用 `GET /api/worktree?projectID=<当前>` 与 `GET /api/session?project=<当前>` 过滤数据源，验证：输出清单仅含当前 projectID 的对象，不含其他应用
- [x] 2.3 实现自保护：识别当前会话（调用会话 ID），将其 worktree 与自身从候选中硬性排除，验证：构造当前会话满足全部条件的场景，候选清单中不出现它

## 3. 候选判定

- [x] 3.1 实现 feature 分支枚举与已合并判定：`git for-each-ref refs/heads/feature/*` + `git merge-base --is-ancestor <分支HEAD> master`，验证：对仓库现有分支的判定结果与 git 实测一致（非 feature 分支排除、游离态 worktree 排除）
- [x] 3.2 实现三个时间维度采集：会话 `time.updated`（API）、分支 `committerdate`（for-each-ref）、worktree `reflog` 最后时间（`git -C <dir> reflog -1 --format=%cd`），验证：各维度输出与 git/API 实测时间一致
- [x] 3.3 实现「三种同时满足」与阈值参数（默认 15 天，调用者可覆盖），验证：构造任一时间维度未超阈值的用例，该三元组被排除并在报告标注未满足维度

## 4. 分析模式（只读，默认）

- [x] 4.1 实现只读盘点与候选清单输出（候选三元组 + 各维度时间 + 判定依据），验证：运行分析前后 `git status` 与会话/分支/worktree 清单不变（零副作用）
- [x] 4.2 实现三类附注输出：无沙箱会话（location 不在 opencode worktree 根下）、游离态 worktree 残留、非 feature 分支，验证：附注内容与 `worktree.list` 与 `session.list` 实际 inventory 一致
- [x] 4.3 在 SKILL.md 中定义分析模式输出契约（候选清单格式 + 附注格式），验证：按契约输出示例可被后续清理模式直接消费

## 5. 清理模式（确认后级联）

- [x] 5.1 实现级联清理链：`git worktree remove <dir>` → `git branch -d <branch>`（游离态无分支则跳过）→ `opencode session delete <id>`，每个写操作单独经用户确认，验证：在临时构造的测试 worktree/分支/会话上走通全链，中途拒绝确认时不执行后续写操作
- [x] 5.2 实现分支删除失败停止：`git branch -d` 失败时停下报告、不使用 `-D` 强制删除、遗留 worktree 与会话保持原状，验证：构造未完全合并分支场景，skill 停止且不执行会话删除
- [x] 5.3 在 SKILL.md 中记录与 `and-worktree-manage` 的协作边界（清理前若发现脏工作区，指引用户先收尾或明确丢弃），验证：SKILL.md 含该指引，不改变 `and-worktree-manage` 文件

## 6. 契约同步与集成验证

- [x] 6.1 将 `and-stale-cleanup` 行为契约同步到主 spec `openspec/specs/and-stale-cleanup/spec.md`（含 Purpose），验证：`openspec validate` 通过、`openspec list --specs` 出现 and-stale-cleanup
- [x] 6.2 端到端验证：在 master worktree 会话中运行分析模式输出真实候选清单，验证：清单与手工 `git`/API 盘点一致，且无任何对象被修改
