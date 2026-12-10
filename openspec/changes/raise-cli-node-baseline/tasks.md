# Tasks

## 1. CLI 运行时基线与工具链升级（F-156）

- [x] 1.1 编写测试：`cli/test/baseline.test.mjs` 断言 `engines.node = ">=22"`、devDeps major（typescript ≥ 7 / @types/node ≥ 24）、README 含「Node.js ≥ 22」
- [x] 1.2 实现：`cli/package.json` 更新 `engines.node`、`devDependencies`，并把 baseline 测试接入 `npm test`
- [x] 1.3 实现：`cli/tsconfig.json` 显式 `"types": ["node"]`（TypeScript 7 不再默认注入 `@types/node`）
- [x] 1.4 实现：`npm install` 重生成 `cli/package-lock.json`
- [x] 1.5 实现：`cli/README.md` 安装章补「环境要求：Node.js ≥ 22」

## 2. 回归与文档影响

- [x] 2.1 回归：`npm test` 全绿（128 项，含新增基线测试）；`npm run build` 通过
- [x] 2.2 文档影响分析：`docs/` 无 Node 版本声明，`cli/README.md` 已补要求行，无其他文档改动
