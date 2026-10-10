# Proposal

## Why

AndOps 的 skill 在**执行机**上运行需要 POSIX shell（`bash` 等），但"执行环境"今天**没有任何声明面**——每个 skill 各自按名字探测（`bash` 一旦落到 Windows 的 WSL 存根就误判为「无运行时」）。后果已在 `myagent` 上显现：迭代多轮、`and-qualify` / `and-admit` 每次把环境层记「未执行」，部署从未真正触发，却无任何环节预警。

根因之一是本该**统一**的东西被下放到各 skill 各探一次：探测方式、失败处置、措辞都不统一。需要一个**声明式**的执行环境解析——由 `and-doctor` 统一配置 / 检测，落 `.opencode` 本地面，各 skill **只读不探**。

## What Changes

- **新增执行环境声明面（R1）**：`.opencode/exec-env.local.env`——**per-person、gitignored（不入库）**；单键声明"跑 POSIX 脚本的命令"（`POSIX_SHELL`）；**缺失回退 `bash`**（= 现有行为，非破坏）。
- **`and-doctor` 扩为「配置 + 检测」**：新增该面的只读自检（存在 / 合法 / 自洽）与智能修复（探测候选 → 用户选 → 写入该本地面）。
- **统一读取契约**：需要 POSIX shell 的 skill [必须] 读声明面并按声明执行，[禁止] 各自按名探测；契约落共享基础定义。
- **边界重划**：`and-doctor` 现有「[禁止] 判运行时 / 执行前置」措辞**重划**——**A（部署运行时 / 环境就绪）** 仍归 ops 三件套 / `and-machine`（保持禁止）；**B（执行环境能力）** 纳入配置层，以**声明**（非运行态判定）承载。
- **机械前置**：`.gitignore` 增 `.opencode/exec-env.local.env` 条目。
- **Non-goals**：不改 A（部署环境就绪判定）、不碰 `and-machine` 机器域、不改 `deploy/*` 实现、不动 `and-release` 占位。

## Capabilities

### New Capabilities

- `exec-env`: 执行环境声明的定义（落点 / 格式 / 键）、解析与回退、跨 skill 的读取契约。

### Modified Capabilities

- `and-doctor`: 作用对象新增「执行环境配置面」；新增该面的诊断与智能修复；边界重划（A 禁 / B 作为声明纳入）。

## Impact

- `skills/and-doctor/`（`SKILL.md` + `references/doctor-standards.md` + `scripts/checks/check.sh`）
- `skills/_shared/references/base-definition.md`（共享读取契约）
- `.gitignore`（新增本地面条目）
- `docs/ops-skills-manual.md`（skill 一览 / 要点）
- `norms/AGENTS-deploy.md` §七③（「无运行时」措辞对齐为能力 / 声明口径）
- `skills/and-qualify/references/verify-standards.md` §七③（去复述，改指针）
