# Proposal

## Why

CLI 自举安装器 `cli/package.json` 的运行时基线声明允许已 EOL 的 Node 18：

- `engines: ">=18"` —— Node 18 已于 2025-04 EOL，2026-12 在维护的只有 20 / 22 / 24 系；声明口径与运行时支持现实不符，且差距随 Node 发布节奏缓慢扩大（F-156）。
- `devDependencies.typescript: "^5.5.0"` 与 `@types/node: "^22.0.0"` 低于现行 major（`norms/agents-defaults.yaml` toolchain 兜底为 typescript 7.x / node 26.x，仅作对照）。

按 `engines` 可在无安全补丁的 EOL 运行时上声明并安装（npm 仅 warning 不阻断）；新接入项目若按声明装 Node 18 即带病运行。

## What Changes

- `cli/package.json`：`engines.node` 提至 `>=22`；`typescript` 升 `^7.0.2`、`@types/node` 升 `^24.19.4`（与当前 LTS 对齐）。
- `cli/tsconfig.json`：显式 `"types": ["node"]`。TypeScript 7 不再默认把 `@types/node` 注入全局类型面，缺此声明时 `node:fs` / `process` / `NodeJS` 全部报错。
- `cli/package-lock.json`：随升级重新生成（锁文件与 `package.json` 同版本面）。
- `cli/README.md`：安装章补一行「环境要求：Node.js ≥ 22」。
- 验收：`npm test` 全绿（125 项），`npm run build` 通过。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；本 change 为包声明与构建配置修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，CLI 行为契约不变。）

## Impact

- `cli/package.json`、`cli/package-lock.json`、`cli/tsconfig.json`、`cli/README.md`。
- 运行时要求变化：Node 22+；对现有用户的可观测影响 = 低于 22 的运行时安装后由 npm engines 检查告警（非硬阻断），README 明示要求。
- 无 skill / norms / docs 面改动；`norms/agents-defaults.yaml` 的 toolchain 兜底值不动（项目声明优先，本包按 `>=22` 下限）。

## 触碰路径

```text
cli/package.json
cli/package-lock.json
cli/tsconfig.json
cli/README.md
```
