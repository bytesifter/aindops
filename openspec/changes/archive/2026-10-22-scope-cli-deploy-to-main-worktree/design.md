# Design

## Context

参见 `proposal.md` 的 Why。与设计相关的现状约束：

- linked worktree 检测原语已存在：`detectLinkedWorktree`（`cli/src/project.ts`，纯 fs：`.git` 为文件 → 解析 `gitdir:` → 该目录下存在 `commondir` 即 linked worktree）。
- 该原语目前只用于**源**侧（不能把 linked worktree 写成全局源）与 `--all` 的 `--skip-worktrees` 分支，从未用于**目标**侧的准入判定。
- `listExpectedSkillsFor` 以 `samePath(target, repoRoot)` 区分"源仓库"与"下游项目"，linked worktree 落后者，只取可分发集合。
- 测试侧已有可用夹具：`cli/test/cli.test.mjs` 的 `markLinkedWorktree`（写 `.git` 文件 + `commondir`），以及 `--skip-worktrees` 的批量用例。
- 实测证据：`and update --all --dry-run` 对本机 2 个 worktree 各计划写 18 个 skill；一次实际 `--all` 在 `quiet-knight` 留下 62 项脏改动。

## Goals / Non-Goals

**Goals:**

- 让"目标是否 linked worktree"成为**部署准入**的一部分，而不是批量开关。
- 让默认值表达正确行为：worktree 不写、不登记；逃生口必须显式。
- 迁移既有登记表，使 `and list` 与 `--all` 的计划不再出现 worktree 项。

**Non-Goals:**

- 不改变 `.opencode/` 由 git 承载这一前提，不为 worktree 设计"按分支部署"模式。
- 不改变下游项目的部署方式（其主工作树行为不变）。
- 不处理 `.opencode/commands/opsx-*` 等非管理子树的遗留文件（既有 update 语义已明确不碰）。
- 不引入新的部署面或声明面键。

## Decisions

### D1：linked worktree 永久不是部署目标（拒绝，而非条件跳过）

- **选择**：`init` / `update` 在目标为 linked worktree 时报错退出非 0；`--all` 默认跳过。
- **理由**：worktree 的 `.opencode/` 内容由 git 检出提供，与分支一一对应；任何外部部署都在与分支状态竞争。条件跳过（仅 HEAD 不一致时跳过）**不能**解决问题：即使同 commit，`listExpectedSkillsFor` 仍把 worktree 当下游，prune 掉 `distribute: false` 的仅本仓 skill（`and-machine-manage`），照样产生脏改动。同仓识别（把 worktree 当源仓库）虽能修 prune，却仍会用全局源的**当前内容**覆盖分支 worktree，跨分支语义无法自洽。
- **替代方案**：
  - 条件跳过：不足（见上）。
  - 同仓识别：复杂度高、跨分支语义不清，且对下游项目 worktree 仍要另一套规则。
  - 仅加强警告：等于不修。

### D2：拒绝 vs 跳过按入口区分

- **选择**：目标即当前目录（`init` / `update` 单项目模式）→ **拒绝**（退出非 0，提示"在主工作树更新"）；`--all` 批量模式 → **跳过 + 计划中报告原因**，不中断其余项目。
- **理由**：单项目模式是用户显式对某目录执行动作，静默 no-op 会让人误以为已更新；批量模式不应因单个不可写项让整批失败。这与既有 `missing` / `unreachable` 的失败隔离口径一致。
- **替代方案**：单项目也静默 no-op —— 否决（不可观测）；批量也报错 —— 否决（违反失败隔离）。

### D3：参数面反转，退役 `--skip-worktrees`

- **选择**：新增 `--include-worktrees`（仅可与 `--all` 连用）；`--skip-worktrees` 从参数表移除，出现即报错并说明"已默认跳过，无需该参数，改用 `--include-worktrees` 反选"。
- **理由**：默认值本身就是文档。保留旧参数会让"默认包含"这一危险行为有两种表达。报错而非静默忽略，确保旧脚本不会"看似成功、实际语义反转"。
- **替代方案**：保留旧参数为 no-op —— 否决（歧义）；同时保留两个互斥参数 —— 否决（无必要的组合爆炸）。

### D4：登记表迁移复用 `pruned` 口径，不新增状态、不改 schema

- **选择**：`--all` 计划阶段把 linked worktree 项列入"将清理"清单（与 `missing` / `not-installed` 同组），确认后从 `installs.json` 移除；`--include-worktrees` 时不迁移。不新增 `skipped(worktree)` 状态，不改 schema v2 字段。
- **理由**：worktree 路径对登记表而言就是"不应存在的项"，与 `missing` 同性质；复用既有不变式自愈机制，风险最小。新增状态会扩散到 `--json` / 退出码 / `and list` 三处消费方。
- **替代方案**：新增状态并长期保留条目 —— 否决（登记表永久噪声）；仅跳过不迁移 —— 否决（每轮重复跳过，`and list` 仍误导）。

### D5：检测原语复用 `detectLinkedWorktree`，失败按非 worktree 并保留 warning

- **选择**：目标侧判定直接复用现有纯 fs 实现，不新增 git 子进程调用；`.git` 为文件但无法解析时沿用既有行为（按非 worktree 处理并产出 warning）。
- **理由**：Windows 环境下避免依赖 shell / git 可执行文件；与源侧判定同源，避免出现"源侧认为是 worktree、目标侧不认为"的分裂。异常 `.git` 已在源侧同样按非 worktree 处理，保持一致。
- **替代方案**：调用 `git rev-parse --git-common-dir` 判定 —— 更权威但引入外部依赖与平台差异；fail-closed（无法判定即拒绝）—— 会把异常仓库挡在门外，超出本 change 的边界。

### D6：测试以既有夹具扩展，不新建真实 git worktree

- **选择**：复用 `markLinkedWorktree` 假夹具，新增/改写四组用例：`init` 拒绝、`update` 拒绝、`--all` 默认跳过 + 迁移、`--include-worktrees` 纳入；参数测试同步替换 flag。
- **理由**：测试不依赖真实 git 仓库与工作树，跨平台稳定（CI 与 Windows 本地一致）。
- **替代方案**：用真实 `git worktree add` 建 fixture —— 否决（慢、平台差异、清理成本）。

## Risks / Trade-offs

- **[风险] 用户既有脚本依赖 `and update --all` 顺带更新 worktree。** → 缓解：报错文案给出替代路径（在主工作树更新后由 git 传递）；README / 手册标注 **BREAKING**。
- **[风险] 登记表迁移误删"其实是独立项目"的路径。** → 迁移只针对 `detectLinkedWorktree` 返回 `linked: true` 的项；`unreachable` 项不参与。计划阶段逐项列出，`--dry-run` 可先核对。
- **[风险] 下游项目 worktree 无法再就地 `and update`，用户可能困惑。** → 缓解：错误信息明确"worktree 的 `.opencode` 由 git 提供，请在主工作树更新并合并/同步"。
- **[风险] 迁移后用户想恢复某个 worktree 的部署。** → 显式 `--include-worktrees` 仍可用；不提供隐式回退。
- **[取舍] 不做"同仓 worktree 按分支部署"的能力**：承认 `.opencode/` 是仓库内容而非 per-worktree 安装态，换取判定简单与零脏树。

## Migration Plan

1. 代码与测试落地后，`and update --all --dry-run` 应先显示 2 个 worktree 项进入"将清理"清单、其余项目计划不变。
2. `and update --all --yes` 执行迁移；`and list` 复核 worktree 项已消失。
3. 已存在的脏 worktree（`quiet-knight`）不由本 change 清理；由收口 / 看管按 `converge-closeout-terminals` 的可还原判据处置。
4. 回滚策略：回退本次提交即可恢复"默认包含 worktree"的旧行为；登记表不保存被删项，若需恢复执行 `and update --include-worktrees` 重新登记（主工作树内）。

## Open Questions

无。`--include-worktrees` 的长期去留可在使用一段时间后另案评估，不影响本 change 的 spec 与任务拆分。
