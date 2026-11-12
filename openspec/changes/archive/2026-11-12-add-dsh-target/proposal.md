# Proposal：add-dsh-target

## Why

andops 的分发面只有一个宿主：CLI 的 `SUPPORTED_TARGETS` 是单元素数组（`cli/src/opencode.ts:972`），5 个路径函数把 `.opencode/` 写死，技能文本里有 100 行为宿主路径字面量（31 个文件，不含 tests）。结果是 DSH（DeepSeek Harness）——团队当下已在用的 harness——看不到任何 and-* 能力：本仓 `.dsh/skills/` 里只有 openspec 1.14.3 生成的 9 个 `openspec-*` 技能，15 个 and-* skill 一个都不在 DSH 的技能目录里。这不是"未来可以支持"，是已经在漏。

为什么现在：DSH 侧落点已被生态定死，不存在"放哪"的争论——openspec `--tools dsh` 写 `.dsh/skills`、teamai 项目 scope 也是 `.dsh/skills`、DSH 自身 rank 100 的项目技能根同样是 `.dsh/skills`。同时状态面/治理面已拆为独立 change（`add-dsh-state-reader`），而它依赖本 change 产出的**宿主根**概念，先落分发面才有承接对象。

## What Changes

- **装配面数据化**：把 `cli/src/opencode.ts` 中宿主相关的 5 个路径函数与 commands 面抽成宿主 profile **数据表**（每宿主一行：宿主目录、技能目录、commands 面有无、manifest 位置、声明根候选），`opencode` 与 `dsh` 各一行。加第三个宿主 = 加一行数据，[禁止] 在引擎函数里塞宿主分支。
- **`--target` 落地**：`SUPPORTED_TARGETS = ["opencode", "dsh"]`；`and init/update --target dsh` 把 `and-*` 与 `_shared/` 投到 `.dsh/skills/`，不产生 commands 面；manifest 增 `targets` 与逐 target 的 faces。
- **声明面根探测（乙'）**：声明面根 = 项目内**含 `andops.yaml` 的宿主目录**（`.opencode/` 或 `.dsh/`）。首个 target 决定落点；加装第二个宿主**不迁移**声明面、只追加技能镜像；两个目录都含 `andops.yaml` 时判「声明面分裂」，`and-env-ready` 记红并 fail-closed。
- **技能文本去宿主化**：100 行 `.opencode/...` 字面量改为「声明面根」表述；`and-env-ready/scripts/checks/check.sh` 的根发现、`and-machine-manage/scripts/lib/common.sh` 的仓库根探测改为双根探测；解析规则收在 `skills/_shared/references/base-definition.md` 一处（唯一权威），其余文件只引用不复述。
- **守卫按宿主面判**：`check_skill_contracts` 的 I1「四面」→「宿主相关面」（opencode 四面 = 目录 + SKILL.md name + command + 副本；dsh 三面 = 目录 + SKILL.md name + 副本）；`check_skill_copy_sync` 的镜像集合按已装宿主枚举；`check_declaration_keys` 双根探测；`iteration_metrics` 的 `EXCLUDES` 增 `.dsh/skills`；`check_skill_residue` 扫描面扩 `.dsh/skills`（只认 `and-*`，`openspec-*` 与 `_shared` 不在其判据内）。
- **载体自检入文**：实测 DSH 不读 opencode 的 `metadata.requires` 语义（超集 frontmatter 键被忽略即可加载，`allowed-tools` / `license` / `compatibility` 均照收），故前置缺失 [必须] 由 skill 正文自检；本轮只补 `POSIX_SHELL` 解析链在 DSH 宿主下的显式声明要求，不改脚本实现。
- **文档与规范触点**：`cli/README.md`（`--target` 语义与双宿主更新规则）、`openspec/config.yaml` 装配面一行、`norms/AGENTS-skill.md` 分发条款、`norms/AGENTS-deploy.md` §九 声明面路径（norms 合计 16 行 / 5 文件）、`docs/` 10 文件 30 行。
- **本仓自举**：新增 `.dsh/skills/and-*` + `_shared/` 镜像（约 2MB）并入库，`.gitignore` 增 `.dsh` 侧的机器密钥与 `exec-env.local.env` 条目。生成分工：feature worktree 侧由 `python skills/_shared/local_copy_sync.py` 自举（CLI 的 `rejectLinkedWorktreeTarget` 会硬拒 linked worktree 安装），master 侧合入后由 `and update --target dsh` 再生（分工见 `norms/AGENTS-skill.md` §五）。
- **不做（交 `add-dsh-state-reader`）**：会话/工作树状态读取器、§六 分支绑定适配、工作树盘点数据源、`and-localenv-govern` 的 DSH 适配器。
- 无 **BREAKING**：`--target` 默认仍为 `opencode`，存量项目与既有 `.opencode/` 装配面行为不变。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9：能力行为归 `skills/` 随包文件），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| CLI 引擎 | `cli/src/opencode.ts`（profile 化）、`project.ts`（`isInstalledProject` 按宿主探测）、`git.ts`（脏检查路径）、`args.ts`（帮助与取值） | 4 文件，核心 ~250 行 |
| CLI 测试 | `cli/test/opencode.test.mjs`、`cli.test.mjs`（既有断言重写）+ 新增 `targets` / `dsh` / `manifest` / `update-targets` 四个测试文件 | 28 行断言面重写 + 4 个新文件 |
| 声明面解析 | `and-env-ready/check.sh`（21 处）、`and-machine-manage/common.sh`（9）+`machine.sh`（4）、`_shared/worktree_classify.py`/`worktree_gate.py` | 6 文件 ~40 行 |
| 技能正文 | and-env-ready(4) · and-machine-manage(2) · and-env-tidy(2) · and-feature-qualify(1) · and-feature-admit(2) · `_shared/references`(4) | 15 文件 ~60 行 |
| 守卫 | contracts / copy_sync / declaration_keys / residue / self_ref / iteration_metrics / local_copy_sync | 7 脚本 |
| 规范与文档 | norms 16 行 / 5 文件 · `cli/README.md` · `openspec/config.yaml` · `docs/` 30 行 / 10 文件 · 模板 2 | 18 文件 |
| 自举镜像 | `.dsh/skills/and-*`（15）+ `_shared`（1 目录） | ~2MB |

**依赖与风险**

- 依赖 openspec 1.14.3 已落地的 `.dsh/skills`（本仓已有 9 个 `openspec-*`），不新增工具依赖；
- 风险：`.dsh/skills` 与 `.opencode/skills` 双镜像带来约 4MB 仓库体积与一次性的副本同步成本（按侧再生：worktree 侧 `local_copy_sync.py`、master 侧 `and update`，不手改）；
- 风险：本仓自举后，`skills/` 源改动 [必须] 按侧再生镜像（feature worktree 侧 `local_copy_sync.py`、master 侧 `and update`），否则守卫按旧镜像判漂移（由 `check_skill_copy_sync` 兜住）。

**上游确认**（`norms/AGENTS-project.md` §6.3）：愿景层 `docs/roadmap.md` 与架构层 `docs/architecture/`（应用 / 业务 / 数据 / 部署 / 技术五篇）均存在；技术方案层本 change 不新建（分发面适配不改变架构形态，沿用现状），故按「上游存在但未同步」处理——tasks 7.1–7.4 即上游文档同步任务，归档前须一致。
