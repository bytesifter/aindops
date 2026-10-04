# @andops/cli — AndOps 自举安装器

AndOps（AI Native for DevOps）的安装器：一键把团队规范入口（AGENTS.md 指针）、and-* skill 命令、and-* skills 副本部署到目标项目的 `.opencode/`，随项目 git 走，团队 clone 即得完整能力（对齐 openspec 模式）。

## 安装

```bash
# 开发模式（本地源码，全局可用 "and" 命令）
cd <AndOps 仓库>/cli
npm link

# 发布后（npm registry）
npm install -g @andops/cli

# 或从本地 tarball
npm pack && npm install -g ./andops-cli-*.tgz
```

## 使用（在目标项目内执行）

```bash
cd <你的项目>
and init --repo D:/code/andops
# 或设环境变量后省略 --repo
export ANDOPS_REPO=D:/code/andops
and init
```

`and init` 在**当前目录**（目标项目）执行，做三件事：

1. **生成 AGENTS.md 指针**：读 `cli/templates/AGENTS.md.template`，替换 `{{PROJECT_NAME}}`（当前目录名）与 `{{ANDOPS_REPO}}`（AndOps 仓库路径），生成项目的 `AGENTS.md`——一行指针指向 AndOps 规范体系
2. **部署 command**：按 AndOps 仓库 `skills/` 目录下的 and-* skill 生成 `and-*.md` 到目标项目 `.opencode/commands/`（`/and-<skill>` 触发），description 取自各 `SKILL.md` frontmatter
3. **拷贝 skills**：把 AndOps 仓库 `skills/` 下全部 `and-*` skill 与 `_shared/` 拷贝到目标项目 `.opencode/skills/`（副本，随 git 走）

```bash
# 更新到最新
and update          # 同步到源的最新状态：刷新 AGENTS.md 指针（经确认）/ command / skills 副本，
                    # 并清理目标侧已退役的 and-* 命令与 skill（经确认）
```

## 注意

- **目标已有 AGENTS.md → init 中断**：`and init` 不会自动覆盖项目已有 AGENTS.md，报错提示人工先处理（防止覆盖项目自定义规范声明）；`and update` 则会经确认后刷新覆盖
- **源仓库场景**：在 AndOps 源仓库内执行 `and init`/`and update` 会**跳过 AGENTS.md**（源仓库已有权威路由表，不生成指向自己的指针），但 command/skills 照常部署到源仓库 `.opencode/`——源仓库自身也需要 and-* 的 `/` 入口
- **`--repo` 来源**：`--repo <path>` 优先；缺省读环境变量 `ANDOPS_REPO`；两者皆缺报错（无硬编码默认路径）
- **写操作确认门禁**：无 `--yes` 时，AGENTS.md 生成/刷新、skills 拷贝与 update 反向清理前会请求确认；脚本/CI 场景加 `--yes` 跳过
- **`and-` 命名空间保留**：`and-` 前缀为 AndOps 保留命名空间，`and update` 只管理该前缀（覆盖/清理），项目内自定义 skill/command 请勿使用 `and-` 前缀，避免被反向清理误删
- **存量全局配置**：本版本起 CLI 不再写入 opencode 全局配置（`~/.config/opencode/commands/` 与全局 `skills` 数组）。历史版本残留的全局 `and-*.md` 命令与全局 `skills` 数组不影响新机制（项目级 `.opencode/` 优先），可按需手动清理
- **单 worktree 边界**：只部署当前目录，不跨项目
- **多 agent 扩展**：`--target opencode`（默认），未来支持 Claude Code / Codex 等

## 模板自定义

AGENTS.md 指针由 `cli/templates/AGENTS.md.template` 渲染，占位符：

| 占位符 | 替换为 |
|--------|--------|
| `{{PROJECT_NAME}}` | 目标项目目录名 |
| `{{ANDOPS_REPO}}` | AndOps 仓库路径（`--repo`） |

修改模板后执行 `and update` 重新生成。
