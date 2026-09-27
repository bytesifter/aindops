# Design

## Context

现状约束（详见 proposal.md - Why）：`and-worktree-manage` 与 `and-stale-cleanup` 各自内嵌只读分析模式且口径不一；`and-stale-cleanup` 的「三时间同时超阈值」判定实测几乎无候选；收尾链合并需逐次确认。skill 发现根为 `D:/code/andops/skills`（全局配置 `"skills": ["D:/code/andops/skills"]`，用户已从旧仓库名 `myagents.md` 手动更新为改名后的 `andops`，两处改动均确认正确），skill ID = SKILL.md 所在目录名。opencode 当前版本 v2.0.18，skill 默认出现在「/」命令目录。

## Goals / Non-Goals

**Goals:**
- 三个独立 skill（`and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`），三个平级目录、各一个「/」命令
- `cleanup` / `solidify` 以 `analyze` 为前置盘点依赖，产物仅经对话上下文传递
- 清理判定放宽为「各时间维度独立超龄」，清理目标仍限定 feature 分支
- 固化链合并 master 默认直接执行，仅冲突/异常时停下探索

**Non-Goals:**
- 不落盘 analyze 产物（无中间文件 / 临时 JSON）
- 不做「一个 skill 三模式」合并方案（探索中已否决，见 Decisions D1）
- 不触碰 opencode 本体、不实现新 API 端点
- 游离态 worktree / 无沙箱会话 / 非 feature 分支的删除仍不在清理范围（仅 analyze 提示）

## Decisions

**D1 三个独立 skill（平级目录），而非一个 skill 三模式**
三个模式（分析/清理/固化）分别建 `skills/and-worktree-{analyze,cleanup,solidify}/SKILL.md`。理由：skill ID = 目录名，独立目录各得一个「/」命令、各自精准触发（「清理」只加载清理 skill）、上下文聚焦、反触发清晰、可独立演进。备选（单 skill 内三模式，靠 description 让模型分流）被否：一个 description 触发三件事，触发模糊，且每次加载整个 skill 上下文。备选（三 skill 嵌套在 `and-worktree-manage/` 子目录）被否：ID 会冲突或取到子目录名，非预期。

**D2 分析产物不落盘，经对话上下文传递**
`and-worktree-analyze` 只把分类结果输出到对话上下文，`cleanup` / `solidify` 依赖同会话内的该结果选择目标。理由：产物是瞬态视图，落盘引入临时文件清理负担与过期风险。备选（写 `_shared/` 临时 JSON）被否：用户明确「产物不落盘」。代价：三个 skill 必须同一会话内串行调用，跨会话需重跑 analyze——由 skill 内部「未运行 analyze 则先执行盘点」兜底（见 D4）。

**D3 清理判定放宽：各时间维度独立判定**
候选三元组（会话 / 分支 / worktree）的每个时间维度**各自**独立判定是否超阈值（默认 15 天，可参数覆盖），任一维度超龄即提示该维度可清理并标注其余维度状态，取代旧的「三者同时超阈值」。理由：实测中「三者同时超」几乎无候选，是鸡肋根因；独立判定让提示始终有产出。清理执行仍限定「已合并 master 的 feature 分支」+ `git branch -d` 安全兜底（未完全合并自动失败、不用 `-D`），风险面不扩大。

**D4 cleanup / solidify 内嵌「先 analyze 再执行」的硬前置**
两个 skill 的 SKILL.md 写死：先加载 `and-worktree-analyze` 完成盘点分类，再基于结果执行本模式；调用者未先跑 analyze 时，skill 内部先执行盘点步骤。理由：保证分类口径一致（cleanup 自盘可能与 analyze 展示对不上），且让「产物不落盘」在跨 skill 场景自洽。代价：每次多一步盘点加载——同一会话内结果已在上下文，实际代价可忽略。

**D5 合并默认直接执行，冲突才探索**
`solidify` 合并步骤：先 `git merge-tree master HEAD` 预判，无冲突直接执行 `git merge master` 并报告（无需再次确认）；有冲突或预判命令报错则停下，报告冲突清单、给出解决建议与方案，经确认后按方案解决并重新合并。理由：`git merge master` 是本地、可逆、低风险操作，且已有预判保证，默认执行符合「默认行为、特殊才探索」的直觉。备选（维持逐次确认）被否：与用户明确要求冲突。

**D6 共享逻辑抽到 `_shared/`**
盘点（worktree/会话/分支清单、projectID 过滤）、门禁（当前应用/自保护）、分类判定（活跃/超龄/游离/无沙箱/非 feature）抽到 `skills/_shared/`（沿用已有 `_shared/skill_cache.py` 先例），三个 skill 引用同一份逻辑，避免三处重复与口径漂移。每个 skill 的 SKILL.md 指向共享文件的相对路径。

**D7 命名：旧 skill 改名迁移**
`and-worktree-manage` → `and-worktree-solidify`、`and-stale-cleanup` → `and-worktree-cleanup`，新增 `and-worktree-analyze`；旧目录与 spec 移除（proposal 已标 BREAKING）。旧 skill 名在所有引用处（AGENTS 索引、文档、spec）同步更新。备选（保留旧名）被否：三模式命名统一为 `and-worktree-*` 前缀利于发现与归属。

**D8 测试分层与验证策略（本次 change 内只做 L1 行为层）**
skill 是给 AI 的指令文档而非可执行程序，验证分两层：
- **L1 行为层（本次 21 个任务全部覆盖）**：在 worktree 内直接按 SKILL.md 步骤执行 git/opencode 命令验证，不依赖 skill 被 opencode 加载。分析产物不落盘、跨 skill 上下文传递等行为也在此层验证（同一会话内按三个 SKILL.md 依次手动执行）。
- **L2 集成层（本次不验证，延后）**：skill 被发现、description 触发、加载后指令生效。因当前在独立 worktree 迭代且不合并 master，`D:/code/andops/skills` 仍是旧版，L2 无法在当前 worktree 验证；合并 master 后由全局配置（`skills -> D:/code/andops/skills`）自然加载验证。
理由：L2 依赖仓库合并状态，与本次「worktree 内迭代、先不合并」的节奏冲突；延后至合并后验证不阻塞行为正确性。

## Risks / Trade-offs

- [跨 skill 依赖同会话] → cleanup/solidify 未跑 analyze 时内部先盘点（D4），不依赖调用者纪律
- [改名破坏外部引用] → 任务清单含全仓 grep 更新旧名引用；spec REMOVED delta 提供迁移说明
- [合并默认执行带来意外] → 预判（merge-tree）兜底 + 合并失败/冲突即停（D5），不自动解决冲突
- [「独立超龄」提示增多、候选过多] → 清理执行仍限定「已合并 feature 分支」+ 每写操作单独确认，提示多但删除仍受控
- [analyze 产物不落盘、跨会话丢失] → 属设计内取舍；同会话内上下文已在，跨会话重跑 analyze 即可

## Migration Plan

1. 新建 `skills/and-worktree-analyze/`、`skills/and-worktree-cleanup/`、`skills/and-worktree-solidify/`（SKILL.md + references），共享逻辑入 `skills/_shared/`
2. 删除 `skills/and-worktree-manage/`、`skills/and-stale-cleanup/`（先确认无未迁移引用）
3. 全仓 grep 旧 skill 名引用并更新
4. spec 同步：本 change 归档时，3 个新能力 spec 入库、2 个旧能力 REMOVED 移除
5. 回滚：git revert 本 change 相关提交即可恢复旧 skill 与 spec（内容均在版本历史）

## Open Questions

无。
