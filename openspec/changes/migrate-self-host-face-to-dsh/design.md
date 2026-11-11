# Design：migrate-self-host-face-to-dsh

## Context

见 `proposal.md`「Why」。影响方案的现状：

- `declaration_root`（Python 与 shell 两实现同一规则）以 `andops.yaml` 为标记，候选 **`.opencode` / `.dsh`**，命中一个 `ok`、命中两个 `split`（fail-closed）、都不命中 `missing`。规则正文在 `skills/_shared/references/base-definition.md` §六。
- 两处 copy 同步工具（`local_copy_sync.py` / `check_skill_copy_sync.py`）已是**动态**的：镜像目标 = 存在的宿主目录者；删掉 `.opencode` 后自然只剩 `.dsh`，无需改代码。
- `check_skill_contracts.py` 的命令面判据 = 对**存在的宿主**，`host in COMMAND_HOSTS or (host_dir/"commands").is_dir()` 才要求命令文件 → 删掉 `.opencode` 后无命令面要求，`COMMAND_HOSTS` 里留 `.opencode` 无副作用（但顺带清理重复定义）。
- `and-env-ready` 的 S0 面读 `<声明面根>/.andops-manifest.json`，缺则 FAIL 并提示「跑 and update」；其 `AD_HOST` 由 `ad_declaration_root` 解析，迁面后自动指向 `.dsh`。
- `and` CLI 已安装（v0.1.0），但 `and init` 会生成/覆盖根 `AGENTS.md` 指针，而本仓 `AGENTS.md` 是手维护的规范路由表。

## Goals / Non-Goals

**Goals：**

- 本仓自用面只剩 `.dsh`：声明面、机器面、技能镜像、manifest 都在活宿主下。
- 删掉重复镜像与死命令面，仓库里不再有 opencode 装配产物。
- 去掉 4 处 `.opencode` 硬编码，使“声明面根”成为唯一解析入口。

**Non-Goals：**

- 不删产品侧 opencode 兼容（profile 表、`cli/src/opencode.ts`、`worktree_inventory` 读面、`and init --target opencode`）。
- 不改 `declaration_root` 的候选目录集或分裂规则（规则正文不动）。
- 不重构 `and-env-ready` 的 S0 判据（manifest 仍必需，只把它补在 `.dsh`）。

## Decisions

### D1 边界：只迁「装配产物与路径探测」，不动「宿主能力」

判据：**改的是本仓的产物布局与硬编码路径；不改产品对宿主的能力声明**。因此 `.opencode` 可删、`hosts.ts` 的 opencode 行保留、`SUPPORTED_TARGETS` 不动。这样“本仓用 dsh、产品支持多宿主”两件事不冲突。

### D2 面迁移必须单提交

中间态若同时存在 `.opencode/andops.yaml` 与 `.dsh/andops.yaml`，`declaration_root` 判 `split` 并 fail-closed，会让同时段的任何校验/门禁失败。故迁移的 5 个动作（`git mv` ×2、`write` manifest、`git rm -r` ×1、删空目录）放在**同一提交**内完成。

### D3 `.dsh` 的 manifest 手写，不跑 `and init`

- 手写内容：`{cliVersion: "0.1.0", schema: 1, agentsMdSha256: null, faces: {agentsMd: true, commands: [], skills: [...14 + _shared], declarations: ["andops.yaml"], machines: true}}`。
- 理由：`and init --target dsh` 会生成/覆盖根 `AGENTS.md` 指针（本仓该文件是**规范路由表**，非生成物），风险远大于手写一份 20 行 JSON。
- 代价与缓解：manifest 是 `and update` 的账本，手写版可能与将来 `and update --target dsh` 的产出漂移；在 manifest 旁不新增说明文件，改为在 `openspec/config.yaml` 的 context 记一句「本仓 dsh 面由迁移建立，manifest 手写，`and update` 可能重写」。

### D4 硬编码改法：入口内联探测，引擎复用既有原语

- `deploy/deploy.sh`：**内联** 4 行双宿主探测（遍历 `.opencode` / `.dsh`，取含 `andops.yaml` 者；两个都存在即 `die`）。**不 source** `skills/_shared/declaration_root.sh` —— 入口属项目实现、skills 属产品，反向依赖会破坏分层（`AGENTS-deploy` §二：runtime 归入口、能力归 skill）。
- `worktree_merge_check._machine_pointer` 与 `check_declaration_keys.py`：前者在 `skills/_shared/` 内，直接 `import declaration_root` 调 `detect()`；后者同样，替换掉写死的 `ROOT / ".opencode"`。

### D5 顺带清理守卫里的三份重复定义

`check_skill_contracts.py` 的 `HOST_DIRS`/`COMMAND_HOSTS` 与 `host_dirs()` 各重复三份（同文件同内容）。删到各一份，行为不变。理由：它属同一批“opencode 时代留下的结构残留”，且与本次迁移同文件、同类风险，拆开另立 change 不经济。

### D6 文档只泛化“唯一宿主”表述，不删 opencode 能力描述

- `norms/AGENTS-deploy.md` §五「本地工作树由 OpenCode 创建与管理」→ 改为宿主无关：**本地工作树由宿主管理**（opencode 经其 API、dsh 为 git 原生）；删除 API 细节还是保留？保留为括号内的 opencode 示例（产品仍支持），但不再作为唯一路径。
- `openspec/config.yaml` context：`<宿主装配面>` 一行改为「本仓自用面 `.dsh/`；`.opencode/` 仅在目标项目装 opencode 时存在」。
- `cli/README.md`：只补**操作说明**（源码与全局 `and` 解耦：改了 `cli/` 需重新构建/安装；`--repo` 只喂内容），不删 opencode 目标的能力描述。

### D7 `init` 的 target 缺省解析（产品行为变更）

解析顺序（`cli/src/args.ts` + `cli/src/commands.ts` 的 `runInit`）：

1. **显式 `--target`** → 用之（现有 `targetExplicit` 字段已有，改动最小）。
2. **目标目录已有宿主面**（`.opencode/andops.yaml` 或 `.dsh/andops.yaml` 存在）→ **沿用该宿主**（`update` 语义一致；避免"重装时换宿主")。
3. **本机可探测宿主**：按信号判定 —— `~/.dsh`（有 `sessions` 或 `storages`）存在 → `dsh`；`PATH` 上有 `opencode` 可执行 且 `~/.local/share/opencode` 存在 → `opencode`。两者都成立时按 **dsh 优先**（本仓自身走向；且 opencode 目录可能是历史残留）。
4. **都探测不到** → 报错退出，文案列出可选值并提示 `--target`，**不再静默取 opencode**（[禁止] 猜）。

替代方案与否决：① 只把缺省改成 `dsh`（否决：对其他项目同样武断）；② 缺省恒报错（否决：会把 `and init --repo x` 这类常见首装打断）。选解析顺序而非单一缺省，是因为它**优先尊重已有事实**，只在无事实时才要求人表态。

### D8 换宿主 fail-closed（`init` 的第二道门）

`init` 在写入前探测：目标目录若已存在**另一个宿主**的声明面，[必须] **拒绝**并给出两条路——① 手工删旧面后重装；② 等后续 `and switch`（本轮不做）。判据：

- 已装同宿主 → 现状（warn「建议用 `and update`」后继续）；
- 已装异宿主 → **error 退出**（不改盘），文案含「检测到 `.opencode/andops.yaml`；请先删除旧面或等待 and switch」；
- 双面已存在（历史误操作）→ 同样 error，并额外提示「当前项目处于声明面分裂态，`declaration_root` 会 fail-closed」。

这样 `declaration_root` 的「分裂」从**运行期炸**变成**写入前拦住**。

### D9 CLI 版本与测试

- `cli/src/version.ts` 0.1.0 → 0.2.0（init 缺省行为变更属 minor）。
- 新增/改写用例：无 `--target` 且无宿主面 → 报错；已有 `.opencode` 面 + `--target dsh` → 拒绝且不改盘；已有 `.dsh` 面 + 无 `--target` → 沿用 dsh；探测信号缺失时 dsh 优先。
- 全局安装的 `and` 不会自动跟随仓库 —— 文档说明，不自动重装（安装动作属人）。

## Migration Plan（执行顺序，供 tasks 对齐）

1. 建 `.dsh/andops.yaml`（从 `.opencode/andops.yaml` `git mv`；改其中机器面注释路径）
2. `git mv .opencode/machines .dsh/machines`
3. 写 `.dsh/.andops-manifest.json`
4. `git rm -r .opencode/commands .opencode/skills .opencode/.andops-manifest.json .opencode/andops.yaml`（`.opencode/` 只剩空壳则删目录）
5. 改 4 处硬编码 + 2 处守卫重复
6. 改 3 处硬编码 + 2 处守卫重复
7. 改 3 处文档（config context / AGENTS-deploy §五 / cli/README 操作说明）
8. 改 CLI：`args.ts` target 缺省解析、`commands.ts` 换宿主防护、`version.ts` bump；补测试
9. 验证：`declaration_root.py .` 输出 `.dsh`（退出 0）；五项守卫 0；`and-env-ready` S0 PASS；全量 pytest + `cli` 的 `node --test`；门禁 + 静态证据重产
10. 回滚：整体 revert 该提交即可（仓库内无数据迁移、无外部状态变更）

## Risks / Trade-offs

- [split 窗口导致同段校验失败] → 单提交完成（D2）；执行期先建后删在同一次 `apply` 内完成，不跨轮。
- [`.opencode` 删除后有人误以为产品不再支持 opencode] → 文档只在 “本仓自用面” 语境说明；`cli/README.md` 与 profile 表保留；proposal 的 Non-Goals 明确。
- [手写 manifest 与 `and update` 产出漂移] → `agentsMdSha256: null` 与 `cliVersion` 取当前值，失败面仅限 readiness S0 的“副本齐”检查（副本确实齐）；漂移时由 `and update --target dsh` 覆盖，属预期。
- [指纹变化使既有静态证据失效] → 迁移后重产静态证据（经目标机入口），与新树同指纹。
- [误删 `.dsh/skills` 与 `.opencode/skills` 时把源树 `skills/` 也删了] → 只 `git rm` 显式列出 `.opencode/*` 路径，[禁止] 通配 `skills/`。
- [`init` 缺省改为探测后，依赖旧缺省值的脚本会失败] → 行为变更即 BREAKING：版本 0.2.0 + `cli/README.md` 写明；已有宿主面的项目走「沿用」不受影响，只有"空目录 + 无探测信号"才会报错。
- [探测信号误判（历史 opencode 目录残留被当成在用）] → dsh 优先；两者都无则报错要求显式（[禁止] 猜），不给静默错误留通道。
- [换宿主被拒后用户无路可走] → 报错文案给两条指引（删旧面重装 / 等 `and switch`）；`and switch` 作为后续能力登记入表，不在本轮实现。

## Open Questions

无。迁移顺序、manifest 来源、硬编码改法、init 缺省解析顺序与换宿主防护均已定；若 `and-env-ready` 的 S0 在迁移后仍报错，按任务 7.2 记因并回到本 design 复核（不擅改判据）。
