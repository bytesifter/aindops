## Why

语言规范把**会过期的工具版本**和**项目各异的目录结构**写死在规则里，导致：

- 版本过时快：`go.md` 写「必须 Go 1.21」（已 EOL）、`java.md` 写「Java 11+」（与同文件 `record` Java 16+ 自相矛盾）、`ts.md` 写「必须 TS 5.0+」、`python.md` 写「必须 3.10+」——每过期一次就得改规范。
- 结构冲突：`ts.md:11`「所有 TS 项目统一扁平、无需嵌套」与 `ts-vue.md:11`「强制功能嵌套」直接打架；`ts.md:11` 与 `ts.md:27` 自相矛盾。

根因：**「不变的规范」和「会变的默认值」混在一起**。应把默认值抽到独立配置文件，规范只引用它——规范稳定，默认值可迭代。

## What Changes

- 新增 `agents-defaults.yaml`（仓库根）：各语言**最新稳定版**工具版本 + 各类型**默认目录结构**；作为「默认值」唯一来源。
- 规范去版本号：`AGENTS-go.md` / `AGENTS-java.md` / `AGENTS-ts.md` / `AGENTS-python.md` 删除内联工具版本，改为引用配置文件（并顺带解掉 Java 11 vs 16 的矛盾）。
- 结构默认化：`AGENTS-ts.md` / `AGENTS-python.md` / `AGENTS-go.md` / `AGENTS-java.md` 的目录结构从「必须/统一」改为「默认见配置、项目可调整」；TS 与 Vue 的结构统一由默认值表达，冲突消失。
- 修 `AGENTS-ts.md` 内部矛盾（`:11` 扁平 vs `:27` 可嵌套）→ 统一为「默认结构见配置」。
- 仓库白名单放行 `agents-defaults.yaml`（`.gitignore` + `.githooks/pre-commit` 的 `ALLOWED_PATTERNS`）。
- `AGENTS.md` 登记默认值配置的引用位置。
- `norm-layer-model` 新增「默认值与规范分离」要求。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
- `norm-layer-model`: 新增「默认值与规范分离」——可迭代默认值集中在配置文件，规范只引用不写死。

## Impact

- 新增文件：`agents-defaults.yaml`
- 修改规范文件：`AGENTS-go.md`、`AGENTS-java.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-python.md`、`AGENTS.md`
- 修改仓库配置：`.gitignore`、`.githooks/pre-commit`
- 修改主 spec：`norm-layer-model`
- 不含：共享规范提炼与语言文件瘦身（见 `extract-shared-code-norm`）；父子规范通用覆盖通则的其余部分
- 不修改任何代码
