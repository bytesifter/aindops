# Design

## Context

现有 CLI（`cli/src/index.ts` + `cli/src/opencode.ts`）把三类能力耦合在 `and install/update` 里：AGENTS.md 指针写目标项目、command 写全局 `~/.config/opencode/commands/`、skills 写全局 `opencode.jsonc` 的 `skills` 数组；源仓库防护（`assertNotSourceRepo`）在 `deploy()` 前整体 throw。动机与现状见 proposal.md - Why。本次按 openspec 模式（`openspec init/update` 部署进项目 `.opencode/`、随 git 走）重构部署模型，spec 契约见 specs/andops-cli/spec.md。

关键现状约束：
- `cli/src/registry.ts` 的 `SKILLS` 数组是 command 清单（当前 3 个 worktree skill），与 `skills/` 目录下的 8 个 and-* skill 目录存在不一致（registry 只登记部分）。
- `cli/templates/command.md` 是 command 模板（`{{SKILL_ID}}`/`{{DESCRIPTION}}` 占位符），`cli/templates/AGENTS.md.template` 是 AGENTS.md 指针模板，两者沿用。
- opencode 自动发现项目级 `.opencode/skills/` 与 `.opencode/commands/`，无需任何全局配置（已由 opencode 文档与 AndOps 仓库自身 `.opencode/` 实证）。

## Goals / Non-Goals

**Goals:**
- 部署目标统一改为目标项目 `.opencode/`（command + skills 拷贝），随 git 走，团队 clone 即有完整能力
- 源仓库防护语义改为「仅跳过 AGENTS.md」，command/skills 照常部署
- 移除全部全局配置写入（全局 commands 目录、全局 `skills` 数组、写后验证回滚）
- skills 以拷贝副本部署，`and update` 幂等刷新

**Non-Goals:**
- 不清理存量全局配置（`~/.config/opencode/commands/and-*.md`、全局 `skills` 数组残留）——由用户按需手动清理，CLI 不再管理
- 不实现 `and env`（个人全局层）——本 change 只做项目级部署；个人层留待后续按需
- 不引入符号链接、不引入外部 `skills` CLI 依赖（vercel-labs）——拷贝副本自包含
- 不改变 skill 本体内容、不改 command 模板语义

## Decisions

### D1 部署目录：统一为目标项目 `.opencode/`

command 写入 `目标/.opencode/commands/and-<skill>.md`，skills 拷贝到 `目标/.opencode/skills/<skill>/` 与 `目标/.opencode/skills/_shared/`。

**理由**：与 openspec 模式一致（`git ls-files .opencode` 实证 openspec 的 opsx-* 命令与 openspec-* skill 都随 git 走）；opencode 自动发现项目级 `.opencode/`，无需全局配置；新成员 clone 项目即得能力。

**备选**：写全局（现状）——个人装一次全项目受益，但能力不随项目走、新成员缺失、源仓库防护误伤全局写。否决。

### D2 skills 拷贝副本（非符号链接）

把 AndOps 仓库 `skills/` 下的 and-* skill 目录与 `_shared/` 拷贝到目标项目 `.opencode/skills/`。

**理由**：项目自包含、跨平台无符号链接坑、git 可跟踪副本；`and update` 负责刷新副本与源一致。

**备选**：符号链接——永远最新但 Windows 跨盘/权限坑多且 git 不跟踪目标；`skills` 数组指向绝对路径——回到个人路径绑定。均否决。用户已确认「拷贝副本」。

**拷贝范围**：以 `skills/` 目录实际存在的 `and-*` 目录 + `_shared/` 为准（而非仅 registry 登记的 3 个），保证 8 个 skill 全部随项目走。command 生成仍以 registry `SKILLS` 数组为准（D3）。

### D3 registry 与 skills 目录的一致性治理

command 生成沿用 `cli/src/registry.ts` 的 `SKILLS` 数组（单一权威，已声明），skills 拷贝以 `skills/` 目录扫描为准（避免漏拷未登记的 skill）。

**风险**：registry 与目录可能漂移（当前 3 vs 8）。**缓解**：本 change 内把 registry 补全为与 `skills/` 目录一致的 8 个 skill（作为 tasks 之一），消除不一致；后续新 skill 入库时两者同步登记（沿用 registry 注释约定）。

**备选**：command 也改为扫描目录自动生成——与 registry「单一权威」设计冲突，且 command 描述需人工维护，不改。

### D4 源仓库防护改为「仅跳过 AGENTS.md」

删除 `runDeploy` 中 `assertNotSourceRepo` 的整体 throw；在 `copyAgentsMd` 内部检测 `targetDir == repoRoot`，命中则返回「源仓库跳过 AGENTS.md」并继续。

**理由**：源仓库自身也需要 and-* 的 `/` 入口（其 `.opencode/commands/` 目前只有 openspec 的 opsx-*，没有 and-*），在源仓库跑 `and init/update` 部署 command/skills 是补齐自身 slash 入口的正道；只有 AGENTS.md 指针在源仓库无意义（源仓库已有权威路由表）。spec 的「源仓库防护」Requirement 已改为该语义。

### D5 移除全局配置写入机制

删除 `opencodeConfigDir`/`opencodeCommandsDir`/`opencodeConfigFile`/`isValidJsonc`/`writeConfigSafely`/`configureSkills` 及对应写后验证回滚逻辑。

**理由**：部署目标改为项目 `.opencode/` 后不再触碰全局配置；这些机制（写后 JSON 验证回滚）只服务于全局 `skills` 数组写入，随其退役。

### D6 命令语义：`and install` → `and init`

`and install` 改名 `and init`（对齐 `openspec init`）；`and update` 保留。两者共用部署主流程，仅 AGENTS.md 的覆盖策略不同（init 已存在即中断该步，update 经确认后刷新）。

**理由**：与 openspec 命令命名对齐，语义一致；spec 的对应 Requirement 已改名。

## Risks / Trade-offs

- [registry 与 skills 目录漂移漏拷] → D3 补全 registry + 约定同步登记；skills 拷贝按目录扫描兜底，不依赖 registry 完整性
- [拷贝副本与源不同步] → `and update` 幂等刷新覆盖；与 openspec update 行为一致，属设计内取舍
- [存量全局配置残留造成双份能力] → 本 change 不清理；旧全局配置保留不影响新机制（项目级优先），README 提示用户按需清理
- [改名 install→init 破坏既有脚本] → 属预期 BREAKING（proposal 已标）；README 说明
- [源仓库跑 init 会覆盖其 .opencode/ 下已有 and-* 副本] → 与 update 语义一致，属期望行为；AGENTS.md 仍被保护不覆盖

## Migration Plan

1. apply：改 `cli/src/index.ts`（命令改名、删 assertNotSourceRepo、源仓库检测下沉）、`cli/src/opencode.ts`（部署目录改项目 `.opencode/`、新增 skills 拷贝、删全局配置逻辑）、`cli/src/registry.ts`（补全 8 个 skill）、`cli/dist/*` 重新构建、`cli/README.md` 更新
2. 验证：在目标项目（含源仓库场景）实测 init/update 的 AGENTS.md/command/skills 行为
3. 归档：同步 `openspec/specs/andops-cli/spec.md` 主 spec
4. 回滚：git revert 相关提交；存量全局配置不受影响

## Open Questions

无——拷贝范围（D2）、registry 治理（D3）、源仓库语义（D4）、存量清理边界（Non-Goals）均已确认。
