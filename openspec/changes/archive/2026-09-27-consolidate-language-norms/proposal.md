# Proposal

## Why

程序项目层 9 个规范文件（约 2000 行）中，6 个语言/框架规范（java / java-spring-cloud / ts / ts-vue / python / go）主体是**复述官方文档 + 工具配置 + 教程内容**，与开源标准重叠 65-75%——双份维护、工具一升级就过期、且无制度约束阻止膨胀（AGENTS.md §六 元规则只约束「根 AGENTS.md 不得复制权威源」，未约束「AGENTS-*.md 不得复述开源标准」）。团队增量（工具链强制、特定禁令、框架 API 选择）占比小但才是规范真正的价值。

## What Changes

- **合并**：程序项目层 9 个文件 → 2 个
  - `AGENTS-code.md`（重组）：跨语言通用（原 code）+ 注释原则（原 comments 主体）+ 6 个语言小节（原 java/spring-cloud/ts/vue/python/go），约 200 行
  - `AGENTS-docs.md`：保留不动（独立主题：文档编写 + 变更-文档映射）
  - 删除：AGENTS-comments.md、AGENTS-java.md、AGENTS-java-spring-cloud.md、AGENTS-ts.md、AGENTS-ts-vue.md、AGENTS-python.md、AGENTS-go.md
- **引用化**：每个语言小节 = 官方/开源标准一句引用（附链接）+ 团队特有增量几条；删除「复述官方」与「工具已强制」内容，教程/初始化示例移出（README 职责）
- **保留团队特有增量**（规范价值）：工具链强制（Bun/uv/Gradle/golangci-lint）、特定禁令（禁止 print、禁止 Maven/pip）、框架 API 选择（@ConfigurationProperties、Composition API、Pinia、Result\<T\>）、DDD 四层包结构约定
- **同步更新引用**：`AGENTS.md` §二 路由表（程序项目层 9 行 → 2 行）、`AGENTS-project.md` §4.2 规范映射表与示例文本、原 AGENTS-comments.md §六 注释格式索引变为内部引用、语言间交叉引用变为小节引用
- **不改**：`agents-defaults.yaml`（layout.* 结构默认值保留，符合 AGENTS.md §六.5）、横切层/文档项目层/触发层文件、cli 模板、skill 逻辑

## Capabilities

<!-- skip_specs: true —— 纯规范文档重构（合并/瘦身/引用化），不改任何 skill 行为契约；规范内容变更走 skip_specs，符合 AGENTS.md §六.9 -->

### New Capabilities

<!-- 无：不引入新行为能力 -->

### Modified Capabilities

<!-- 无：skill 运行时经根 AGENTS.md 定位规范体系，不写死规范文件名/路径，合并不影响任何 skill 契约 -->

## Impact

- 删除：7 个规范文件（comments + 6 语言）
- 重组：`AGENTS-code.md`（扩为跨语言 + 注释 + 语言小节，版本重算）
- 修改：`AGENTS.md` §二 路由表、`AGENTS-project.md`（§4.2 映射表、§4.1/§7.1 示例、尾部参考规范）
- 不修改：`agents-defaults.yaml`、`AGENTS-docs.md`、横切层/文档项目层/触发层规范、`cli/templates/AGENTS.md.template`、全部 skill
- 外部影响：其他项目若直接引用被删除的 `AGENTS-*.md` 路径会失效——正常用法应经根 AGENTS.md 入口，无影响
