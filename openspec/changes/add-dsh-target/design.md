# Design：add-dsh-target

## Context

现状（只列影响本设计的事实，动机见 `proposal.md`）：

- 宿主耦合全部集中在两处：`cli/src/opencode.ts`（978 行，其中 5 个路径函数与 commands 面是宿主相关，其余是中性逻辑）；`skills/` 下 100 行 `.opencode` 路径字面量（31 文件，不含 tests）。
- 状态面没有任何抽象：`worktree_inventory.py` 的一审入口是 `opencode db` SELECT，DSH 侧无等价（本 change 不碰，归 `add-dsh-state-reader`）。
- 已存在的两个契约落点：`cli/README.md`（装配面行为契约）、`skills/_shared/references/base-definition.md`（运行时裁决基础）。本设计把新概念压在它们上，不新建层。
- `.dsh/skills/` 已是生态既成事实：本仓已入库 9 个 `openspec-*`（openspec 1.14.3 `--tools dsh` 生成）。
- DSH 不读 opencode 的 `metadata.requires`：实测超集 frontmatter 键（`allowed-tools` / `license` / `compatibility` / `metadata`）被忽略且照常加载。

## Goals / Non-Goals

**Goals**

- 一个 `and init/update` 能在 opencode 与 dsh 两个宿主上装配出**同一套** and-* 能力与声明面。
- 加第三个 harness 的成本 = 加一行 profile 数据（外加该宿主若需新的状态读取器，归后续 change），[禁止] 改引擎函数分支。
- 声明面根规则单一权威、可机械判定、fail-closed。

**Non-Goals**

- 会话 / 工作树 / 项目的**状态读取**（归 `add-dsh-state-reader`）。
- §六 分支绑定与工作树盘点适配（同上）。
- `and-localenv-govern` 的 DSH 应用适配器（DSH 侧应治理 `~/.dsh`，属本地环境治理域，非装配面）。
- 命令面等价物：DSH 用技能名直接斜杠调用（`/openspec-explore` 已实证，其 SKILL.md 无 `user-invocable` 字段），故 dsh profile 不产生、不模拟 commands 面。

## Decisions

### D1 宿主抽象取「数据表」，不取接口或继承

`cli/src` 增加宿主 profile 数据（每宿主一条记录），字段固定：

| 字段 | opencode | dsh |
|---|---|---|
| `id` | `opencode` | `dsh` |
| `hostDir` | `.opencode` | `.dsh` |
| `skillsDir` | `.opencode/skills` | `.dsh/skills` |
| `commandsDir` | `.opencode/commands` | `null` |
| `manifestPath` | `.opencode/.andops-manifest.json` | 声明面根下的 `.andops-manifest.json` |
| `declarationRoot` | 声明面根（探测所得） | 同 |
| `agentsPointer` | 同一套（宿主无关） | 同 |

**理由**：CLI 需要的是 5 个目录 + 1 个有无标记，是数据不是行为；引擎函数按 `profile.commandsDir === null` 跳过命令面即可，不需要多态。**否决** `interface HostAdapter`：一旦引入，技能（文本）无法实现它，只能另走一条规则，两套逻辑并存；且第三个宿主的未知形态会逼出过度设计。**否决** 复制 `dsh.ts` 全套：978 行里七成是中性逻辑，复制会立刻产生两份需同步的实现。

### D1.1 与 `add-dsh-state-reader` 的分工（扩展形态的两半）

本 change 只落**第一张表**：装配面 profile 表。第二张表（按宿主探测的状态源链）与随之落地的能力登记表在 `add-dsh-state-reader`。二者共同构成同一种扩展形态——**加一个宿主 = 加一行数据（+ 若该宿主有状态面，再加一个源模块），[禁止] 改引擎分支**：

| 数据 | 归属 | 加宿主的动作 |
|---|---|---|
| 装配面 profile（目录 / 有无 commands / manifest 位置） | 本 change | 加一行 |
| 状态源链（会话 / 项目 / 归档态） | `add-dsh-state-reader` | 加一个源模块 + 登记一条链 |
| 能力登记表（sessions / worktrees / app-state） | `add-dsh-state-reader` | 加一行 |

判据边界：本 change 只负责「装配面有没有这一面」（如 commands 面有无 → S0 记 N/A）；状态面的可用性判定归 `add-dsh-state-reader` 的能力登记表。两边共用同一记法，**记法正文的唯一权威 = `skills/_shared/references/base-definition.md`**（由本 change 的 tasks 2.5 写入，`add-dsh-state-reader` 只引用不复述），[禁止] 各写一套。

### D2 声明面根 = 「含 `andops.yaml` 的宿主目录」（乙'）

规则正文（唯一权威落 `base-definition.md`）：声明面根 = 项目内含 `andops.yaml` 的宿主目录；候选集 = profile 表的 `hostDir` 全集（当前 `.opencode` / `.dsh`）。首个 target 决定落点，加装第二宿主不迁移；命中两个 = 声明面分裂，`and-env-ready` 记红，fail-closed。

**备选与否决**：

- 甲（固定 `.opencode/`）：零路径改写，但 dsh-only 项目会带一个只有声明文件的 `.opencode` 空壳，语义错且永久解释成本；**否决**。
- 乙（声明面随 target，双宿主各一份）：双份声明必然漂移，正撞 `AGENTS.md` §六.7 单一权威；**否决**。
- 乙'（本节方案）：单一声明根 + 探测，双宿主只追加技能镜像；采纳。

**实现原语**：`skills/_shared/` 增一处根探测（Python 与 shell 各自调用同一规则），shell 侧 `ad_find_root`（and-env-ready）与 `am_repo_root`（and-machine-manage）改为调它，其余 `${ROOT}/.opencode/...` 替换为 `${HOST}/...`。

### D3 manifest 单份，增 `targets` 与逐 target faces

一份 manifest 落在声明面根，结构：

```json
{ "cliVersion": "0.1.0", "schema": 1, "agentsMdSha256": null,
  "targets": ["opencode", "dsh"],
  "faces": { "opencode": { "commands": [...], "skills": [...] },
             "dsh":      { "commands": [],     "skills": [...] } },
  "declarations": ["andops.yaml"], "machines": true }
```

**理由**：`and update --all` 与 `and list` 以 manifest 为首判据，单份避免"扫两次 + 两份互相漂移"；`targets` 让"装了哪些宿主"成为可读事实。**否决** 每宿主一份 manifest：双份必然出现只更新一份的中间态，且 `isInstalledProject` 的判据会分裂成两个。

### D4 `and update` 默认更新全部已装宿主

`--target` 显式只更一个；缺省时按 manifest 的 `targets` 逐个更新。**理由**：双宿主项目若默认只更一个，另一个必然静默变旧，且没有任何提示——这是"兼容"最容易塌的地方。`and init` 的默认仍为 `opencode`（不改变首次接入行为）。

### D5 守卫 I1：「四面」→「宿主相关面」

`check_skill_contracts` 的 I1 当前把 `.opencode/commands/<s>.md` 写死为第三面。改为按 profile 推导判据集合：

- `commandsDir != null` → 四面（目录 / SKILL.md `name` / command / 副本）；
- `commandsDir == null` → 三面（目录 / SKILL.md `name` / 副本）。

**理由**：这不只是路径问题，是"该宿主有没有这一面"的事实；若不改，dsh 项目会被判红。命令面缺席的宿主不生成空文件充数——空 command 文件会产生"已装配"的假象。

### D6 镜像集合按「已装宿主」枚举

`check_skill_copy_sync` 与 `local_copy_sync.py` 的目标集合从单值改为 profile 表中 `hostDir` 存在者；`iteration_metrics` 的 `EXCLUDES` 增 `.dsh/skills`；`check_skill_residue` 扫描面扩 `.dsh/skills`（判据仍是 `and-*` 目录含 `SKILL.md`，`openspec-*` 与 `_shared` 不在其内，故不会误报）。

**理由**：副本是派生物，度量化必须排除；残留探测若只扫 `.opencode`，`.dsh` 侧的空壳会永久漏网。

### D7 载体自检写进 skill 正文

DSH 不读 `metadata.requires`，等价的前置门控不存在。处理：`base-definition.md` 的执行环境条款补一句——DSH 宿主下 `POSIX_SHELL` 缺失时 [必须] 报「前置不可得」并停止，[禁止] 假设 `bash` 可用；Windows 上 `bash` 默认解析到 WindowsApps 存根，须显式指向 Git Bash。

**理由**：门控从"声明被工具读"变成"主体自检"，这是宿主能力差异导致的必然位移；**否决** 在 DSH 侧造一个 requires 等价机制（无宿主插件权限，且属 profile 配置而非项目产物）。

### D8 `and-env-ready` 的 S0 面按宿主判 N/A

`check.sh` 现按 manifest `commands` 数组逐个验副本。改为：`commands` 为空且宿主无命令面 → 记 `N/A（<宿主> 不支持 命令面）`（记法见 `base-definition.md`）；非空但副本缺 → 红。技能面无条件检查（两宿主都有）。

### D9 本仓自举与体积

本仓从 `skills/` 生成 `.dsh/skills/and-*` + `_shared`（约 2MB）并入库，`.gitignore` 增 `.dsh` 侧 `*.secrets.env`、`*.local.env`、`exec-env.local.env`。生成分工按侧划分：feature worktree 侧 [必须] 走 `python skills/_shared/local_copy_sync.py`——CLI 的 `rejectLinkedWorktreeTarget`（`cli/src/commands.ts`）会硬拒 linked worktree 做安装目标；master 侧 [必须] 走 `and update --target dsh` 再生。两侧均 [禁止] 手改镜像（与既有 `.opencode/skills` 纪律一致；分工权威见 `norms/AGENTS-skill.md` §五）。

## Risks / Trade-offs

- [双镜像体积与漂移] → 约 4MB 仓库体积；漂移由 `check_skill_copy_sync` 按宿主目录存在性枚举兜住，源改动 [必须] 按侧再生（worktree 侧 `local_copy_sync.py`、master 侧 `and update`）。
- [openspec 生成目录与本仓镜像同处 `.dsh/skills`] → `openspec update` 可能清理其自管目录。缓解：镜像只写 `and-*` 与 `_shared`，与 `openspec-*` 命名空间不相交；实施时以一次 `openspec update` 前后快照验证不相干。
- [声明面分裂误判] → 探测规则 fail-closed，可能把"用户手工放了两份 `andops.yaml`"判红。缓解：报错文案给出两份路径与处置建议（删其一本 change 不自动删）。
- [dsh 侧 `description` 截断影响触发质量] → DSH 技能目录按名称与描述展示，长描述可能被截断。缓解：`whenToUse` 字段本轮不补（属技能文本治理，独立事项），先记录为观察项。
- [双宿主 update 语义变更] → 默认全部宿主可能与用户预期不符。缓解：`and update --dry-run` 输出逐 target 计划，且 `--target` 可显式限定。

## Migration Plan

1. 本 worktree 内验证不回归：跑 `npm test` 与 `python skills/_shared/tests/check_skill_copy_sync.py` 全绿（[禁止] 在本 worktree 跑 `and update` 验证——linked worktree 被拒）；合入 master 后再跑 `and update --dry-run` 确认 opencode 侧计划为空或仅预期项。
2. 在本 worktree 执行 `python skills/_shared/local_copy_sync.py` 生成 `.dsh/skills/and-*` + `_shared` 并入库（[禁止] 在此用 `and update`——linked worktree 会被 CLI 拒绝）；合入 master 后由 `and update --target dsh` 再生。
3. 下游项目按需 `and init --target dsh` 或 `and update --target dsh`；已有 `.opencode` 声明面的项目**不迁移**声明面（乙'）。
4. 回滚：删除 `.dsh/skills/and-*` 与 `_shared`、还原 `.gitignore`、CLI 回退上一版本；`.opencode` 装配面全程未被改写，回滚零风险。

## Open Questions

- DSH 技能目录对 `description` 的截断阈值未知，是否影响 and-* 触发质量，待自举后实测（若确认影响，另立技能文本治理 change）。
- `and update --all` 在"仅有 dsh 技能镜像、无 dsh manifest 条目"的存量项目上如何识别（视为未装或视为混合装），待实施时以一次真实项目演练确定。
