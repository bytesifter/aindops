# Design

## Context

`cli/` 是随 npm 分发的自举安装器，运行时只做文件系统与 git 操作，没有依赖 Node 24+ 新特性的代码。当前 `engines: >=18` 与 devDeps（TypeScript 5.5 / @types/node 22）都是 2026 年前的标准；本机与仓库默认工具链已在 Node 24 / TypeScript 7 一侧。已实现升级并全量验证：`npm test` 125 项通过。

## Goals / Non-Goals

**Goals:**

- `engines.node` 只声明仍在维护的下限（≥22），不再允许 EOL 运行时。
- TypeScript 升到现行 major 7.x，`@types/node` 与当前 LTS 对齐；锁文件同版本面。
- 构建与 125 项 CLI 测试全绿；README 明示运行时要求。

**Non-Goals:**

- 不把下限提到 24 或 26（安装器无 24-only 依赖；≥22 同时覆盖 22 / 24 两条维护线）。
- 不改 `norms/agents-defaults.yaml` 的 toolchain 兜底（项目声明优先；本包是独立分发物）。
- 不重构 CLI 源码以适配 TS 7 的更严格检查（本次只补 `types` 声明，源码零改动）。

## Decisions

### D1 `engines.node = ">=22"`

Node 22 在 2026-12 处于维护 LTS（2027-04 退役），Node 24 为 current LTS。安装器无 24-only API，声明 ≥22 既不把 24 用户挡在外面，也不再允许 18 / 20 这类已 EOL / 临近退役的运行时。**备选**：`>=24`（更严）——会把仍受支持的 22 项目排除，且与本包「随项目 git 走、广泛接入」的定位不符。

### D2 devDeps 升 `typescript ^7.0.2` + `@types/node ^24.19.4`

TypeScript 7 是现行 major；`@types/node` 24 与 LTS 对齐。**备选**：停在 5.9.x（最小风险）——但 F-156 指出的正是「低于现行 major」，停在 5.x 只是把债务换了个数字。

### D3 `tsconfig.json` 显式 `"types": ["node"]`

TypeScript 7 下不加此声明时 `node:fs` / `node:path` / `process` / `NodeJS` 全局类型全部不可见（实测 build 失败 20+ 条 TS2591 / TS2503）。显式声明是 TS7 的正确接线，且比把 `@types/node` 内容写进 `include` 更窄。**备选**：回退 TS 5.9——放弃（见 D2）。

## Risks / Trade-offs

- **TS7 更严格**：本次源码零改动即通过 build + 125 测试，风险已实测收敛；后续新增代码可能遇到更严规则，属正常升级成本。
- **engines 非硬阻断**：npm 对 `engines` 只 warning；README 明示 + CI/文档约束是补充手段，不另造运行时守卫（本 change 不扩范围）。
- **锁文件体积**：`npm install` 重生成 lock，diff 会较大；只含 typescript / @types/node 两条依赖树的版本位移。
