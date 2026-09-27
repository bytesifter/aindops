# @andops/cli — AndOps 自举安装器

AndOps（AI Native for DevOps）的安装器：一键把团队规范入口（AGENTS.md 指针）、and-* skill 命令、skills 源配置部署到目标项目。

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
and install --repo D:/code/myagents.md
# 或设环境变量后省略 --repo
export ANDOPS_REPO=D:/code/myagents.md
and install
```

`and install` 在**当前目录**（目标项目）执行，做三件事：

1. **生成 AGENTS.md 指针**：读 `cli/templates/AGENTS.md.template`，替换 `{{PROJECT_NAME}}`（当前目录名）与 `{{ANDOPS_REPO}}`（AndOps 仓库路径），生成项目的 `AGENTS.md`——一行指针指向 AndOps 规范体系
2. **部署 command**：为每个已注册 skill 生成 `and-*.md` 到 opencode 全局 commands 目录（`/and-<skill>` 触发）
3. **配置 skills 数组**：确保 opencode 全局配置的 `skills` 指向 AndOps 仓库 `skills/`

```bash
# 更新到最新
and update          # 重跑部署，刷新 AGENTS.md 指针 / command / skills 配置
```

## 注意

- **目标已有 AGENTS.md → 中断**：CLI 不会自动覆盖项目已有 AGENTS.md，报错提示人工先处理（防止覆盖项目自定义规范声明）
- **源仓库防护**：在 AndOps 源仓库内执行 `and install` 会报错"这是 AndOps 源仓库，无需 install"——源仓库不需要指向自己的指针；请到目标项目目录执行
- **`--repo` 来源**：`--repo <path>` 优先；缺省读环境变量 `ANDOPS_REPO`；两者皆缺报错（无硬编码默认路径）
- **写操作确认门禁**：无 `--yes` 时，AGENTS.md 生成与 skills 配置改写前会请求确认；脚本/CI 场景加 `--yes` 跳过
- **配置写后校验**：skills 配置写入后会验证合法性，损坏则回滚备份
- **单 worktree 边界**：只部署当前目录，不跨项目
- **多 agent 扩展**：`--target opencode`（默认），未来支持 Claude Code / Codex 等

## 模板自定义

AGENTS.md 指针由 `cli/templates/AGENTS.md.template` 渲染，占位符：

| 占位符 | 替换为 |
|--------|--------|
| `{{PROJECT_NAME}}` | 目标项目目录名 |
| `{{ANDOPS_REPO}}` | AndOps 仓库路径（`--repo`） |

修改模板后执行 `and update` 重新生成。
