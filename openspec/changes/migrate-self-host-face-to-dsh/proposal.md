# Proposal：migrate-self-host-face-to-dsh

## Why

本仓的自用装配面**住在已经死掉的宿主壳里**。实测事实：

- 本机 `opencode` 二进制**未安装**、`~/.local/share/opencode` **不存在**、无相关进程 —— opencode 在本仓已无运行体。
- 但 `.opencode/` 仍挂着 **234 个跟踪文件**：`andops.yaml`（**声明面根**）、`machines/`（机器声明面）、`commands/` 22 个命令文件（DSH 无命令面）、`skills/` 约 200 个与 `.dsh/skills/` 重复的镜像、`.andops-manifest.json`。
- `.dsh/`（206 个文件）只有 `skills/` 镜像：**无 `andops.yaml`、无 `machines/`、无 manifest**。

后果有三：① 声明面根是“死宿主目录”，语义与事实相反；② 同一套技能在仓库里存两份（`.opencode/skills` + `.dsh/skills`，约 200 个文件重复）；③ 机器声明面（`machines/active` 指针与 `101/115.env`）也在死壳里。

**产品侧还缺“选择 / 切换宿主”的流程**（本轮一并收口，属同一主题“装配面的迁移与切换”）：`and init` 的缺省 target 恒为 `opencode`（[cli/src/args.ts:88](<cli/src/args.ts#L88>)），且在一个已装 `.opencode` 面的项目上再跑 `and init --target dsh` 只会 warn（[commands.ts:338](<cli/src/commands.ts#L338>)）然后继续，产出 `.dsh/andops.yaml` 与旧面**并存** → `declaration_root` 判「声明面分裂」fail-closed，项目直接不可用。实测于 2026-11-11：在 `D:\code\dsh-plugins` 跑 `and init --repo=D:\code\andops`（未传 `--target`）得到整套 `.opencode` 面，而本机 opencode 并未安装。

另有两处**代码级残留**使迁移无法只靠搬文件完成：

- 4 处硬编码 `.opencode`：`deploy/deploy.sh`（机器指针与 env 路径）、`skills/_shared/worktree_merge_check.py`（`_machine_pointer`）、`skills/_shared/tests/check_declaration_keys.py`（声明面键校验）、以及 `.opencode/andops.yaml` 自身注释；
- 守卫 `check_skill_contracts.py` 里 `HOST_DIRS` / `COMMAND_HOSTS` 与 `host_dirs()` **各被复制了三份**（同文件同内容重复定义），属同一批残留。

## What Changes

按四组执行（详见 `design.md`）：

1. **面迁移（单提交）**：`git mv .opencode/andops.yaml → .dsh/andops.yaml`、`git mv .opencode/machines → .dsh/machines`；新增 `.dsh/.andops-manifest.json`；`git rm -r .opencode/{commands,skills,.andops-manifest.json}` 并删除空 `.opencode/`。
2. **去硬编码（4 处）**：`deploy.sh` 机器指针改为双宿主内联探测（保持入口独立、不 source `skills/`）；`worktree_merge_check._machine_pointer` 与 `check_declaration_keys.py` 改用既有的 `declaration_root.detect`（规则唯一权威不变）；同步改相关 docstring / 报错文案。
3. **守卫去重**：删除 `check_skill_contracts.py` 的三份重复常量与三份重复 `host_dirs()`（行为不变）。
4. **文档与上下文**：`openspec/config.yaml` 的 context 改述为「本仓自用面 = `.dsh`；`.opencode` 仅在目标项目装 opencode 时存在」；`norms/AGENTS-deploy.md` 中「本地工作树由 OpenCode 创建/管理」泛化为宿主无关表述（opencode 走 API、dsh 为 git 原生）；`cli/README.md` 补一条**源码与全局 `and` 解耦**的操作说明（改了 `cli/` 必须重新构建/安装才生效，`--repo` 只喂内容）。
5. **init 的宿主选择显式化**：`--target` 缺省不再无条件取 `opencode`，改为解析顺序「目标目录已有宿主面 → 沿用；否则探测本机已安装宿主；都不成立 → 报错要求显式指定」。
6. **换宿主 fail-closed**：`init` 探测到目标目录已存在**另一个宿主**的声明面时 [必须] 拒绝并给出两条指引（删旧面后重装 / 后续 `and switch`），[禁止] 产出双声明面。

**非目标（明确保留）**：

- **不删产品侧 opencode 兼容**：`cli/src/opencode.ts`、`hosts.ts` 的 opencode profile、`worktree_inventory` 的 `opencode db/API/CLI` 读面、`and init/update --target opencode` 能力全部保留；本仓只是不再生成 opencode 装配产物。
- **不新增 `and switch` 动词**：换宿主本轮只做「拒绝 + 指引」（fail-closed 防护），一键切换留待后续 change（记入已知问题表）。
- 不改机器声明面的内容（`active`/`101.env`/`115.env` 原样迁移）。

**行为变更（注意）**：`and init` 在「未传 `--target` 且本机无可探测宿主」时将由「静默装 opencode 面」变为**报错要求显式指定** —— 对依赖旧缺省值的脚本是 **BREAKING**；`and update` 的缺省语义（遍历 manifest 中全部宿主）不变。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`——迁移装配产物与路径探测，无 spec 级行为变化。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 装配面 | `.opencode/` 删除（234 文件）；`.dsh/` 新增 `andops.yaml`、`machines/`（3 文件）、`.andops-manifest.json` | 约 234 删 / 6 增 |
| 入口 | `deploy/deploy.sh`（机器指针与 env 路径 2 行 + 注释） | 1 文件 |
| 共享引擎 | `skills/_shared/worktree_merge_check.py`（`_machine_pointer` + 5 处文案） | 1 文件 |
| 守卫 | `check_declaration_keys.py`（改走 `declaration_root.detect`）、`check_skill_contracts.py`（删三份重复常量） | 2 文件 |
| 文档 | `openspec/config.yaml`（context 一段）、`norms/AGENTS-deploy.md`（§五 一句泛化）、`cli/README.md`（源码与全局 CLI 解耦说明） | 3 文件 |
| CLI（产品） | `cli/src/args.ts`（target 缺省解析）、`cli/src/commands.ts`（init 的宿主选择与换宿主防护）、`cli/src/version.ts`（0.1.0 → 0.2.0） | 3 文件 |
| CLI 测试 | `cli/test/args.test.mjs`、`cli/test/dsh.test.mjs`、`cli/test/targets.test.mjs` 增「缺省解析 / 换宿主拒绝」用例 | 3 文件 |
| skill 镜像 | `.dsh/skills/` 不动（`local_copy_sync` 此后镜像目标只剩 1 个） | 0 |

判定与协议不变（`declaration_root` 规则、manifest schema 均不动）；**`and init` 的缺省 target 行为变更**对依赖旧缺省值的脚本是 BREAKING（见上）。本仓自用面迁移部分对下游项目无影响。

**风险**：① 迁移必须单提交完成 —— 中途出现 `.opencode/andops.yaml` 与 `.dsh/andops.yaml` 并存会被 `declaration_root` 判「声明面分裂」fail-closed；② `and-env-ready` 的 S0 面要求 `<声明面根>/.andops-manifest.json` 存在，故 `.dsh` 必须补 manifest（手写，理由见 design D3）；③ 树变更使静态/门禁证据指纹失效，需重产。

**上游确认**：多宿主装配模型由 `add-dsh-target`（已归档）确立，`declaration_root` 的「含 andops.yaml 的宿主目录」规则已是规范口径（`skills/_shared/references/base-definition.md` §六）；本 change 是**本仓自用的落地对齐**，不新立机制。
