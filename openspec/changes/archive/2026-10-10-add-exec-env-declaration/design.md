# Design

## Context

见 `proposal.md - Why`。设计所需现状（本轮已核对）：

- `and-doctor` 诊断面 = 工具面/漂移、指针面、声明面（`active` / `env`）、机器声明面；能力 = 只读自检 + 智能修复（写 `.opencode` 声明，白名单两文件）。见 `skills/and-doctor/references/doctor-standards.md`。
- 执行环境（本机 shell）**无声明面、无主**：各 skill 按名探测（`SKILL.md` 的 `metadata.requires.bins`）；ops 三件套本只需 ssh，却因措辞与裸 `bash` 探测被判「无运行时」（`norms/AGENTS-deploy.md` §七③、`skills/and-qualify/references/verify-standards.md` §七③）。
- 既有 per-person 约定：`*.local.env` = gitignored（`.opencode/machines/*.local.env`、`deploy/envs/*.local.env`）。
- `and init/update` 是**机械**动作（`cli/src/opencode.ts`：`deployDeclaration` 只 scaffold + 回填空键，`deployMachinesFace` 只建目录，均不探测）。
- `2026-10-10-refine-and-doctor` 曾把原 L5（执行前置）/ L6（运行时）移出 `and-doctor`，理由「不判运行态」；`and-doctor` 的边界文本残留「[禁止] 判运行时 / 执行前置」。

## Goals / Non-Goals

**Goals:**

- 执行环境**声明化**：一处声明、各 skill 只读不探。
- 声明**不入库**（本机解析），不把机器事实带进共享仓。
- `and-doctor` 扩为「配置 + 检测」，**探测收敛到单一处**。
- 边界文本消歧：A（部署运行时）与 B（执行环境）分开。

**Non-Goals:**

- 不改 A（部署环境就绪判定；仍归 ops 三件套 / `and-machine`）。
- 不动机器域（`and-machine`）、不改 `deploy/*` 实现、不动 `and-release`。
- 不引入能力映射（ssh / python 等逐项覆盖）——见 Open Questions。

## Decisions

### D1 落点：R1 本地面（不入库）

执行环境声明落 `.opencode/exec-env.local.env`（per-person、gitignored）。

- **理由**：值机器特有（如 "D:/Program Files/Git/bin/bash.exe"），入库即"本机定制化"污染共享仓；`.local.env` 是既有 per-person 模式。
- **备选**：R2 入库（否决：污染仓库）；R3 仅语义缺省 + 运行期解析（否决：仍要一处解析，"缺省"表达力不足）。

### D2 粒度：单启动器

单键 `POSIX_SHELL`（"运行 POSIX 脚本的命令"），缺失回退 `bash`。

- **理由**：用户原话"确认 bash 用什么"；最小、够用；ssh / python / git 仍按 PATH。
- **备选**：能力映射（`shell.posix` / `ssh` / `python`…）。**后置**为 Open Question（当前无证据需要）。

### D3 owner：`and-doctor`（配置 + 检测）；探测只在单一处

`and-doctor` 新增该面：只读自检（存在 / 合法 / 自洽）+ 智能修复（探测候选 → 用户选 → 写本地面）。**探测只发生在此**，各 skill 只读。

- **理由**：`and-doctor` 已是配置层"诊断 + 智能修复"唯一入口；探测=智能层行为，不该下放各 skill。
- **备选**：放 CLI（否决：CLI 是确定性机械层，探测是环境相关、非确定；且会变"平台探测专家"）；放各 skill（否决：正是"各自玩"的病根）。
- **两段式**：本 change **不**要求 CLI 出骨架（本地面是 per-person，不入库，CLI 无既有职责）；`and-doctor` 自足创建。CLI 侧机械保证 gitignore 条目**后置**（Open Question）。

### D4 边界重划：A 禁 / B 作为「声明」纳入

`and-doctor` 文本"判运行时 / 执行前置"重划为：**A（部署运行时 / 环境就绪）** 保持禁止（归 ops / `and-machine`）；**B（执行环境能力）** 纳入配置层，以**声明**承载——`and-doctor` 写/诊**声明**，[禁止] 判其运行态。

- **理由**：与 `refine-and-doctor` 的「不判运行态」不冲突（声明 ≠ 状态）；与 `env` 声明同构（不可推断事实 → 声明）。
- **术语**：统一用「执行环境 / `exec-env`」，**避开 "runtime"**（已被部署运行时占用）。

### D5 读取契约落共享基础定义

"读声明、不按名探测"的契约落 `skills/_shared/references/base-definition.md`（共享裁决依据），各 skill 指针引用。

## Risks / Trade-offs

- [本机值误入库] → `.gitignore` 增条目 + 自检该面时校验已被忽略。
- [探测者自举] `and-doctor` 的 `check.sh` 本身是 bash，无法诊断"缺 bash"。[风险] → 检查器改跑在更可移植基底（Python）；过渡期：声明缺失时回退 `bash`，`and-doctor` 仍可用。
- [单键不足以覆盖 ssh] Git Bash 的 `ssh` 实测静默失败。[风险] → 记入 Open Questions，必要时升级为能力映射（非破坏：新键可选）。
- [格式不一] 本地面用 `.env`（与 `machines/*.local.env` 一致），非 `andops.yaml`。[权衡] → 保持既有 `.local.env` 约定，读方按 KEY=VALUE 解析。

## Migration Plan

- 非破坏：缺声明 = 回退 `bash` = 现行为。
- 落地面：`skills/and-doctor/`（`SKILL.md` + `references/doctor-standards.md` + `scripts/checks/check.sh`）、`skills/_shared/references/base-definition.md`、`.gitignore`、`docs/ops-skills-manual.md`、`norms/AGENTS-deploy.md` §七③、`skills/and-qualify/references/verify-standards.md` §七③。
- 回滚：`git revert`（文本 + 新增本地面，无数据迁移）。

## Open Questions

- **能力映射粒度**：是否需把 `ssh` / `python` 也纳入声明（覆盖 PATH 不可靠场景）？当前无证据，可后置。
- **CLI 机械保证 gitignore**：是否让 `and init/update` 幂等补 `.opencode/exec-env.local.env` 的 ignore 条目？本 change 只落仓级条目，CLI 侧后置。
- **`ssh` 通道**：Git Bash `ssh` 静默失败是否需在声明面另开一项？待更多样本。
