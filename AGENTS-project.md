# AGENTS-project.md 项目类型规范

## 一、项目类型判定

### 1.1 判定流程

LLM 进入目录后，按照以下流程判定项目类型（采用标志文件优先机制）：

```text
进入根目录
    │
    ▼
检查根目录是否存在标志文件（空文件，文件名即标识）
    │
    ├── 有 .pd-config 文件 ──────> 配置项目
    │                              （不再检查构建配置文件）
    │
    ├── 有 .pd-notebook 文件 ────> 文档项目
    │                              （不再检查构建配置文件）
    │
    └── 都没有 ─────────────────> 程序项目
                                   │
                                   ▼
                              检查根目录是否有构建配置文件
                              (build.gradle / build.gradle.kts / package.json
                               / pyproject.toml / go.mod / pom.xml)
                                   │
                                   ├── 有 1 个 ───> 单一项目
                                   ├── 有 0 个 ──> 扫描子目录查找构建配置
                                   │               ├── ≥1 个子项目 ──> 多项目仓库
                                   │               └── 0 个 ──────> 无法识别，报错
                                   └── ≥2 个不同技术栈 ──> 程序错误，报告给人
```

**标志文件优先级高于构建配置文件判定**，避免工具依赖型 `package.json`（如仅含 `@opencode-ai/plugin`）被误判为单一项目（TypeScript）。

**标志文件特性**：
- 空文件，文件名本身就是标识，不承载元信息
- `.pd-` 前缀形成命名空间（pd = project definition），避免与其他工具的标志文件冲突
- 未来可扩展 `.pd-lib`、`.pd-api` 等新类型

**构建配置文件对应关系**：


| 配置文件                            | 语言/技术栈             | 备注                           |
| ----------------------------------- | ----------------------- | ------------------------------ |
| `build.gradle` / `build.gradle.kts` | Java / Kotlin           | Gradle 项目                    |
| `pom.xml`                           | Java                    | Maven 项目（不推荐，提示迁移） |
| `package.json`                      | TypeScript / JavaScript | Bun / npm 项目                 |
| `pyproject.toml`                    | Python                  | uv 项目                        |
| `go.mod`                            | Go                      | Go 模块                        |
| `Cargo.toml`                        | Rust                    | （扩展预留）                   |

### 1.2 多配置冲突处理

如果根目录同时存在两个或以上不同技术栈的构建配置文件（例如 `package.json` + `build.gradle.kts`），判定为**程序错误**，LLM 必须输出以下信息并停止：

```
错误：当前目录检测到多个构建配置文件：
  - package.json（TypeScript）
  - build.gradle.kts（Java）
项目类型无法确定，请确认当前工作目录是否正确。
```

### 1.3 规范选择

根据判定结果选择对应规范：


| 项目类型   | 标志文件        | 行为                                                          |
| ---------- | --------------- | ------------------------------------------------------------- |
| 配置项目   | `.pd-config`    | 应用横切层规范 + 工具层按需                                   |
| 文档项目   | `.pd-notebook`  | 应用横切层规范 + AGENTS-notebook.md + 工具层按需              |
| 单一项目   | 无              | 应用对应语言规范                                              |
| 多项目仓库 | 无              | 应用 ./AGENTS-project.md §四 并报告子项目给人确认             |
| 无法识别   | 无              | 报错退出                                                      |
| 程序错误   | 无              | 报告给人                                                      |

## 二、配置项目规范（.pd-config）

### 2.1 判定信号

根目录存在 `.pd-config` 空文件时，判定为配置项目。

### 2.2 目录结构约束（极简）

配置项目遵守极简约束，**不强制额外结构要求**：

- **必须有 `temp/` 目录**：存放 agents 自动探测等运行中产生的临时文件
- **配置文件不可随便修改**：修改可能导致应用程序启动失败
- **不约束**：根目录文件布局、工具依赖型 `package.json`、子目录结构（`openspec/`、`.opencode/`、`.githooks/` 等都属于工具依赖，无法规定）

### 2.3 加载规范

配置项目加载以下规范：

| 层级     | 规范                                          | 是否必须 |
| -------- | --------------------------------------------- | -------- |
| 横切层   | AGENTS.md, AGENTS-language.md, AGENTS-project.md | 必须     |
| 工具层   | AGENTS-feishu.md, AGENTS-openspec.md          | 按需     |

**不加载**：AGENTS-comments.md、AGENTS-docs.md、各语言规范、AGENTS-notebook.md

## 三、文档项目规范（.pd-notebook）

### 3.1 判定信号

根目录存在 `.pd-notebook` 空文件时，判定为文档项目。

### 3.2 加载规范

文档项目加载以下规范：

| 层级       | 规范                                          | 是否必须 |
| ---------- | --------------------------------------------- | -------- |
| 横切层     | AGENTS.md, AGENTS-language.md, AGENTS-project.md | 必须     |
| 文档项目层 | AGENTS-notebook.md                            | 必须     |
| 工具层     | AGENTS-feishu.md, AGENTS-openspec.md          | 按需     |

**不加载**：AGENTS-comments.md、AGENTS-docs.md、各语言规范

文档项目的目录结构详见 `./AGENTS-notebook.md` §二。

## 四、程序项目规范

### 4.1 单一项目直接进入

根目录无标志文件，且存在一个构建配置文件时，判定为单一项目，直接应用对应语言规范：

```text
根目录发现 build.gradle.kts
-> "检测到 Java 单一项目，应用 ./AGENTS-java.md 规范"
-> 正常执行后续开发流程
```

### 4.2 规范映射


| 检测到                                    | 应用的规范                                       |
| ----------------------------------------- | ------------------------------------------------ |
| `build.gradle.kts` + Nacos 依赖           | ./AGENTS-java.md + ./AGENTS-java-spring-cloud.md |
| `build.gradle.kts`（无 Nacos）            | ./AGENTS-java.md                                 |
| `package.json` + `bun.lock` + `.vue` 文件 | ./AGENTS-ts.md + ./AGENTS-ts-vue.md              |
| `package.json` + `bun.lock`               | ./AGENTS-ts.md                                   |
| `pyproject.toml` + `uv.lock`              | ./AGENTS-python.md                               |
| `go.mod`                                  | ./AGENTS-go.md                                   |

### 4.3 多项目仓库目录结构

多项目仓库推荐使用以下目录结构，按技术栈和应用类型组织：

```text
monorepo-root/
├── services/          # Java 微服务
│   ├── user-svc/
│   ├── order-svc/
│   └── payment-svc/
├── apps/              # 前端/CLI 应用
│   ├── web/           # TypeScript + Vue
│   └── cli/           # Go CLI 工具
├── workers/           # Python 数据处理
│   └── analytics/
├── packages/          # 共享库
│   ├── shared-types/  # TS 共享类型
│   └── common-utils/  # Java 公共工具
└── docs/              # 项目文档
```

- `services/`：Java 后端微服务
- `apps/`：可部署的前端或 CLI 应用
- `workers/`：数据处理/后台任务
- `packages/`：跨项目共享的库

### 4.4 构建命令执行

所有构建命令**在子目录内执行**，即先 `cd` 到子项目目录，再运行业务命令：

```bash
# ✅ 正确：先进入子目录
cd services/user-svc
./gradlew build

# ✅ 正确
cd apps/web
bun run build

# ❌ 禁止：在根目录运行子项目的构建命令
./gradlew build          # 失败：根目录没有 build.gradle
```

### 4.5 LLM 检测流程

LLM 进入多项目仓库根目录后：

1. 扫描所有子目录，统计找到的子项目和对应的技术栈
2. 报告给人确认：

```text
检测到多项目仓库，共发现 3 个子项目：
  - services/user-svc/       (Java + Spring Cloud)
  - services/order-svc/      (Java + Spring Cloud)
  - apps/web/                (TypeScript + Vue)
建议进入对应子目录后操作，或指定要处理的模块。
```

3. 等待用户确认后，进入对应子目录执行开发

### 4.6 跨技术栈注意事项

- 技术栈规范的优先级：子目录检测到的语言规范 > 根级通用规范
- 共享库（packages/）遵循其对应语言的技术栈规范

## 五、通用开发规范

本章节适用所有项目类型（配置/文档/程序），从原 AGENTS-openspec.md 拆解而来。

### 5.1 提交信息规范

- 禁止使用 `temp`、`tmp`、`wip`、`测试`、`优化` 等无语义提交信息
- 格式：`<type>(<scope>): <具体描述>`，type 必须使用 Conventional Commits 规范
- scope 必须是实际变更的模块名或目录名
- 提交信息描述部分应使用中文（开源/公开项目可声明使用英文）
- OpenSpec 产物应使用中文撰写
- 完整语言规则详见 `./AGENTS-language.md`

### 5.2 临时文件管理

- 项目所有临时资源（测试脚本、调试文件、临时配置、日志文件、agents 自动探测等运行中产生的临时文件）统一存放于项目 `temp/` 目录
- 任务收尾、代码提交前**必须**清理临时文件
- 禁止在项目根目录创建临时文件
- 禁止在项目根目录散落临时文件

## 六、程序项目开发流程

本章节仅适用于程序项目，从原 AGENTS-openspec.md 拆解而来。

### 6.1 TDD 原则

每个 OpenSpec 变更的 tasks.md **必须**以功能点为单位，按 TDD 循环顺序排列任务：

| 任务模式 | 说明 | 示例 |
|---------|------|------|
| `编写测试` -> `实现代码` | 同一功能点的测试先于实现 | 登录编写测试 -> 登录实现代码 |
| 测试直接写入 `tests/` | 测试是持久资产，不经过临时目录 | `tests/user-auth.test.ts` |
| 无需改动归类 | 三类任务（代码实现/测试编写/文档更新）通过任务文本关键词自动归类 | `实现`->代码实现、`测试`->测试编写、`文档`->文档更新 |

★ 每项"实现代码"任务完成后**必须**运行对应测试命令确认通过；归档前**必须**运行全量测试确认无回归。

### 6.2 质量门禁（AI Quality Gate）

所有变更在 **openspec-apply-change** 阶段，AI 在输出代码前**必须**通过以下质量检查（替代 pre-commit 等本地检查工具，原 pre-commit 中的 ruff、mypy 等改为 CI 兜底）：

#### 检查项

| 检查类别 | 检查内容 | 失败处理 |
|---------|---------|---------|
| 重复模块检查 | 新建文件前 grep 现有代码是否存在相似功能 | 合并而非新建 |
| 废弃清理 | 新增功能后旧模块应标记废弃或删除 | 补充清理任务 |
| 硬编码路径 | 代码中不包含 `"./data/"`、`"config/"` 等文件系统路径 | 改为 Config Manager 读取 |
| 魔法数字 | 非 0/1/-1 的数字是否有命名常量 | 提取为模块级常量 |
| 提交信息 | 提交信息是否语义化、不包含无意义词 | 拒绝提交，要求重写 |
| 归档一致性（归档前） | `openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致 | 阻止归档，提示先更新 context |
| 归档一致性（归档前） | `openspec/config.yaml` 协议和技术栈描述与当前代码一致 | 阻止归档，提示先更新 config.yaml |
| 测试运行（实现代码时） | 运行对应任务的测试文件，确认新增测试通过 | 排查并解决失败问题后重试 |
| 测试运行（归档前） | 运行项目全量测试命令，确认无新增失败 | 无新增失败即通过；既有失败记录不阻断 |

#### 提交粒度约束

单个任务的代码变更范围**必须**限制在一个关注域内：

| 关注域 | 包含范围 | 禁止混入 |
|-------|---------|---------|
| mcp | server, handler, models | 日志、配置、文档 |
| core | 业务逻辑、索引、搜索 | MCP 协议层、日志 |
| logging | 日志框架 | 业务逻辑、配置管理 |
| config | 配置定义、Config Manager | 日志中间件、业务代码 |
| docs | 文档文件 | 代码变更 |

例：修正 logging 模块时，不应同时改动 pageindex_local.py 的搜索逻辑。

### 6.3 文档产物生命周期流程

程序项目的文档产物沿固定细化链组织，从抽象到具体逐层细化，不跳级、不凭空产生：

```
愿景（docs/roadmap.md）→ 架构（docs/architecture/）→ 技术方案（docs/technical/<topic>/）→ openspec change（proposal/specs/design/tasks）→ 代码
```

- 上层回答「为什么/怎么做对」，下层回答「怎么实现/改了什么」；每层**必须**比上一层更具体
- **升级从最早的愿景开始、逐层向下**：每次升级迭代先更新愿景（docs/roadmap.md 任务），再逐层细化架构与技术方案，**技术文档完成后才生成 openspec change**
- 技术方案层对**升级类 change 为必须层**：升级迭代**必须**生成对应 `docs/technical/<topic>/` 技术文档（README 总览 + 按需拆篇，引用上游架构章节），不得以 change 的 design.md 临时充当

#### change 开工前上游确认

每个 openspec change 开工前**必须**完成上游确认：

| 场景 | 处理 |
|------|------|
| 上游（愿景/架构/技术方案）缺失 | 先补上游文档再开工，不得凭 change 本身兜底上游意图 |
| 上游存在但未随变更同步 | change 的 tasks **必须**包含上游文档同步任务，归档前上游须一致 |
| 常规修正（bugfix 等）无技术方案层 | 允许显式标注「该层不存在」，不作硬性缺失 |

## 七、LLM 工作流与检查清单

### 7.1 项目类型声明

LLM 进入项目后，必须按以下格式声明：

```text
检测到 {项目类型}，{报告内容}
```

**示例：**

- "检测到配置项目，应用横切层规范"
- "检测到文档项目，应用 AGENTS-notebook.md 规范"
- "检测到 Java 单一项目，应用 ./AGENTS-java.md 规范"
- "检测到多项目仓库，共发现 3 个子项目（Java/TS/Python），建议 cd 到对应子目录操作"

### 7.2 检查清单

#### 进入项目时检查

- [ ]  **标志文件检测**：扫描根目录是否存在 `.pd-config` 或 `.pd-notebook` 标志文件
- [ ]  **项目类型判定**：根据标志文件判定 配置/文档/程序项目
- [ ]  **规范选择声明**：明确声明应用的规范组合

#### 程序项目专项检查

- [ ]  **构建配置检测**：扫描当前目录的构建配置文件
- [ ]  **子分类判定**：单一项目/多项目仓库/无法识别/冲突

#### 多项目仓库专项检查

- [ ]  **子项目扫描**：扫描所有子目录并统计项目计数
- [ ]  **技术栈识别**：识别每个子项目的技术栈
- [ ]  **报告给人**：输出子项目列表并等待确认

#### 任务执行时检查

- [ ]  **构建目录确认**：多项目仓库确认在子目录内执行构建命令
- [ ]  **规范符合性**：检查工作是否符合对应语言规范
- [ ]  **临时文件管理**：临时文件存放于 `temp/`，提交前清理

**最后更新**：2026-08-30
**版本**：3.3
**相关文件**：./AGENTS.md（主索引）
**参考规范**：./AGENTS-java.md、./AGENTS-python.md、./AGENTS-ts.md、./AGENTS-go.md、./AGENTS-notebook.md
