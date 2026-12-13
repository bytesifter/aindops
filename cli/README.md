# @aindops/cli — AINDops 自举安装器

AINDops 的安装器：把团队规范入口（AGENTS.md 指针）、aind-* skill 命令、aind-* skills 副本部署到目标项目的**宿主目录**（`opencode` 宿主 → `.opencode/`；`dsh` 宿主 → `.dsh/`，无命令面），随项目 git 走，团队 clone 即得完整能力（对齐 openspec 模式）。

同时维护一份**用户级安装登记表**，让 `aind update --all` 能反复更新全部已安装项目，而不做目录扫描或自动采纳。

## 安装

环境要求：Node.js ≥ 22（由 `package.json` 的 `engines` 声明）。

```bash
# 开发模式（本地源码，全局可用 "and" 命令）
cd <AINDops 仓库>/cli
npm link

# 发布后（npm registry）
npm install -g @aindops/cli

# 或从本地 tarball
npm pack && npm install -g ./aindops-cli-*.tgz
```

> **源码与全局命令解耦**：全局 `aind` 是**构建产物**（`cli/dist/`）。改了 `cli/src/` 后 [必须] 重新构建并重装（`npm run build && npm link` 或 `npm i -g`）才生效；`--repo <路径>` 只提供**内容**（skills / norms / AGENTS 指针），不替换 CLI 逻辑。

## 快速开始

```bash
cd <你的项目>
aind init --repo D:/code/aindops
# 或设环境变量后省略 --repo
export AINDOPS_REPO=D:/code/aindops
aind init

# 之后反复更新
aind update --yes

# 查看登记与安装状态
aind list

# 批量更新全部登记项目（先计划，再一次确认）
aind update --all --dry-run
aind update --all
```

## 命令表

| 命令 | 作用 |
|------|------|
| `aind init` | 在**当前目录**首次安装：AGENTS.md 指针（已有则严格中断）、command、skills、声明面、机器配置面、部署清单，并登记到安装登记表 |
| `aind update` | 更新**当前目录**的已安装项目；自动登记“已安装但未登记”的存量项目。**只更新已存在的宿主声明面**（`.opencode` / `.dsh` 中含 `aindops.yaml` 者）；清单里已卸宿主只告警跳过、不重建（`--prune-targets` 可收敛） |
| `aind update --all` | 遍历安装登记表，先为全部登记项出计划，再一次确认后逐个更新，并清理失效登记项 |
| `aind list` | 只读列出登记表结构版本、全局源、登记项与安装状态 |
| `aind forget <path>...` | 只从登记表移除索引；不删项目文件，不是排除态 |
| `aind upgrade` | 一次性迁移旧 `and` / `and-*` / `.andops*` 面到 `aind` / `aind-*` / `.aindops*`；下一版移除 |
| `aind --help` / `aind --version` | 帮助 / 版本 |

通用参数：

| 参数 | 适用 | 说明 |
|------|------|------|
| `--target <agent>` | init / update | 目标宿主，`opencode`（默认，有命令面）或 `dsh`（无命令面，技能名直接调用） |
| `--repo <path>` | init / update | AINDops 仓库根；优先于 `AINDOPS_REPO` |
| `--yes`, `-y` | init / update | 跳过交互确认 |
| `--no-register` | init / update | 本次不写登记表（不新增、不刷时间戳、不写全局源、不清理失效项） |
| `--force-agents` | update | 覆盖被判为 blocked 的 AGENTS.md |
| `--strict` | update | blocked / partial / unreachable / failed 时退出 1 |
| `--json` | update / list / forget | stdout 只输出一个 JSON 文档；进度与警告走 stderr |
| `--dry-run` | update | 只生成计划，零写入（不确认） |
| `--allow-dirty-source` | update | 源仓库 `skills/` 有未提交改动时仍允许 apply |
| `--solidify` | update | 固化档（默认开启，显式给出仅用于覆盖 `--no-solidify`）：主干检出上把升级前现场与升级产物固化为 `chore(aindops)` 提交（各一提交，可 revert） |
| `--no-solidify` | update | 关闭固化档：回到仅警告、不提交（目标项目未提交内容由用户自行处理） |
| `--push` | update | 固化提交后推送当前分支至其 upstream（默认不推；非主干检出即使给了也不推） |
| `--prune-targets` | update | 把部署清单 `targets` 收敛为现存声明面（去掉已卸载宿主；幂等；[禁止] 与 `--all` 连用） |
| `--all` | update | 更新安装登记表中的全部项目 |
| `--include-worktrees` | update --all | 把 linked worktree 纳入部署（默认跳过并移出登记表） |

> `aind update` 只作用于当前目录；全量更新必须显式使用 `aind update --all`，不提供目录扫描，也没有 `-g` / `--workspace`。
> `aind update all` 不是合法写法，会提示改用 `aind update --all`。

## `aind init` 做什么

在**当前目录**（目标项目）执行：

1. **生成 AGENTS.md 指针**：读 `cli/templates/AGENTS.md.template`，替换 `{{PROJECT_NAME}}`（当前目录名）与 `{{AINDOPS_REPO}}`（AINDops 仓库路径），生成项目 `AGENTS.md`
2. **部署 command**（仅 `opencode` 宿主，有命令面）：按 AINDops 仓库 `skills/` 下的可分发 aind-* skill 生成 `aind-*.md` 到 `<宿主装配面>/commands/`
3. **拷贝 skills**：把可分发 aind-* skill 与 `_shared/` 拷贝到 `<宿主装配面>/skills/`（副本，随 git 走；`dsh` 宿主止于本步）
4. **声明面 / 机器配置面**：缺 `aindops.yaml` 时按模板生成；缺 `.opencode/machines/` 时创建并补 `.gitkeep`
5. **部署清单**：写 `.opencode/.andops-manifest.json`，记录 faces、CLI 版本、schema 与 `agentsMdSha256`
6. **登记**：部署成功且目标满足“已安装”判据时，写入安装登记表（`--no-register` 除外）

已有 `AGENTS.md` 时 **init 严格中断**，不覆盖、不登记，提示人工先处理。

## `aind update` 与 `aind update --all`

单项目 `aind update`：

- **只更新已存在的宿主声明面**（`.opencode` / `.dsh` 中含 `aindops.yaml` 者）；清单中的已卸载宿主只告警跳过，不重建
- **安装宿主只走 `aind init`**：`update --target X` 在 X 面无声明时报错（[禁止] 借 update 安装/换宿主，那会产出双声明面）
- `--prune-targets` 把部署清单 `targets` 收敛为现存声明面（幂等；用于清理历史残留的已卸宿主）
- 目标未安装 → 报错退出 1（先 `aind init`）
- 已安装但未登记 → 更新并自动登记（除非 `--no-register`）
- 已登记 → 更新并刷新 `lastUpdatedAt` / `cliVersion`；保留 `registeredAt`
- 默认先出计划，再一次确认；`--yes` 跳过确认
- 单项失败不自动回滚已写入内容；登记失败退出 1
- **固化（solidify，默认开启）**：主干检出（`master` / `main`，闭集见 `cli/src/git.ts` 的 `MAIN_BRANCHES`）上的 update 自动固化目标项目 git 现场——
  1. 升级前有未提交内容（检查面 = `AGENTS.md` + 现存宿主装配面，`.opencode` / `.dsh` 动态探测）→ 先提交 `chore(aindops): pre-update <源短SHA>`（源 SHA 取不到以 `unknown` 占位并记警告）
  2. 升级后 apply 实际产生写入（updated / partial）→ 再提交 `chore(aindops): update <CLI版本>`
  3. 无现场则只提交后件；两个 commit 各自可 revert
- **固化范围 = 检出上全部未提交内容**（`git add -A` 语义：staged + unstaged + untracked，`.gitignore` 忽略件排除）：主干检出上的固化提交会包含该检出上全部未提交内容（含用户在途改动）——计划预告与警告文案明示此语义
- **非主干检出（含 detached HEAD）只警告不提交**：跳过两段固化，警告给手工提交指引；apply 照常，`--all` 汇总逐项报告「固化：跳过（非主干检出）」
- **默认不 push**；`--push` 显式开启：仅在主干检出且 post-commit 成功后推当前分支至其 upstream（无 upstream 记警告不推；push 失败记警告，不改 update status，不重试不回滚）
- **降级矩阵**：非 git 工作树 / git 不可用 → 警告并继续 apply；pre-commit 失败（hook 拒绝 / 身份未配 / 冲突）→ 该项目 blocked（不 apply），错误带手工提交指引，`--all` 单项隔离继续；post-commit 失败 → 警告（apply 已完成，产物在工作区）；`--no-solidify` → 全矩阵回退现状（仅警告、不提交）
- `--json` 输出逐项 `solidify` 字段（`mode` / `preMessage` / `postMessage` / `preCommitSha` / `postCommitSha` / `push`）；dry-run 中为预告形态（两个 SHA 为 null）

批量 `aind update --all`：

- 只遍历登记表，不扫描目录；空登记表直接退出 0
- 先为全部登记项出计划，再一次确认（含将清理项）；`--yes` 跳过确认
- 只 apply 可写项；单项 apply 失败隔离，后续继续
- **顺手清理**：`missing`（路径不存在且卷可达）、`not-installed`（路径存在但无部署面）与 **linked worktree** 在确认后从登记表批量移除（单次写）
- **保留**：`unreachable`（路径不存在且卷根不存在，如 `D:` 未挂载）、`blocked`（源无效 / 源脏）、`skipped`（`--no-register` 抑制清理时的 linked worktree）
- 状态：`updated` / `unchanged` / `partial` / `blocked` / `pruned` / `unreachable` / `missing` / `not-installed` / `skipped` / `failed`（`missing` / `not-installed` 仅在 `--no-register` 抑制清理时出现）
- `--strict` 命中 `blocked` / `partial` / `unreachable` / `failed` 退出 1；`pruned` 与 `skipped` 不算失败
- **BREAKING**：linked worktree 默认**不部署**（其 `.opencode/` 由 git 检出提供，外部部署会与分支状态竞争），并在确认后移出登记表；确需批量写入时显式传 `--include-worktrees`。`--skip-worktrees` 已退役，出现即报错
- `--repo` / `AINDOPS_REPO` 对本次批量一次性覆盖，不回写全局源

## `aind list` 与 `aind forget`

```bash
aind list
aind list --json

aind forget D:/code/old-project
aind forget D:/code/a D:/code/b --json
```

`aind list` 只读，报告登记表结构版本、全局源与逐项状态：

- `ok`：路径存在且满足已安装判据
- `missing`：登记路径不存在（卷可达）
- `not-installed`：路径存在但已不满足安装判据
- `unreachable`：路径所在卷根不存在（如 `D:` 未挂载）

v1 登记表按 v1 语义展示（含各项 `repoRoot`），**不会触发迁移**。

`aind forget` 只移除索引：

- 路径按规范化绝对路径精确匹配（Windows 大小写不敏感）
- 未匹配路径 no-op，不报错
- 不删除项目文件、`.opencode/`、manifest，也不写“排除态”
- 之后在项目内执行 `aind update` 会**自动重新登记**；若不想登记，用 `aind update --no-register`

## 安装登记表

默认位置：`~/.aindops/installs.json`；设置 `AINDOPS_HOME=<dir>` 可整体覆盖到 `<dir>/installs.json`。

**全局源（`source.repoRoot`）行为**：登记表全局源为空时，`aind init` / `aind update` 的自动登记用本次解析出的源（`--repo` 或 `AINDOPS_REPO`）种下全局源；非空时不覆盖。`aind init` 发现本次源与已有全局源不一致时继续部署并登记，但警告分歧及切换命令。linked worktree（`.git` 为文件）不作全局源：`aind init` 需要种子时直接报错退出（exit 1），`aind update` 继续更新但跳过源写入并提示改用稳定 checkout。`--no-register` 与 `--dry-run` 不写全局源。

```json
{
  "version": 2,
  "source": { "repoRoot": "D:/code/aindops" },
  "installs": [
    {
      "path": "D:/code/my-project",
      "registeredAt": "2026-10-18T08:00:00.000Z",
      "lastUpdatedAt": "2026-10-18T09:00:00.000Z",
      "cliVersion": "0.1.0"
    }
  ]
}
```

- **源只存一份**（`source.repoRoot`），登记项不再各存 `repoRoot`
- v1（逐条 `repoRoot`）仍可读：`aind list` 按 v1 展示且不迁移；任何写操作一律落 v2
- v1→v2 迁移：取数组顺序中第一条"有效且非 linked worktree"的 `repoRoot` 作为全局源；无则 `null`
- 登记表只做索引，不复制项目 `.opencode/.andops-manifest.json` 的部署面
- 目录尽力 `0700`、文件尽力 `0600`；写入走独占锁 + 同目录临时文件 `rename`，并发登记不丢项
- 文件缺失 = 空登记；不是合法 JSON、结构非法或 `version` 不受支持 → 报错停止，**不会静默重建**
- 登记表在用户目录，**不进项目 git**
- `AINDOPS_HOME` 只影响登记表位置，不改变项目侧部署位置

## 源仓库解析

登记表只维护**一个全局源**（`source.repoRoot`），登记项不再各存一份。

| 场景 | 优先级 |
|------|--------|
| `aind update`（单项目） | `--repo` > `AINDOPS_REPO` > 全局 `source.repoRoot` > 报错 |
| `aind init` | `--repo` > `AINDOPS_REPO` > 报错（不回退全局源） |
| `aind update --all` | `--repo` / `AINDOPS_REPO` 一次性覆盖；否则使用全局源 |

写入规则：

| 动作 | 何时写 | 结果 |
|------|--------|------|
| 种子 | `aind init`、`aind update` 的自动登记，且全局源为空 | 写入本次源（`--repo` 或 `AINDOPS_REPO` 均可） |
| 重钉 | 单项目显式 `aind update --repo <path>` | 覆盖全局源（影响全部登记项） |
| 不写 | `AINDOPS_REPO` 覆盖、`--all --repo`、`--no-register`、`--dry-run` | 保持原值 |

- `aind init` 已有全局源时**不覆盖**；本次源不同会警告，并提示用 `aind update --repo <本次源>` 切换
- 写入前校验：源必须是**主 checkout**；linked worktree 不会被写成全局源
  - `aind init` 需要种子而源是 worktree → 直接报错（`--no-register` 可只安装不登记）
  - `aind update --repo <worktree>` → 照常更新，但跳过写源并警告
- 换源后，各项目 `AGENTS.md` 指针里的源路径由下一次 `aind update` 刷新（blocked 的项目不会自动跟随）

## 多项目接入与日常更新

首次接入（N 个项目、一个稳定 checkout）：

```bash
export AINDOPS_REPO=D:/code/aindops
cd D:/code/myagent   && aind init --yes      # 第一次 init 种下全局源
cd D:/code/mynewapi  && aind init --yes      # 源已相同：静默
cd D:/code/legacy    && aind update --repo D:/code/aindops --yes   # 存量已装项目：更新并自动登记
aind list
aind update --all --dry-run
aind update --all
```

日常：

```bash
aind update --all                   # 计划 -> 确认 -> 清理失效项 -> 逐个更新
aind update --all --include-worktrees  # 显式纳入 linked worktree（默认跳过）
```

新增一个项目：源相同静默；源不同则保留原源并警告——切换全局源用 `aind update --repo <新源>`，一次性安装用 `--no-register`。

换源：`aind update --repo <新>` 重钉全局源；`--all --repo` / `AINDOPS_REPO` 只覆盖本轮。换源后各项目 `AGENTS.md` 指针在下一次 update 时刷新。

worktree：不能作为安装目标——`.opencode/` 由 git 检出提供，部署会覆盖分支状态。批量默认跳过并移出登记表；确需批量写入时用 `--include-worktrees`。worktree 内需要最新 `.opencode` 时，在主工作树更新后由 git 传递。

## 安全边界

- **脏源默认阻止**：`aind update` 检测源仓库 `skills/` 是否有未提交改动（`git status --porcelain -- skills`）；有则 blocked，`--allow-dirty-source` 放行
- **源仓库自身豁免**：目标就是源仓库时不做脏源阻止（避免无法更新自己）
- **git 不可用 / 非 git 工作树**：警告并继续（固化与 push 全部跳过）
- **目标项目脏**：主干检出（`master` / `main`）上固化为 `chore(aindops)` 提交（见 update 固化档，各一提交可 revert）；非主干检出仅警告不阻止，给手工提交指引；`--no-solidify` 全档回退为仅警告、不提交。**push 默认不执行**，仅显式 `--push` 且固化 post-commit 成功后推当前分支至 upstream
- **linked worktree 不是安装目标**：`aind init` / `aind update` 在 linked worktree 内直接报错退出 1、零写入；`aind update --all` 默认跳过并在确认后移出登记表（检测 `.git` 文件 → `gitdir:` → `commondir`）；仅 `--include-worktrees` 显式纳入
- **不触碰** `openspec-*` / `opsx-*`；固化 commit 仅经 update 固化档（`chore(aindops):` 前缀、可逐个 revert），默认不 push，`--push` 为命令行显式人授权、失败即停（不重试、不提供 `--force` 变体）
- **`aind-` 命名空间保留**：CLI 只管理 `.opencode/commands/aind-*.md` 与 `.opencode/skills/aind-*` / `_shared/`，其余内容不清理

## AGENTS.md 归属

模板首行带 `<!-- andops:pointer -->` 标记；部署清单顶层记录 `agentsMdSha256`。

update 的分类：

| 情况 | 动作 |
|------|------|
| AGENTS.md 不存在 | `create`（写入模板渲染结果） |
| 规范化后内容与模板等价 | `noop`（不写文件；缺哈希则补 manifest 哈希） |
| 含标记 + 哈希匹配 | `refresh` |
| 含标记但 manifest 无哈希 | `refresh`（旧版安装） |
| 旧版指针结构（去标题、去 AGENTS.md 指针行后仅剩旧模板两句正文） | `refresh` |
| 含标记但哈希不匹配 | `blocked`（用户改过，不覆盖） |
| 无标记且含自定义内容 | `blocked` |
| 目标即源仓库 | `skip`（manifest 哈希为 `null`） |

- `blocked` 不阻塞其他面；其他面有更新时整体报告 `partial`，否则 `blocked`
- `blocked` 时保留 manifest 原哈希
- `--force-agents` 仅 update 可用：把 `blocked` 转为 `refresh` 并写新哈希；`aind init --force-agents` 报错
- `aind init` 遇已有 AGENTS.md 仍严格中断，不做智能判断

内容规范化：去 BOM、CRLF/CR → LF、逐行去尾随空白、折叠尾部空行、保留一个结尾换行；因此仅换行符或尾随空白差异不会触发刷新或 blocked。

## 输出与退出码

- `--json`：stdout 只输出一个 JSON 文档，进度与警告走 stderr；`aind update --json` 非 `--dry-run` 时必须同时 `--yes`
- 致命错误在 `--json` 下也以 JSON 输出（`{"command": ..., "ok": false, "error": {"message": ...}}`）
- `--dry-run`：只 plan、不确认、不写项目 / 登记表，也不创建 `AINDOPS_HOME`
- `--strict`：单项目与批量都在 `blocked` / `partial`（批量另含 `unreachable` / `failed`）时退出 1；`pruned` 与 `skipped` 不算失败
- apply 失败或登记失败退出 1；空登记表 / 仅 `skipped` 退出 0

## 模板自定义

AGENTS.md 指针由 `cli/templates/AGENTS.md.template` 渲染，占位符：

| 占位符 | 替换为 |
|--------|--------|
| `{{PROJECT_NAME}}` | 目标项目目录名 |
| `{{AINDOPS_REPO}}` | AINDops 仓库路径（规范化绝对路径） |

修改模板后执行 `aind update` 重新生成。command 模板为 `cli/templates/command.md`，声明面模板为 `cli/templates/aindops.yaml.template`。

## 迁移存量项目（`D:\code` 示例）

迁移只操作项目侧 `.opencode/` 与用户级登记表；master/main 检出上 update 会把现场与升级产物固化为 `chore(aindops)` 提交（`--no-solidify` 可关），push 仅经显式 `--push`。

1. **构建当前 CLI**：在 AINDops 主 checkout 的 `cli/` 执行 `npm run build`（`bin/and.js` 加载 `dist/index.js`）
2. **核对清单**：
   ```bash
   aind list
   aind update --all --dry-run
   ```
3. **已安装项目逐个登记**（在项目内执行）：
   ```bash
   cd D:/code/myagent
   aind update --repo D:/code/aindops --yes
   ```
   对每个已安装项目重复；成功后自动登记。
4. **`py-example`**：其 `AGENTS.md` 指向已删除的 worktree。先人工处理 `AGENTS.md`（备份/删除），再：
   ```bash
   cd D:/code/py-example
   aind init --repo D:/code/aindops --yes
   ```
5. **`go-example`**：自定义 `AGENTS.md`，暂缓接入；如要接入，先人工确认是否保留自定义内容，再按 blocked / `--force-agents` 策略处理。
6. **`offline_models`**：无 AINDops 标记，排除，不登记。
7. **批量复核与执行**：
   ```bash
   aind update --all --dry-run
   aind update --all --yes
   ```

## 回滚

- **只移除登记**：`aind forget <path>`；项目文件保持不变
- **恢复某个项目的部署面**：用项目自己的 git 回退 `.opencode/` 与 `AGENTS.md`，再按需重新 `aind init` / `aind update`
- **回退 CLI 版本**：切回上一版代码，在 `cli/` 重新 `npm run build` / `npm link`。若上一版不认识 v2 登记表，先备份 `~/.aindops/installs.json`，再把 `source.repoRoot` 回填到各登记项的 `repoRoot`（或删除登记表后逐个 `aind update --repo <源>`）
- 如需重置登记表，先备份 `~/.aindops/installs.json`，再删除；CLI 下次写入会重新创建（损坏文件不会被自动重建）

## 注意

- **多宿主**：`--target opencode`（默认，命令面 + 技能副本）或 `dsh`（仅技能副本，无命令面）；部署清单为**单份**，落在声明面根（含 `aindops.yaml` 的宿主目录），以 `targets` 数组与逐宿主 `faces` 记录已装宿主
- **`aind update` 默认遍历全部已装宿主**（按 manifest 的 `targets`）；`--target` 显式只更一个
- **声明面根**（`.opencode/` 或 `.dsh/`，含 `aindops.yaml` 者）：`aindops.yaml` / `machines/` / `exec-env.local.env` / 部署清单一律落在其下；两者同时存在判「声明面分裂」（`aind-env-diagnose` 记红，CLI 取先存在者）
- **宿主信息权威分工**：装配面布局（`hostDir` / `skillsSubdir` / `commandsSubdir` / `machinesSubdir` / `manifestFile`）以 `cli/src/hosts.ts` 的 `HOST_PROFILES` 为唯一权威；声明面根候选目录（`dirs` / `marker`）以 `norms/agents-defaults.yaml` 的 `hosts` 段为唯一权威（读者 `declaration_root.py` / `declaration_root.sh`）。两处互指、不复述
- **存量全局配置**：CLI 不写 opencode 全局配置；历史全局 `aind-*.md` 与全局 `skills` 数组可按需手动清理
- **项目侧副本**：`.opencode/skills/` 是副本，随项目 git 走；更新由 `aind update` 负责

## 团队层规范：单源指针（不复制）

- **送达**：`core` / `flow` / `team` 均住 AINDops 仓，目标项目根 `AGENTS.md` 持指针；`aind init` 生成指针，`aind update` 刷新指针。`[禁止]` 把规范正文复制进项目（判据见 `../AGENTS.md` §二）。
- **项目层**：`aind init` 脚手架 `<项目>/norms/project/`（空目录 + 说明），`aind update` 不写其中内容；项目特例由项目维护（`norms/project/AGENTS-*.md`）。
- **存量迁移（3.x BREAKING）**：旧 `norms/business/`、`norms/defaults/` 副本由 `aind update` 一次性迁移——未改动副本删除、已改动副本移入 `norms/project/`（内容不改）、判不了即保留并记原因；`.andops-norms.json` 基线退役。迁移计划在 `--dry-run` 输出「规范副本」行，可预览。
- **参数**：`--force-norms` 已退役（接受但空操作，仅告警），保留仅为不破坏既有脚本。
- **模板源**：`cli/templates/norms/team/` 仅作存量迁移的「未改动」比对基线（旧内容），[禁止] 作为分发源回写项目。
