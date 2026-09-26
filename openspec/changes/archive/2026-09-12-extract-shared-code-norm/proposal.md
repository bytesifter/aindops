## Why

`AGENTS-java.md` / `AGENTS-ts.md` / `AGENTS-python.md` / `AGENTS-go.md` 各自都有一段几乎同名的「代码风格与质量」，内容大量重复：命名原则、常量与魔法数字、错误处理、文档注释原则、测试、避免过度嵌套等，只是换了语言的形式（Javadoc / JSDoc / docstring / godoc）。同一规则抄四份，改一处必漏三处。

应把**跨语言通用的代码规范**合成一个 `AGENTS-code.md`，各语言规范只留「方言」（该语言特有的工具链与语法生态），通用段以指针引用。

## What Changes

- 新增 `AGENTS-code.md`（程序项目层）：承载跨语言通用代码规范。
- 精简语言规范：`AGENTS-java.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-python.md`、`AGENTS-go.md`、`AGENTS-java-spring-cloud.md` 删除通用段正文，改为指针 `./AGENTS-code.md`，只保留语言特有内容。
- `AGENTS.md` 路由表在程序项目层登记 `AGENTS-code.md`。
- `norm-layer-model` 新增「共享通用与语言方言分离」要求。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
- `norm-layer-model`: 新增「共享通用与语言方言分离」——跨语言通用代码规范归 `AGENTS-code.md`，语言文件只留方言。

## Impact

- 新增文件：`AGENTS-code.md`
- 修改规范文件：`AGENTS-java.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-python.md`、`AGENTS-go.md`、`AGENTS.md`
- 修改主 spec：`norm-layer-model`
- 依赖：`introduce-defaults-config` 先落地更顺（版本/结构已移出后，语言文件更薄）；但两 change 可独立进行
- 不修改任何代码
