# Design

## Context

本 change 在团队规范仓库（myagents.md）新增 worktree 管理 skill 的行为契约与实现。动机见 proposal.md - Why。约束：只处理当前 worktree（单 worktree 作用域），分支名经人确认（交互式），分支命名规则预留规范驱动接口。仓库既有 skill 分两种形态：纯指令型（audit-* 系列：SKILL.md + references/，无代码）与带引擎型（validate-article：SKILL.md + engine.py + references/ + sources.yaml）。opencode 自身已内置 worktree 管理（`src/worktree/index.ts`，目录名 `Slug.create()` 随机 形容词-名词 生成，非游离态分支名固定为 `opencode/<name>`）。

## Goals / Non-Goals

**Goals:**
- 设计一个可落地的交互式 skill 流程：能力 1（只读差异分析与冲突预判）+ 能力 2（确认后落分支/合并/推送）
- 明确分支名"AI 会话总结 → 人确认"的门禁形态，以及未来切换规范驱动时无需改流程
- 与 opencode 既有 worktree 行为兼容（目录名、`opencode/` 分支前缀规范）

**Non-Goals:**
- 本 change 不落地分支命名规范正文（`AGENTS-*.md` 内容留作未来独立 change）
- 不实现跨 worktree 批量操作
- 不处理 validate-article-source-registry 的既有主 spec 账目问题（独立事项）
- 不写 skill 的执行代码（实现属 apply 阶段）

## Decisions

### D1 skill 形态：纯指令型（SKILL.md + references/），不带引擎

**决策**：worktree 管理 skill 采用纯指令型——SKILL.md 定义流程，references/ 存放边界与命令清单，由 AI 按指令执行 git 命令；不写 engine.py。

**理由**：本 skill 的操作对象是 git 命令（switch/merge/push/status），每个命令语义清晰、数量少，AI 直接执行即可；与 audit-* 系列（纯指令型）一致，比 validate-article 的引擎形态轻量。worktree 状态判定（游离/分支、领先/落后）用 `git status`/`git branch -vv`/`git symbolic-ref HEAD` 即可，无需脚本汇总。

**备选**：带 engine.py 做状态汇总（如列出所有 worktree 状态）——但本 skill 限定单 worktree，无跨 worktree 汇总需求，否决。

### D2 能力 1 的实现：git 原生命令组合（只读）

**决策**：能力 1 用以下只读命令组合完成差异分析与冲突预判：
- 游离态判定：`git symbolic-ref -q HEAD` 失败即游离（或 `git rev-parse --abbrev-ref HEAD` 输出 `HEAD`）
- 差异清单：`git diff --stat master...HEAD`（三点对比，取共同祖先后的差异）
- 冲突预判：`git merge-tree master HEAD`（不产生工作区变更的合并预演，输出冲突信息）

**理由**：`git merge-tree` 是无副作用的冲突预演，符合"只读分析不修改"的契约；三点 diff 只展示当前 worktree 相对 master 的增量，避免把 master 侧历史混入。

**备选**：`git merge --no-commit --dry-run`——会触碰 index，不算纯只读，否决。

### D3 能力 2 的交互式门禁：分支名"会话总结 → 人确认"

**决策**：能力 2 分支名步骤固定为交互式门禁——AI 读取当前会话上下文（对话主题、目标），总结生成 kebab-case 候选名，在对话中展示并请求用户确认；用户确认前不执行任何写操作。

**理由**：分支名是语义信息，只有会话参与者（人/AI 对话）知道"在做什么"；skill 无法从 worktree 目录名（随机动物名）或 changes 目录（仓库级共享，无法定位单个 worktree 对应哪个 change）可靠推断。人确认是最终安全阀，也符合本仓库"AI 提方案、人拍板"的协作基调。

**备选 A**：从 openspec in-progress change 名派生——经调查 changes 目录是仓库级共享的（多个 worktree 看到同一份），无法区分当前 worktree 在做的 change，否决。
**备选 B**：用 worktree 目录名（eager-otter 等）——唯一现成但无语义，且与"分支名表达工作内容"冲突，仅作兜底记录在 references/。

### D4 游离态落分支锚点：基于当前 HEAD

**决策**：游离态下分支创建用 `git switch -c <候选名>`（默认锚定当前 worktree 的 HEAD，即游离点），不用 `-c <候选名> master`。

**理由**：游离点承载了当前 worktree 的工作（可能含未提交改动），基于它建分支才能保住工作；基于 master 建分支会丢失游离点内容。已与 opencode 语义核实：`git switch` 是切换，`-c` 才创建，默认锚定当前 HEAD。

### D5 主干同步方向：merge（master → 当前分支），不用 rebase

**决策**：能力 2 的合并用 `git merge master`（在分支上把 master 合进来），不用 rebase。

**理由**：merge 保留合并记录、不重写当前分支历史，对"工作分支收尾、未来合回主干"的场景更安全；rebase 会改写提交时间线，在分支已推送远端后风险高。冲突时报告文件清单停止，不自动解决。

### D6 推送：首次 `git push -u origin <分支>` 建立跟踪

**决策**：推送远端用 `git push -u origin <当前分支>`（无跟踪时建立跟踪），已有跟踪则普通 `git push`。

**理由**：`-u` 一次性建立 tracking，后续推送无需再指定；与"防工作只存本地"的动机一致——推送后远端可恢复。

### D7 规范驱动接口预留：sources 式规则来源（对齐 validate-article 模式）

**决策**：SKILL.md 声明"分支命名判定标准不在本文件内"，当前由 AI 会话总结生成候选；实现侧预留 `references/branch-naming.md` 描述接口契约——未来规范体系定义分支命名规则后，运行时经项目根 `AGENTS.md` 定位并抽取，据此生成候选名（对齐 validate-article 的 sources.yaml 规范驱动模式）。本 change 不创建规范正文。

**理由**：符合 AGENTS.md §六.8（约定性规则进规范）与 §六.9（specs 只保留 skill 行为契约）；分支命名规范是团队级约定，未来应落 `AGENTS-*.md`，skill 只消费。

## Risks / Trade-offs

- [分支名依赖 AI 会话总结质量] → 人确认门禁兜底：候选名不理想用户可直接改，确认即最终决定
- [游离态含未提交改动时 switch 失败] → references/ 记录检查顺序：先 `git status` 确认工作区状态，必要时提示先提交/暂存（stash），再执行 switch
- [merge master 产生冲突] → 契约要求报告冲突清单并停止，不自动解决；人/AI 解决后重新执行
- [未来规范驱动切换时流程变化] → 门禁点（人确认）不变，仅候选名来源从"会话总结"变"规范抽取"，D7 接口预留保证无破坏
- [与 opencode 内置 worktree 管理重复] → 本 skill 定位是"会话收尾工作流"（差异分析+合并+推送），opencode 内置管创建与目录；两者不冲突，SKILL.md 引用 opencode 行为作为兼容基线

## Migration Plan

1. apply 阶段：创建 `skills/worktree-manage/`（SKILL.md + references/branch-naming.md），归档 change 后同步主 spec `openspec/specs/worktree-manage/spec.md`
2. 分支命名规范正文留未来独立 change（新增 `AGENTS-*.md` 章节），届时按 D7 接口接入
3. 回滚：skill 为新增文件，删除目录即可；主 spec 归档后如需回滚走新 change

## Open Questions

无——设计决策均已在本文件落地；分支命名规范的具体内容属未来 change，不阻塞本 change。
