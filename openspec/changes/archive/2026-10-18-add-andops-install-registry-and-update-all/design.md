# Design

## Context

现状（动机见 `proposal.md`）：

- `cli/src/index.ts` 只有 `init` / `update` 两个目标命令，`targetDir` 固定取 `process.cwd()`；`parseArgs` 只取 `positional[0]`，额外位置参数被静默忽略（`and update all` 今天等价于更新当前目录）。
- `cli/src/opencode.ts` 的 `deploy()` 是单目标顺序引擎：AGENTS → command → skills → 声明面 → 机器面 → manifest → prune；`copyAgentsMd` 在 init 遇已有 AGENTS 时直接 throw，导致后续步骤不执行；update 对已有 AGENTS 采用“确认后盲覆盖”。
- `.opencode/.andops-manifest.json` 是项目侧部署事实（随 git）；当前只记录 faces / CLI 版本 / schema，没有记录 AGENTS 是否由 AndOps 写入。
- `cli/package.json` 的 `files` 只有 `bin` / `dist` / `templates`，npm 包不含根 `AGENTS.md` 与 `skills/`，因此任何“以后从登记项更新”的能力都必须记住源仓库根 `repoRoot`，不能从 CLI 包自身推导。
- `D:\code` 已有 7 个候选项目，状态不一：`myagent` / `mynewapi` 内容落后；`opencode-plan-mate` / `ops-tools` 仍是旧命名且工作区有未提交改动；`py-example` 无 and-* 产物且 AGENTS 指向已删 worktree；`go-example` 使用自定义 AGENTS；`andops` 源仓库正常；`offline_models` 无 AndOps 标记。
- 约束：规范要求 init 对已有 AGENTS 严格中断（`openspec/specs/andops-cli/spec.md`「AGENTS.md 规范入口拷贝」）；CLI 不执行 git commit/push，不触碰 `openspec-*` / `opsx-*`；登记表不能进入项目 git；语言按 `./norms/AGENTS-language.md` 使用简体中文。

需求见 `specs/andops-cli/spec.md` 的 ADDED / MODIFIED requirements；本文只记录实现取向与取舍。

## Goals / Non-Goals

**Goals:**

- 用显式用户级登记表替代目录扫描，让“哪些项目归 AndOps 管”成为可审计事实。
- 保持 `and update` 的单项目原语，新增 `and update --all` 批量编排；两者共享 plan/apply 引擎。
- 用“计划 → 一次确认 → 执行”消除批量更新的半途状态与逐项提示噪音。
- 用 AGENTS 标记 + 哈希 + legacy 结构判定保护用户自定义 AGENTS，避免盲覆盖。
- 让 `--dry-run` / `--json` / `--strict` 可用于自动化，且 dry-run 真正零写入。
- 为存量 `D:\code` 项目提供可执行、可回滚的迁移路径。

**Non-Goals:**

- 不做目录扫描、自动采纳、智能 init 或 AGENTS 合并。
- 不引入 `disabled` / 排除态；不替代 `and-machine-manage` 的机器注册表语义。
- 不实现 `and` 自更新、全局安装、git commit/push、发布/回滚编排。
- 不改变 skill 分发语义、opencode command 模板语义或项目声明面键契约。
- 不追求批量并行；首版顺序执行，失败隔离。
- 不在本 change 中实际改写 `D:\code` 下的项目（迁移在合并后按本文步骤执行）。

## Decisions

### D1 · 用户级登记表，而非目录扫描

**选择**：`~/.andops/installs.json`（`ANDOPS_HOME` 覆盖目录），schema：

```json
{
  "version": 1,
  "installs": [
    {
      "path": "D:/code/myagent",
      "repoRoot": "D:/code/andops",
      "registeredAt": "2026-10-18T00:00:00.000Z",
      "lastUpdatedAt": "2026-10-18T00:00:00.000Z",
      "cliVersion": "0.1.0"
    }
  ]
}
```

写入规则：

- 路径规范化：存在则 `realpath`，否则 `path.resolve`；统一 `/` 分隔；Windows 比较时大小写不敏感。登记项按规范化路径去重，重复项保留 `lastUpdatedAt` 较新者并警告。
- 目录 `0700`、文件 `0600`（Windows 尽力而为）；目录创建失败即报错。
- 原子写：同目录临时文件 → 写盘 → `rename` 覆盖；写操作在 `installs.lock` 的独占锁内完成（`wx` 创建，记录 pid/时间，10 分钟视为 stale，最多等待 5 秒）。读操作不加锁，依赖 rename 的整体性。
- 文件缺失 = 空登记；非法 JSON / `version` 不支持 / `installs` 非数组 / 条目字段非法 = 报错并停止，**不静默重建**。
- 未知字段读时忽略，写时写规范形状；不复制项目 manifest 的 faces——登记表只做索引，项目部署事实仍以 `.opencode/.andops-manifest.json` 为准。
- 登记表只存在用户目录，不写入项目 git；团队 clone 各自登记本机路径。

**替代**：`--workspace D:\code` 扫描（无法表达“已安装”边界，会误伤 `offline_models`、嵌套项目与临时目录）；项目内 `.andops/installs.json`（随 git 走会把本机路径带给团队）；只存 manifest 不存源（npm 包不含 `skills/`，无法解析源）。

### D2 · 命令面：单项目原语 + `--all` 批量

| 命令 | 目标 | 登记行为 |
|------|------|----------|
| `and init` | 当前目录，首次安装 | 成功后登记（`--no-register` 跳过） |
| `and update` | 当前目录，仅已安装 | 成功/部分成功后自动登记或刷新时间戳 |
| `and update --all` | 登记表全部条目 | 只刷新已登记条目，不新增 |
| `and list` | 登记表（只读） | 无 |
| `and forget <path>...` | 登记表 | 只移除索引，不删项目文件 |

**选择**：`--all` 作为 `update` 的 flag，不新增 `update all` 子命令。参考 `pipx upgrade-all`、`gh extension upgrade --all`、`asdf plugin update --all` 的“已有单项目命令 + 全量 flag”形态；`brew upgrade` / `rustup update` 的“默认全量”不适用，因为 `and` 的默认语义必须是当前项目，不能因为用户少打一个 flag 就更新全机。`and update all` 必须报错提示 `--all`，不能像今天一样静默忽略 `all`。不新增 `-g`（易被读成全局安装/自更新），不新增 `--workspace` 扫描。

**worktree**：登记表是显式清单，`--all` 默认包含登记表中的 worktree；`--skip-worktrees` 跳过 linked worktree。检测用纯 fs：目标 `.git` 为文件 → 读 `gitdir:` → 解析相对路径 → 该 gitdir 下存在 `commondir` 即 linked worktree；submodule 通常无 `commondir`，不跳过；检测失败按非 worktree 处理并警告。不调用 git，避免新增运行时依赖。

**替代**：`update all` 子命令（与名为 `all` 的项目路径冲突；parser 需额外歧义处理）；目录扫描（见 D1）；默认全量（误伤面太大）。

### D3 · 已安装判定与登记生命周期

**已安装判据**（任一）：`.opencode/.andops-manifest.json`、`.opencode/commands/and-*.md`、`.opencode/skills/and-*/`。只看直接子项；`_shared/`、`andops.yaml`、`AGENTS.md` 单独存在都不算安装。

四状态：

| 状态 | `and update` | `and update --all` |
|------|--------------|--------------------|
| 未装未登记 | 报错要求 `and init` | 不遍历 |
| 未装已登记 | 报错 / not-installed | 报 not-installed |
| 已装未登记 | 更新 + 自动登记 | 不遍历（需先在项目内 update 引导登记） |
| 已装已登记 | 更新 + 刷新时间戳 | 更新 + 刷新时间戳 |

- `and init` 成功后，若 `isInstalled(target)` 为真则登记；若用户在确认中拒绝了全部写入导致未安装，则不登记。init 不读登记项作为源（见 D4）；非 `--no-register` 时在部署前预检登记表可读/可写，避免“部署完成但登记失败”。
- `and init` 遇已安装项目：打印“已安装，建议 and update”警告后继续首次安装流程；已有 AGENTS.md 仍按原规则 throw 中断，不登记。
- `and update` 对已装未登记项目：更新成功后 `upsert`，写 `registeredAt` 与 `lastUpdatedAt`；已登记项目保留 `registeredAt`，刷新 `lastUpdatedAt` / `cliVersion`。失败或用户拒绝确认时不动登记表。
- `forget` 不是排除态：只移除索引；之后 `and update` 会重新登记，除非 `--no-register`。不引入 `disabled`，避免“索引移除”与“排除”两套语义。
- `--no-register`：不新增、不更新时间戳、不回写 `repoRoot`；单项目仍可读登记表解析源，读失败按未登记处理（源必须由 `--repo` / `ANDOPS_REPO` 提供）；`--all --no-register` 仍读登记表枚举，读失败报错。

**替代**：用 `disabled` 表达临时排除（需要第二套状态与批量过滤）；用项目目录标记文件表达登记（登记是用户级事实，不应随项目 git 走）；自动采纳已安装项目（仍然需要扫描，且无法区分“临时 clone”与“长期维护”）。

### D4 · 源解析与重钉

`and update` 的源优先级：`--repo` > `ANDOPS_REPO` > 登记项 `repoRoot` > 报错。`and init` 只接受 `--repo` / `ANDOPS_REPO`，不回退登记项（首次安装不借别的项目源）。不跨登记项借源，不解析 AGENTS.md 指针猜源。

- `--all --repo` / `ANDOPS_REPO` 覆盖：本轮所有条目使用同一源，**不回写**任何 `repoRoot`；用于一次性迁移到新 checkout。
- 单项目显式 `--repo` 成功更新（updated / unchanged / partial）后重钉 `repoRoot`；`ANDOPS_REPO` 覆盖不重钉（下次仍需显式设置，避免环境变量意外改登记）。
- `--no-register` 与 `--dry-run` 不重钉。
- 登记项 `repoRoot` 缺失/无效（不含 `cli/templates/AGENTS.md.template`）时：`list` 给警告；`update --all` 标 blocked；单项目报错。`--repo` 可修复单个项目。

**理由**：显式优先级可预测、可测试；重钉只在用户显式给单项目 `--repo` 时发生，避免批量覆盖悄悄改掉所有登记项的源。**替代**：从 AGENTS.md 指针解析源（指针可能被用户改、可能指向旧 worktree、不是权威源）；所有条目共用一个全局源（不同项目可能来自不同 checkout/版本）。

### D5 · plan / apply 分离与一次性确认

**选择**：`update` 先构建只读 `ProjectPlan`，再由 `apply` 消费：

- `agents`：create / refresh / noop / blocked / skip（源仓库）。
- `commands`：期望 skill 清单、将新增/覆盖的文件、将清理的旧 command。
- `skills`：期望 skill 与 `_shared`、将覆盖的文件、将清理的旧文件/目录。
- `declaration`：缺失则 scaffold；存在则只做键校验。
- `machines`：缺失则创建；空面补 `.gitkeep`。
- `manifest`：序列化后与现有内容比较，相同则不写。
- `prune`：待删项清单。
- `warnings` / `blockers`：源无效、源脏、AGENTS blocked、目标不可写等。

`apply` 只执行 plan 中的写动作；写前重新校验 AGENTS 当前哈希（若 plan 后被用户改过则降级为 blocked），prune 重新读取目标侧后再删（避免删除 plan 后用户新建的文件）。命令/skill 覆盖按源清单执行，天然幂等。

确认模型：

- `and init`：保持现有逐步骤确认（首次安装语义不变）。
- 单项目 `and update`：plan 完成后一次确认，确认后 apply；`--yes` 跳过；`--dry-run` 只出 plan、不确认。
- `and update --all`：全部计划完成后一次确认，覆盖本轮全部写操作；`--yes` 跳过；`--dry-run` 不确认。批量确认只针对可写项，missing / not-installed / blocked / skipped 不进入 apply。
- `--json` 且非 `--dry-run` 的 update：要求 `--yes`，否则报错，避免 stdout JSON 与交互提示混流。

**替代**：给 `deploy()` 加 `dryRun` 布尔、在原函数里逐个 `if (dryRun) return`（任何漏判都会写盘，无法证明零写入）；逐项目逐面确认（批量噪音大，且无法在写前展示完整计划）。

### D6 · AGENTS.md 归属状态机

模板首行加 `<!-- andops:pointer -->`。manifest 顶层加 `agentsMdSha256`（`schema` 仍为 1，旧 CLI 忽略未知字段；缺失视为 null）。哈希对象是规范化内容：去 BOM、CRLF/CR → LF、逐行去尾随空白、尾部空行折叠、保留一个结尾换行，再算 SHA-256。

分类：

| 当前 AGENTS.md | manifest 哈希 | 动作 |
|----------------|---------------|------|
| 不存在 | — | create（写模板 + 新哈希） |
| 规范化后等于渲染结果 | 任意 | noop（文件不写；哈希缺失则补写） |
| 含标记 | 有且等于当前哈希 | refresh（按最新模板刷新 + 新哈希） |
| 含标记 | 有但不等于当前哈希 | blocked（用户改过；`--force-agents` 才覆盖） |
| 含标记 | 无 / null | refresh（旧版安装，标记即归属） |
| 无标记 | — | legacy 结构匹配 → refresh；否则 blocked |

legacy 结构匹配：去掉首个 `# 标题` 行、去掉仅由路径/URL 组成且以 `AGENTS.md` 结尾的指针行、忽略空行后，剩余非空行必须恰好是旧模板的两句正文（“本项目遵循团队规范体系（AndOps）：”与“项目目录结构规范的唯一权威源为 `openspec/config.yaml` 的 context 字段。”）。只允许标题/指针/空行差异；多出任何自定义正文即 blocked。

哈希更新规则（关键）：只有 **实际写入** 或 **内容等价** 时才把新哈希写进 manifest；blocked / 用户拒绝写入 / 源仓库跳过时保留原哈希（无原哈希则 null）。否则会出现“用户改过 AGENTS → 本次 blocked → 若把当前哈希写进 manifest → 下次被误判为 AndOps 所有并覆盖”的数据丢失路径。

- `--force-agents` 只对 update 生效；把 blocked 当 refresh 写入并更新哈希；init 仍严格中断，不接受该 flag。
- 源仓库目标跳过 AGENTS，manifest 哈希写 null，避免把源仓库权威 AGENTS 误标为 AndOps 指针。
- init 写 AGENTS 时按模板渲染后规范化写入；manifest 由 apply 结果传入哈希，不盲目读取当前文件（源仓库跳过时尤其重要）。

**替代**：始终覆盖（破坏项目自定义规范）；只看标记不看哈希（无法发现用户修改）；用 git diff 判断归属（项目可能未提交/非 git/用户已 commit）；备份+合并（首版复杂度和冲突处理成本过高）。

### D7 · 批量执行模型

1. 读登记表（`--no-register` 也读，损坏即错）；预检登记表可写（非 dry-run / 非 no-register）。
2. 逐条 plan：规范化路径、判定 missing / not-installed、worktree skip、源解析与校验、AGENTS 分类、faces 计划；按 `repoRoot` 分组做源校验与脏检查（每源一次）。
3. 输出计划；无可写项则直接汇总退出（`--strict` 仍按状态判定）。
4. 一次确认；拒绝则零写入、退出 0。
5. 按规范化路径排序逐个 apply；单项目异常捕获为 `failed`，继续后续项；成功/unchanged/partial 后 `upsert` 登记时间戳（`--no-register` 跳过）。登记表写入失败立即停止后续 apply 并退出 1——否则会出现后续项目已更新但无法记账。
6. 汇总 updated / unchanged / partial / blocked / missing / not-installed / skipped / failed；`--strict` 在 blocked / partial / missing / not-installed / failed 时退出 1；apply 失败或登记失败始终退出 1；空清单、仅 skipped、用户取消退出 0。

**为什么顺序执行**：登记表是单文件读改写，并行需要更复杂的锁与合并；输出顺序、失败汇总、源目录读取都更简单。后续可在“每项目独立、登记写串行”的前提下并行化，不影响本设计的命令契约。

**为什么 `--all` 不自动登记新项目**：批量只消费显式清单；已装未登记项目需先在项目内 `and update` 引导登记，避免一次 `--all` 把 `D:\code` 下所有残留 `.opencode` 都吸进来。

### D8 · 源仓库脏状态防护

- 源仓库 `skills/` 脏检查：`git -C <repoRoot> status --porcelain -- skills`（`execFile`，不拼 shell，超时保护）。有输出 = 脏；默认把使用该源的项目标 blocked，不 apply。`--allow-dirty-source` 放行。
- git 不可用、源不是 git 工作树、命令失败：警告“无法检测脏状态”并继续，不把工具缺失变成硬阻塞。
- 目标即源仓库自身时豁免：开发者改完 `skills/` 正需要刷新源仓库 `.opencode/` 副本，阻止自同步会破坏现有工作流。
- `and init` 对脏源仅警告，不阻止（单目标、显式动作；批量才是风险面）。
- 目标项目脏：best-effort `git -C <target> status --porcelain -- .opencode AGENTS.md`，有输出仅警告；CLI 永不 commit/push。
- 只检查 `skills/`，不检查源仓库其他改动：`skills/` 是批量部署的主要内容；模板改动随 CLI 版本发布，避免把模板检查混入“技能未提交”语义。

### D9 · 输出与退出码

- 人类输出走 stdout，提示/确认/错误走 stderr；`--json` 时 stdout 只允许一个 JSON 文档。
- JSON 形状（字段可按实现补充，但至少包含）：

```json
{
  "command": "update",
  "dryRun": false,
  "registry": "C:/Users/me/.andops/installs.json",
  "projects": [
    {
      "path": "D:/code/myagent",
      "repoRoot": "D:/code/andops",
      "status": "updated",
      "actions": [{ "face": "agents", "action": "refresh" }],
      "warnings": [],
      "error": null
    }
  ],
  "summary": {
    "total": 1,
    "updated": 1,
    "unchanged": 0,
    "partial": 0,
    "blocked": 0,
    "missing": 0,
    "notInstalled": 0,
    "skipped": 0,
    "failed": 0
  }
}
```

- `list --json` 输出 `{ command, registry, installs: [...] }`；`forget --json` 输出 `{ command, removed: [...], notFound: [...] }`；致命错误在 `--json` 下输出 `{ command, ok: false, error: { message } }`。
- 退出码：0 = 成功 / 用户取消 / no-op / 仅主动跳过；1 = 参数错误、登记表错误、源错误、apply 失败、登记失败、`--strict` 命中非成功状态。
- 单项目 `--strict`：status 为 blocked / partial 时退出 1；updated / unchanged 退出 0。批量按 D7。

### D10 · 测试策略

- 不引入测试框架；用 Node 内置 `node:test` + `node:assert/strict`，测试文件 `cli/test/*.test.mjs`，import `../dist/*.js`。`npm test` = `npm run build && node --test test`。
- 所有文件系统测试用 `fs.mkdtemp(os.tmpdir())` 建临时项目/源仓库；`ANDOPS_HOME` 指向临时目录；测试后清理。CLI 集成测试 spawn `process.execPath` + `cli/bin/and.js`，不依赖全局 `and`。
- 覆盖矩阵：
  - 登记表：缺失/空/损坏/版本/重复/原子写/并发 upsert/ANDOPS_HOME。
  - 已安装判定：manifest / command / skill / 空目录。
  - parser：`update all`、init 拒绝批量参数、未知 flag、`--` 路径、合法组合。
  - AGENTS：create / equal / hash match / hash mismatch / no hash / legacy / custom / CRLF / force / 源仓库 null / blocked 保留哈希 / init 中断。
  - update：未安装拒绝、已装未登记自动登记、no-register、dry-run 零写入、prune、声明面/manifest、源解析重钉、目标脏警告。
  - batch：只遍历登记表、missing/not-installed、失败隔离、登记失败停止、strict、取消、worktree skip、空清单。
  - 源脏：脏源阻止/allow/多源/源仓库豁免/git 不可用。
  - json：stdout 单文档、缺 `--yes` 报错、错误入 JSON、list/forget JSON。
  - idempotency：同一状态连续 update，第二遍项目文件不变（登记时间戳可变）。
- git 相关测试在 git 不可用时 skip 并报告；worktree 检测优先用 fs fixture（`.git` 文件 + `commondir`），避免依赖真实 worktree。
- 手工 smoke（临时目录）：init → update → list → forget → update --all --dry-run → update --all --yes。

### D11 · 参考实现

- 多仓登记 + 批量：`mr`（myrepos，https://github.com/myrepos/myrepos）、`gita`（https://github.com/nosarthur/gita）、`repo`（https://gerrit.googlesource.com/git-repo/）、`mani`（https://github.com/alajmo/mani）。
- 单命令 + 全量 flag：`pipx upgrade-all`（https://pipx.pypa.io/stable/）、`gh extension upgrade --all`（https://cli.github.com/manual/gh_extension_upgrade）、`asdf plugin update --all`（https://asdf-vm.com/）。
- 反例：`brew upgrade` / `rustup update` 默认全量，不适用于默认目标是当前项目的 `and`。

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| 登记表损坏/丢失导致批量不可用 | 原子写 + 锁；损坏显式报错不重建；用户可用 `--no-register` 继续单项目更新 |
| 登记项路径过期/项目被移动 | `list` / `--all` 标 missing；`forget` 清理；单项目 `and update` 重新登记 |
| worktree 膨胀，`--all` 更新到临时目录 | 默认显式登记；`--skip-worktrees`；`forget` 移除；不自动扫描 |
| AGENTS 哈希误判（换行/外部编辑） | 规范化哈希；legacy 结构；blocked 保留旧哈希；`--force-agents` |
| blocked 时误写当前哈希导致下次覆盖 | 哈希只在写入/等价时更新；专门测试“blocked 保留哈希” |
| 批量中途失败留下部分更新 | 逐项结果 + 失败隔离；更新幂等可重跑；不自动回滚 |
| 登记表写入失败导致已更新未记账 | 每项成功后 upsert；登记失败立即停止后续并退出 1 |
| 源仓库脏检查误报/漏报 | 仅查 `skills/`；git 不可用仅警告；`--allow-dirty-source`；源仓库自身豁免 |
| 并发 CLI 写登记表 | 独占锁 + 原子 rename；stale lock 回收；顺序批量 |
| Windows 权限/大小写/rename 差异 | 权限尽力而为；路径 canonical + 大小写不敏感比较；rename 失败重试 |
| `--json` 与交互提示混流 | 非 dry-run 的 update `--json` 强制 `--yes`；提示走 stderr |
| npm 包不含 `skills/`，新机器无法解析源 | 登记表存 `repoRoot`；首次/存量更新用 `--repo` 或 `ANDOPS_REPO` |

## Migration Plan

**前置**：本 change 合并到主干并在 `D:\code\andops\cli` 构建（`npm run build`）；`and` 的 npm link 指向该构建。迁移不在规划阶段执行。

1. 在 `cli/` 跑 `npm test`；用临时目录 smoke `init → update → list → forget → update --all --dry-run`。
2. 对已有安装的项目（`myagent`、`mynewapi`、`opencode-plan-mate`、`ops-tools`、`andops` 源仓库，以及需要维护的 worktree）逐个执行 `and update --repo D:/code/andops`：首次成功即登记；检查 AGENTS 分类，legacy 指针自动刷新，自定义内容 blocked 时人工决定是否 `--force-agents`。
3. `py-example`：先人工移走/替换指向已删 worktree 的旧 AGENTS 指针，再 `and init --repo D:/code/andops`（init 对已有 AGENTS 仍严格中断）；成功后登记。
4. `go-example`：自定义 AGENTS，暂不接入；待人工确认规范声明后再 init。
5. `offline_models`：无 AndOps 标记，不登记、不更新。
6. `and list` 核对登记与安装状态；`and update --all --dry-run` 审阅计划，再 `and update --all --yes`（或交互确认）。
7. 工作区有未提交改动的项目（`opencode-plan-mate`、`ops-tools`）：CLI 只警告不 commit；迁移后由用户自行提交。

**回滚**：

- 登记表：`and forget <path>` 移除单项；删除 `installs.json` 清空全部（不触碰项目）。
- 项目：更新是幂等覆盖，回滚用项目 git；CLI 不自动备份、不自动 commit。`--force-agents` 覆盖前用户应自行确认/提交。
- CLI 降级：旧 CLI 忽略 manifest 新增的 `agentsMdSha256`；登记表是独立用户文件，不影响旧 CLI 单项目行为。

**存量 manifest**：旧 manifest 无 `agentsMdSha256`，按“标记无哈希 → refresh / 无标记 legacy → refresh / 自定义 → blocked”分类；首次 update 后写入哈希。旧版无 manifest 的项目按“旧版安装”重建并 backfill。

## Open Questions

无。影响 spec、方案或任务拆分的未知项已在上述决策中收敛；批量并行、`disabled` 排除态、`--skip-worktrees` 对 submodule 的细化均明确不在本 change。
