# Design

## Context

分支工作流已隐含于两个 skill 契约：`and-worktree-manage`（提交 → 落分支 → 合并 master → 推送，且预留「从规范体系抽取分支命名规则」接口）与 `and-stale-cleanup`（按 `feature/*` 前缀 + 已合并 master 判定清理）。仓库实践与 `AGENTS-project.md` §五「通用开发规范」为承载落点。动机见 proposal.md - Why。

## Goals / Non-Goals

**Goals:**

- 将分支管理约定成文，且**极简**（约 5-8 行），只写团队增量 + 开源模型指针
- 接通 `and-worktree-manage` 预留的规范驱动接口，命名规则权威源可被 skill 运行时抽取
- 保持与既有 skill（worktree-manage / stale-cleanup）行为完全兼容

**Non-Goals:**

- 不发明新分支模型（引用成熟开源标准 GitHub Flow）
- 不新增独立规范文件、不改 `AGENTS.md` §二 路由表
- 不做「规范引用化瘦身」系统性改造（本 change 只做分支管理这一小块，瘦身另立 change）
- 不打 tag 动作纳入 skill（发布为人工/CI 动作，规范只约束时机与命名）

## Decisions

### D1 模型：GitHub Flow，明确排除 Git Flow

本团队分支管理采用 **GitHub Flow**（单一长期分支 + feature 短分支 + tag 发布），参考 GitHub 官方 Guide 并附出处。

| 需求点 | 对应模型 |
|---|---|
| feature/xxx 开发、合并 master | GitHub Flow 功能分支 |
| master 集成 + 测试 | GitHub Flow 单一长期分支 |
| tag 即发布、无 release 分支 | GitHub Flow 发布=打 tag |
| 只向前修复 | GitHub Flow "hotfixes are just feature branches" |

**排除 Git Flow**（Driessen 模型：master + develop + release/* + hotfix/* 多分支、维护多版本线）——与「tag 即快照、不维护旧版本」需求直接冲突。术语易混，规范正文须写全名「GitHub Flow」并附出处，避免被误读为 Git Flow。

### D2 落点：并入 AGENTS-project.md §五，不新建独立规范文件

**选择**：`AGENTS-project.md` §五「通用开发规范」新增 5.3 小节。

**理由**：分支管理内容极简（约 5-8 行），独立文件导致：`AGENTS.md` §二 路由表新增一行、加载规则复杂化，与「极简」目标相悖。§五 本就是跨项目横切通用规范，语义吻合。

**备选**：独立 `AGENTS-branch.md`——否决（过度工程）。

### D3 分支命名：`feature/<kebab-case 动词短语>` 是生态硬需求

GitHub Flow 官方**不强制**分支前缀；但本生态中 `and-stale-cleanup` 按 `refs/heads/feature/*` 前缀判定清理范围——前缀是既有 skill 契约的硬依赖，规范将其成文以驱动 `and-worktree-manage` 的候选名生成。分支内命名沿用 `references/branch-naming.md` 既有雏形（kebab-case、动词短语、≤5 词）。

### D4 发布语义：tag `v<主>.<次>.<补>`，事件驱动，只向前修复

- **semver 格式进规范**，具体发布阈值（多久发一版）属项目级约定，不进规范正文（可迭代默认值原则，见 AGENTS.md §六.5）
- **事件驱动**：master 测试通过即可打 tag，由人工/CI 执行——不进 skill 收尾链
- **只向前修复**：不维护旧版本线，修复同样走 `feature/*` → master → 新 tag

### D5 合并与恢复：--no-ff + 快速恢复

- `--no-ff` 保留合并提交：master 历史呈「一 feature 一 merge 节点」，可整体回滚、可读性好，适合多人集成分支
- master 测试失败**快速恢复**（就地修或 revert）：保持「master 时刻可部署」的 GitHub Flow 精神

### D6 规范边界：写规则不写实现

规范正文**不点名 skill**（如 and-stale-cleanup）——规范描述「feature 短命、合并即回收」的规则，回收的实现载体（skill）由 skill 契约自述。避免规范与实现细节耦合。

## Risks / Trade-offs

- **测试窗口**：标准 GitHub Flow 强调合并前 CI 验证、main 永远绿；本流程为「合并后 master 测试、通过才打 tag」，master 存在「已合入未验证」窗口 → 缓解：规范保留「feature 分支合并前自身测试通过」为隐式前置（AGENTS-project.md §六.1 TDD 已要求实现任务完成即跑测试），窗口压到最小
- **GitHub Flow 与 Git Flow 名称混淆** → 规范正文写全名 + 附官方出处；design 记录排除理由（本文件 D1）
- **--no-ff 与「线性历史」偏好冲突** → 集成分支场景合并提交的可读性/可回滚价值更高，且 GitHub 默认即为 merge commit
- **规范过简导致歧义** → 极简内容均有模型出处（GitHub Flow Guide）兜底，歧义指向出处而非扩展规范

## Migration Plan

纯文档变更：新增小节 + 更新一处引用指针，无部署、无回滚步骤。落地后验证：`and-worktree-manage` 运行时经 `references/branch-naming.md` 能定位 `AGENTS-project.md` §5.3 抽取命名规则。

## Open Questions

无。发布阈值（事件驱动频率）属项目级约定，项目自行声明即可，不影响本 change 的规范正文与任务拆分。
