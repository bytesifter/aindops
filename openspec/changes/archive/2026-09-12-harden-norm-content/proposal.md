## Why

规范体系自身**没有守「事实纪律」**：正文混入了未核实的外部事实断言（openspec v1.7 行为、Nacos 配置键名、lark-cli 命令、bun test 能力），以及未声明运行环境的示例（Unix heredoc）。规范是给人和 AI 的**执行依据**，一条未核实的硬断言比不写更危险——会被照做，出错还理直气壮「规范这么写的」。

同时，语言规范里还残留一批**确凿硬错**（章号错位、捕获错异常类、初始化命令与目标不符、术语冲突等），从未被任何检查拦下。

本 change 给规范立「准入闸门」元规则，并一次性清理已混入的存疑内容与硬错，另加可自动化校验。

## What Changes

- `norm-layer-model` 新增「规范事实纪律（准入闸门）」：规范正文只收 ① 约定性规则、② **已核实**的事实性断言；未核实的事实断言不得作为规则，确需保留只能作「示例」并标「未验证」；会迭代的值走 `agents-defaults.yaml`；环境相关示例须标平台。
- `AGENTS.md` §六 元规则新增对应条目。
- **清理 5 条存疑**（核实→改 / 删 / 降为带标注示例）：openspec v1.7 论断、Nacos `health-check-*` 键名、lark-cli 具体命令、bun test 与 Vue、go heredoc 平台。
- **修 8 条确凿硬错**：
  1. `AGENTS-java.md` 章号错位（`## 六` 下是 `### 7.x`，`## 七` 下是 `### 8.x`）
  2. `AGENTS-java.md` ↔ `AGENTS-java-spring-cloud.md` 的 VO 术语冲突
  3. `AGENTS-java-spring-cloud.md` 校验异常处理器用错异常类（`ValidationException` → `MethodArgumentNotValidException`/`ConstraintViolationException`）
  4. `AGENTS-java-spring-cloud.md` 「Gradle 多模块初始化」命令与目标不符
  5. `AGENTS-java-spring-cloud.md` `bootstrap.yml` 模板过时（Spring Cloud 2020.0+ 默认关闭 bootstrap）
  6. `AGENTS-go.md:39` 命令表语句不完整
  7. `AGENTS-ts-vue.md` composable 命名三处矛盾（驼峰 vs kebab）
  8. `AGENTS-feishu.md` 「CRITICAL」中英夹杂
- **校验机制**：扩展 `.githooks/check-spec-consistency.sh`，加可机器检查的项（中英夹杂词表、章号连续性、`未验证` 标注提示等）。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
- `norm-layer-model`: 新增「规范事实纪律（准入闸门）」——规范正文的准入标准。

## Impact

- 修改规范文件：`AGENTS.md`、`AGENTS-openspec.md`、`AGENTS-java.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-go.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-feishu.md`
- 修改仓库校验：`.githooks/check-spec-consistency.sh`
- 修改主 spec：`norm-layer-model`
- 核实动作需外部源（openspec CLI / spring-cloud-alibaba 文档 / bun 文档），核实不了则删除或标「未验证」
- 不修改任何代码
