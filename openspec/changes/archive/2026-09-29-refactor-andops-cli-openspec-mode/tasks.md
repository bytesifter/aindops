# Tasks

## 1. registry 与 skills 目录对齐

- [x] 1.1 核对 `skills/` 目录下全部 `and-*` skill（当前 8 个：design-system-audit / implementation-audit / norm-audit / openspec-upstream-audit / validate-article / worktree-analyze / worktree-cleanup / worktree-solidify），用 `Get-ChildItem skills -Directory | Where-Object Name -match '^and-'` 确认清单，与 `cli/src/registry.ts` 的 `SKILLS` 数组逐项对照，记录差异
- [x] 1.2 将 `cli/src/registry.ts` 的 `SKILLS` 数组补全为与 `skills/` 目录一致的 8 个 skill（每个含 `id` 与中文 `description`），验证 `registry.ts` 数组长度等于目录 `and-*` 数量

## 2. 部署逻辑改造（opencode.ts）

- [x] 2.1 在 `cli/src/opencode.ts` 将 `deployCommands` 的写入目录从全局 `opencodeCommandsDir()` 改为 `目标/.opencode/commands/`，验证生成的 `and-<skill>.md` 落在目标项目 `.opencode/commands/` 且内容含描述与"加载对应 skill 执行"指令
- [x] 2.2 新增 `copySkills(opts)`：拷贝 `repoRoot/skills/` 下全部 `and-*` 目录与 `_shared/` 到 `目标/.opencode/skills/`（副本非符号链接），验证拷贝后目标 `.opencode/skills/` 目录数与源 `and-*` 目录数一致且 `_shared/` 存在
- [x] 2.3 在 `copyAgentsMd` 增加源仓库检测：`targetDir == repoRoot` 时返回"源仓库跳过 AGENTS.md"并跳过生成（不 throw、不覆盖），验证在源仓库目录执行 init 时 AGENTS.md 未被生成/覆盖且其余步骤继续
- [x] 2.4 删除 `opencodeConfigDir`/`opencodeCommandsDir`/`opencodeConfigFile`/`isValidJsonc`/`writeConfigSafely`/`configureSkills` 及 `homedir` 相关导入，验证 `deploy()` 不再引用任何全局配置路径，且 `npm run build`（tsc）无类型错误
- [x] 2.5 在 `deploy()` 中接入 `copySkills` 并调整结果输出，验证 init/update 报告含 AGENTS.md、command、skills 三项各自状态

## 3. 命令分发与源仓库防护（index.ts）

- [x] 3.1 `and install` 改名 `and init`：更新 `index.ts` 的 `usage()` 与命令分发（`case "install"` → `case "init"`），验证 `and init --repo <path>` 可执行、`and install` 不再可用
- [x] 3.2 删除 `runDeploy` 中的 `assertNotSourceRepo` 整体调用，验证源仓库目录下 `and init`/`and update` 不再整体报错"这是 AndOps 源仓库"
- [x] 3.3 保留 `assertValidRepo`/`assertValidTarget` 与 `ANDOPS_REPO` 环境变量逻辑不变，验证 `--repo` 缺省读环境变量、两者皆缺时报错要求提供

## 4. 构建与文档

- [x] 4.1 执行 `npm run build`（或仓库约定构建命令）重新生成 `cli/dist/*`，验证 `dist/index.js` 含 `init` 分支、`dist/opencode.js` 含 `copySkills` 且不含全局配置函数
- [x] 4.2 更新 `cli/README.md`：命令名 `and init`、部署目标改为项目 `.opencode/`、源仓库场景"跳过 AGENTS.md 但 command/skills 照常"、存量全局配置清理提示，验证 README 中的命令示例按文档执行成功
- [x] 4.3 在真实目标项目（含源仓库场景）端到端验证：init 全新项目生成 AGENTS.md 指针 + `.opencode/commands/and-*.md` + `.opencode/skills/` 副本；update 刷新副本；源仓库场景跳过 AGENTS.md 且 command/skills 照常；验证 `openspec validate --changes --strict` 通过

## 5. spec 归档同步

- [x] 5.1 归档本 change 后同步 `openspec/specs/andops-cli/spec.md` 主 spec：命令改名、部署目录、源仓库语义、移除 skills 数组配置与写后验证两个 Requirement，验证 `openspec list --specs` 中 andops-cli 的 requirement 数符合预期（10 个中删 2 个，6 个改写，计为新增/移除后的最终数）
