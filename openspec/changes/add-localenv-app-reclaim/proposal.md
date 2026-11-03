# Proposal

## Why

本文档把「本地 agent 开发环境」里**唯一还没被任何机制覆盖的那类对象**补齐：应用状态。

现有 `and-localenv-govern`（本 change 的前置，见 `rename-host-govern-to-localenv`）机制闭集是 `age-sweep` / `file-sweep` / `official-cmd` / `admin-gated` / `special`——**五个全部作用于路径**。而 agent 工具占用的大头不在文件系统里，在应用自己的持久状态里。本机实测：

| 观测项 | 数值 | 说明 |
|---|---:|---|
| `project` 行 | 148（15 活跃 / 133 已归档） | 上一轮手工归档 14 条后仍有 133 条归档行 |
| `session_v2` 行 | 1188（403 已归档） | 其中 **449 条**所属 project 已归档、自身未归档 |
| `worktree` 注册行 | 65 | 按 `(project_id, 归一化目录)` 有 **9 组**斜杠方向重复，去重后 **56 行**；全局仅 54 个不同目录，因为另有 2 个目录被两个 project 共享（跨 project 不能合并） |

最后一行是硬证据：**注册表已经被写脏了，而且没有任何能力会去对账**。同时文件侧也有一批「年龄门看起来能删、实际不能删」的目标——`.cache/opencode` 里躺着正在运行的 `opencode-service-*.exe`，整树年龄门会连运行中的二进制一起删掉。

`and-env-tidy` 不接这块：它的入口是 master worktree、锚定**当前** projectID，跨项目不处理。`and-machine-manage` 也不接：它管远程测试机。这块在能力地图上是空的。

## What Changes

- **新增 `app` 域**（第五个域）与 **`app-reclaim` 机制**（第六个机制）：域闭集 `user` / `pkg` / `system` / `special` → 加 `app`；机制闭集 5 → 6。`app` 域 [禁止] 使用其他机制，`app-reclaim` [禁止] 用于其他域。
- **app 行去重键改为 `(target, param)`**：同一应用有多个可回收动作，沿用「一 target 一行」会把 `opencode` 的动作挤成一行。其他域维持 target 去重不变。
- **新增适配器契约** `scripts/app/<tool>.ps1`：只读候选勘探与执行分离、动作自注册、每个可逆动作产出回滚脚本。
- **首个适配器 `opencode`**，五个动作：
  - `dedupe-worktree-registry`——归一化 `worktree.directory` 的斜杠方向重复（实测 9 组，65 行 → 56 行）
  - `drop-empty-worktrees`——注册表内目录存在但无 `.git` 的空壳，删目录 + 删注册行
  - `archive-projects`——无活跃引用的 project 行置 `time_archived`（**只归档，绝不删行**）
  - `reclaim-orphan-sessions`——「project 已归档、session 未归档」的记录（实测 449 条），默认只报告
  - `prune-db-backups`——`opencode.db*.bak-*` 全量回收（排除当前库与当前 WAL，无保留份数参数）
- **[必须] 每个可逆动作产出回滚脚本**：写入 `dev-notes/host/<hostname>/rollback/<ts>-<tool>-<action>.sql`，报告里给出路径。文件删除做不到可逆，记录变更做得到——所以记录变更的风险档不因「可逆」而降，反而因「容易随手做」而必须强制留逆操作。
- **修命令面模板**：`cli/templates/command.md` 硬编码的「只处理当前 worktree / 当前项目，不跨项目操作」对所有 skill 都错（`and-machine-manage` 管远程机器也一样错），且与本 change 的跨项目语义直接冲突。改为不写作用域，由各 `SKILL.md` 自己定义边界。
- **补家目录可再生占用的 catalog 行**：`Downloads/Temp`、`.bun/install/cache`、`.cache/torch`、`pnpm-cache`、`pypoetry`、`.cache/opencode/{node_modules,packages}`（目标下沉到可再生子目录，见下）。`Downloads/cache/Temp` 不写——它与既有 `%TEMP%` 行展开后是同一目标。
- **建议箱闭环**：`suggestions.json` 的 `unknown-large` 目前只有「观测」状态，没有「转正 / 驳回」出口；本 change 让裁决结果可写回（转 catalog 行或标 `dismissed`），否则同一批大户会永远挂在建议箱里。

## Capabilities

### New Capabilities

（无。`app` 域与 `app-reclaim` 是 `and-localenv-govern` 的能力扩展，行为契约随包维护在该 skill 的 `SKILL.md` + `references/cleanup-standards.md`，按 §六.9 不进 `openspec/specs/`。`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无。同上：能力契约的权威面是 skill 包，不是 `openspec/specs/`。）

## Impact

- **skill 包**：新增 `scripts/lib/app.ps1`（分派 + 去重键 + 校验扩展）、`scripts/app/opencode.ps1`（首个适配器）；`scripts/lib/catalog.ps1`（域/机制闭集、`(target, param)` 去重、app 行校验）；`scripts/lib/clean.ps1`（机制分派）；`scripts/lib/report.ps1`（rollback 路径入产物、建议箱裁决状态）；`references/cleanup-standards.md`（§2.1 机制表、§2.2 校验规则、适配器契约、回滚要求、活跃引用保护）。
- **catalog**：`locations/win.clean.tsv` 新增 app 行 5 条 + 路径行 6 条。
- **CLI**：`cli/templates/command.md` 删除作用域硬编码；全部 skill 的命令面随之再生。
- **测试**：`tests/catalog.test.ps1`（app 行校验矩阵）、新增 `tests/app.test.ps1`（适配器契约 + 回滚脚本产出）、`tests/clean.test.ps1`（机制分派）、`tests/artifacts.test.ps1`（回滚路径与建议箱状态）、`tests/docs-consistency.test.ps1`（标准正文同步）。
- **只读依赖**：`opencode.db` 以 `-readonly` 打开；`[禁止]` 在服务运行期间停服务（上一轮实证停服务窗口需求为零）。
- **下游**：无——该 skill `distribute: false`，目标项目拿不到。
- **顺序**：本 change 在 `rename-host-govern-to-localenv` 之后合入（两者改同一批文件，先改名后扩展）。
