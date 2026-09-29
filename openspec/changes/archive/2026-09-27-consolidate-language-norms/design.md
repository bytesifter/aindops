# Design

## Context

程序项目层 9 个规范文件约 2000 行，其中 6 个语言/框架规范（java 298 / java-spring-cloud 318 / ts 298 / ts-vue 283 / python 175 / go 262）主体复述官方标准，重叠 65-75%；`AGENTS-code.md`（44 行）已是极简样板，`AGENTS-comments.md`（167 行）、`AGENTS-docs.md`（161 行）重叠约 50-60%。动机与变更范围见 proposal.md。

引用面已全量查明：`AGENTS.md` §二 路由表（9 行）、`AGENTS-project.md`（§4.1/§4.2/§7.1 示例与映射表、尾部参考规范）、`AGENTS-comments.md` §六 注释格式索引、语言间交叉引用（ts↔vue、java↔spring-cloud、各语言→code/comments）、`AGENTS-docs.md`（→comments）、`AGENTS-openspec.md`（→docs）。cli 模板与 skill 均只经根 `AGENTS.md` 定位，不受影响。

## Goals / Non-Goals

**Goals:**

- 程序项目层 9 文件 → 2 文件（`AGENTS-code.md` 重组 + `AGENTS-docs.md` 保留），总行数约 2000 → 约 300
- 语言规范「引用化」：每个语言一节 = 官方/开源标准一句引用 + 团队特有增量几条
- **全量保留团队特有增量**（工具链强制、禁令、框架 API 选择、DDD 约定）——规范价值不可丢
- 同步更新全部引用点，无失效路径

**Non-Goals:**

- 不改横切层 / 文档项目层 / 触发层文件（language / notebook / article / feishu / openspec / project 主体）
- 不改 `agents-defaults.yaml`（layout.* 结构默认值，非规范正文）
- 不改任何 skill 逻辑与 cli 模板
- 不新增/修改行为 spec（skip_specs）

## Decisions

### D1 合并形态：9 → 2

`AGENTS-code.md` 重组为三段结构：

```markdown
# AGENTS-code.md 程序代码规范
## 一、跨语言通用        (原 AGENTS-code.md 44 行, 微调)
## 二、注释原则          (原 AGENTS-comments.md 主体: 核心原则/禁止模式/标记格式/AI 策略)
## 三、各语言小节        (原 6 个语言文件, 每语言一节)
   ### TypeScript      (原 AGENTS-ts.md)
   ### Vue (TS)        (原 AGENTS-ts-vue.md)
   ### Java            (原 AGENTS-java.md)
   ### Java Spring Cloud (原 AGENTS-java-spring-cloud.md)
   ### Python          (原 AGENTS-python.md)
   ### Go              (原 AGENTS-go.md)
```

`AGENTS-docs.md` 保留不动（文档编写 + 变更-文档映射是独立主题，且被 openspec/notebook 引用）。

**备选**：语言 6 个并成独立 `AGENTS-lang.md`——否决（文件数仍多，且「语言规范」本就是 code 主题的子域，并入 code 语义自洽）。

### D2 引用化映射（语言小节 = 官方一句 + 增量）

| 语言 | 引用权威源 | 保留的团队增量 |
|---|---|---|
| TypeScript | TS 官方文档 + ESLint/Prettier | Bun 强制（禁 npm/pnpm/yarn）、strict 强制、@/ 别名、JSDoc 中文要求 |
| Vue | Vue 官方 Style Guide | 功能自治目录、Composition API + script setup 强制、Pinia（禁 Vuex）、scoped、300 行约束 |
| Java | Google Java Style Guide + Effective Java | Gradle 强制（禁 Maven）、阿里云镜像仓库、DDD 四层包结构约定 |
| Spring Cloud | Spring / Spring Cloud Alibaba 官方 | @ConfigurationProperties（禁散落 @Value）、OpenFeign 强制、Result\<T\> 统一返回体、Data ID 命名 |
| Python | PEP 8 / PEP 517 / Google Python Style Guide | uv 强制（禁 pip）、src-layout、禁止 print 代替 logging、单一真相来源、敏感字段统一管理 |
| Go | Go 官方 + Effective Go | golangci-lint、禁止第三方测试框架、cmd/internal/pkg 布局（官方推荐，保留为强制） |

### D3 删除判据（三删三留）

- **删**：复述官方/开源标准的内容（命名大小写表、Javadoc/JSDoc/docstring/godoc 格式、strict/ESM、gofmt、PEP 8 细则）→ 替换为一行引用 + 链接
- **删**：工具已强制的配置（ESLint/Prettier/tsc/black/ruff 配置块）→ 工具是执行者，规范写一遍必过期
- **删**：教程/初始化示例（`bun create`、`gradle init`、`go mod init` 等 §五/§六 内容）→ README 职责，移出规范
- **留**：工具链强制选择、特定禁令、框架 API 选择、团队命名/结构约定、DDD 分层约定
- **留**：跨语言通用（原 code 44 行）与注释原则（原 comments）的核心规则——无单一权威开源可引用，且是抽取型 skill 的判据来源

### D4 引用更新面（合并后必须同步）

| 位置 | 改动 |
|---|---|
| `AGENTS.md` §二 程序项目层 | 9 行 → 2 行（code / docs） |
| `AGENTS-project.md` §4.2 映射表 | 「构建配置 → 语言规范文件」→「构建配置 → code 文件内语言小节」 |
| `AGENTS-project.md` §4.1 / §7.1 / 尾部参考规范 | 路径更新 |
| `AGENTS-comments.md` §六 索引表 | 变为 code 文件 §二 内部引用（文件删除，索引并入 code §三 各语言小节注释格式一句） |
| 各语言小节间交叉引用 | 同一文件内小节引用（`§三.1` 等） |
| `AGENTS-docs.md` / `AGENTS-openspec.md` → comments/docs | 更新为 code / docs 路径 |

### D5 版本与元数据

- `AGENTS-code.md` 版本重算（v1.0 起步，标注重构日期 2026-09-27）
- 被删除的 7 个文件不保留占位（路由表删除即完成交接）；历史版本由 git 追溯

## Risks / Trade-offs

- **[风险] 合并时团队增量被误删** → 对策：tasks 按语言逐一迁移并核对保留清单（D2 表为核对基准），每个语言任务含「增量保留核对」验证项
- **[风险] 引用路径失效** → 对策：tasks 末尾全量 grep 验证 norms/ 内无指向已删除文件的路径
- **[风险] 文件合并导致单文件过长** → 对策：语言小节保持极简（每节 ≤ 15 行），目标总长 ~200-300 行，超限即拆回独立文件（回退触发器）
- **[风险] 审计类 skill 的文档模型校验受影响**（and-design-system-audit / and-norm-audit 运行时抽取文档类型） → 缓解：skill 均为运行时经根 AGENTS.md 定位抽取，不写死文件名；合并后文档类型从「9 个规范文件」变为「2 个规范文件 + 多小节」，抽取逻辑天然兼容

## Migration Plan

纯文档重构：重组 `AGENTS-code.md`、删除 7 文件、更新路由表与引用。落地验证：`openspec validate --all` 全绿 + 全量 grep 无失效路径 + `and-norm-audit` 对合并后体系抽查通过。无部署/回滚。

## Open Questions

无。
