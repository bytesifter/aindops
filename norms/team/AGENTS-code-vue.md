# Vue（TypeScript）代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**团队层**（团队约定，团队可整份改，项目可声明特例）；父规则（跨语言通用 / 注释原则）见 `./AGENTS-code.md`；加载条件：命中该语言栈。
> 类型：**规范正文**

- 版本接线：同 `./AGENTS-code-ts.md`（`package.json` / `bun.lock`；未声明取 `toolchain.typescript` 与 `toolchain.bun`）
- 遵循 Vue 官方 Style Guide（https://vuejs.org/style-guide/）
- [必须] 功能自治目录组织：页面 / 组件 / composable / store 同居；纯 UI 且跨功能组件放 `shared/`
- [必须] Composition API + `<script setup lang="ts">`（[禁止] Options API）；状态管理统一 Pinia（[禁止] Vuex）
- [必须] 组件样式默认 `scoped`；单个 `.vue` 文件超过 300 行[必须]拆分为子组件或 composable
- 静态检查工具：同 `./AGENTS-code-ts.md`（另加 `eslint-plugin-vue`）；推荐命令 `bunx eslint . && bunx prettier --check . && vue-tsc --noEmit`
- 项目结构 / 文件命名默认见 `./norms/agents-defaults.yaml` 的 `layout.typescript-vue`

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
