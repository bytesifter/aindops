# TypeScript（TS）代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**默认值层**（AndOps 出默认、项目可覆盖；覆盖公式见根 `AGENTS.md` §二）；父规则（跨语言通用 / 注释原则）见 `norms/core/AGENTS-code.md`（项目经根 `AGENTS.md` 指针回读）。

- 版本接线：`package.json`（`engines`）/ `bun.lock`；未声明取 `toolchain.typescript` 与 `toolchain.bun`
- 代码风格 / 命名 / 类型系统遵循 TypeScript 官方规范 + ESLint / Prettier 社区标准（https://www.typescriptlang.org/docs/ · https://eslint.org/）
- [必须] **包管理器**统一 Bun（[禁止] npm / pnpm / yarn）；tsconfig [必须]开启 `strict`
- Bun 在此仅指**包管理器与运行时**；**测试运行器**是独立决策，见 `./norms/core/AGENTS-test.md` §五
- [推荐] 使用 `@/` 路径别名映射 `src/`，避免深层相对路径
- [必须] 依赖安装经 npm 加速镜像源（如 `https://registry.npmmirror.com`），[禁止] 默认直连 `registry.npmjs.org`
- 注释格式：JSDoc（`/** ... */`，`@param` / `@returns`），原则见 §二
- 静态检查工具：`eslint`（含 `@typescript-eslint`）+ `prettier`；推荐命令 `bunx eslint . && bunx prettier --check .`
- 项目结构 / 文件命名默认见 `./norms/defaults/agents-defaults.yaml` 的 `layout.typescript`

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
