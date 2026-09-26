## Why

B3a 已把「默认值与规范分离」立为要求（`norm-layer-model`）：可迭代默认值（工具版本、默认目录结构）SHALL 集中在 `agents-defaults.yaml`，规范 SHALL NOT 在规则正文中写死某一种目录结构。但该要求**尚未执行**：

- `AGENTS-java.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-go.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-python.md` 各自内联目录 / 包结构树。
- `AGENTS-java.md §4.1`（DDD 四层 `interfaces/application/domain/infrastructure`）与 `AGENTS-java-spring-cloud.md §2.2`（分层 `controller/service/repository/model`）各写一套、**互相冲突**，且 spring-cloud 只声明「必须同时遵守」、无裁决。
- 示例包名 `com.company` 焊在规范里。

按「任何信息全局唯一」原则，结构是**默认推荐**，应只有一处（配置）；冲突因此从设计上不存在，无需「父默认 + 专项覆盖」条款。

## What Changes

- `agents-defaults.yaml` 的 `layout` 增补各语言**完整结构（含目录树）**，并加 Java 包基线名 `base_package`。
- 6 个语言规范删除内联结构树，改为指针「结构见 `./agents-defaults.yaml`」；保留**规则/原则**（如依赖方向、命名风格）。
- `AGENTS-java-spring-cloud.md` 的包结构作为 **Java 默认的微服务变体**归入配置，不再另立冲突结构。
- 示例包名 `com.company` → `com.tech`（作为配置默认值）。

## Capabilities

（无——纯合规 / 重构，既有 `norm-layer-model` 要求已覆盖，无 spec 行为变化）

## Impact

- 修改：`agents-defaults.yaml`、`AGENTS-java.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-go.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-python.md`
- 不修改主 spec（既有「默认值与规范分离」要求已覆盖）
- 不修改任何代码
