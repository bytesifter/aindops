# AGENTS-project.md 项目类型规范

> 归属：**核心层**（无偏离）；加载条件：无条件（横切，见 `../AGENTS.md` §二）。
> 类型：**规范正文**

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


| 项目类型   | 标志文件        | 加载的层                                                     |
| ---------- | --------------- | ------------------------------------------------------------ |
| 配置项目   | `.pd-config`    | 核心层横切文件 + 触发加载项                                  |
| 文档项目   | `.pd-notebook`  | 核心层横切文件 + 文档项目条件文件 + 触发加载项               |
| 单一项目   | 无              | 核心层横切文件 + 程序项目条件文件 + 触发加载项               |
| 多项目仓库 | 无              | 同单一项目，并按 §四 报告子项目给人确认                      |
| 无法识别   | 无              | 报错退出                                                     |
| 程序错误   | 无              | 报告给人                                                     |

层成员清单与触发条件见 `../AGENTS.md` §二；本节只表达「项目类型 → 加载哪些层」。

## 二、配置项目规范（.pd-config）

### 2.1 判定信号

根目录存在 `.pd-config` 空文件时，判定为配置项目。

### 2.2 目录结构约束（极简）

配置项目遵守极简约束，**不强制额外结构要求**：

- [必须] 有 `temp/` 目录：存放 agents 自动探测等运行中产生的临时文件
- **配置文件不可随便修改**：修改可能导致应用程序启动失败
- **不约束**：根目录文件布局、工具依赖型 `package.json`、子目录结构（`openspec/`、`.opencode/` 等都属于工具依赖，无法规定）

### 2.3 加载规范

配置项目按 `../AGENTS.md` §二 加载：核心层横切文件 + 触发加载项。

**不加载**：程序项目、文档项目的条件文件。

## 三、文档项目规范（.pd-notebook）

### 3.1 判定信号

根目录存在 `.pd-notebook` 空文件时，判定为文档项目。

### 3.2 加载规范

文档项目按 `../AGENTS.md` §二 加载：核心层横切文件 + 文档项目条件文件 + 触发加载项。

**不加载**：程序项目条件文件。

文档项目的目录结构详见 `./norms/team/AGENTS-notebook.md` §二。

## 四、程序项目规范

### 4.1 单一项目直接进入

根目录无标志文件，且存在一个构建配置文件时，判定为单一项目，直接应用对应语言规范：

```text
根目录发现 build.gradle.kts
-> "检测到 Java 单一项目，应用 ./norms/team/AGENTS-code-java.md 规范"
-> 正常执行后续开发流程
```

### 4.2 规范映射


| 检测到                                    | 应用的规范                                       |
| ----------------------------------------- | ------------------------------------------------ |
| `build.gradle.kts` + Nacos 依赖           | ./norms/team/AGENTS-code-spring-cloud.md（Spring Cloud）              |
| `build.gradle.kts`（无 Nacos）            | ./norms/team/AGENTS-code-java.md（Java）                      |
| `package.json` + `bun.lock` + `.vue` 文件 | `./norms/team/AGENTS-code-ts.md` + `./norms/team/AGENTS-code-vue.md`（TS + Vue）           |
| `package.json` + `bun.lock`               | ./norms/team/AGENTS-code-ts.md（TS）                        |
| `pyproject.toml` + `uv.lock`              | ./norms/team/AGENTS-code-python.md（Python）                    |
| `go.mod`                                  | ./norms/team/AGENTS-code-go.md（Go）                        |

### 4.3 多项目仓库目录结构

多项目仓库推荐使用以下目录结构，按技术栈和应用类型组织：

结构见 `./norms/agents-defaults.yaml` 的 `layout.monorepo`。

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

> 以上命令为 Unix shell（bash）示例；Windows PowerShell 环境需使用等价命令。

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

本章节适用所有项目类型（配置/文档/程序），从原 AGENTS-workbench.md 拆解而来。

### 5.1 提交信息规范

- 禁止使用 `temp`、`tmp`、`wip`、`测试`、`优化` 等无语义提交信息
- 格式：`<type>(<scope>): <具体描述>`，type 必须使用 Conventional Commits 规范
- scope 必须是实际变更的模块名或目录名
- 提交信息与 OpenSpec 产物的语言规则见 `./norms/core/AGENTS-writing.md`

### 5.2 临时文件管理

- 项目所有临时资源（测试脚本、调试文件、临时配置、日志文件、agents 自动探测等运行中产生的临时文件）统一存放于项目 `temp/` 目录
- 任务收尾、代码提交前[必须]清理临时文件
- [禁止] 在项目根目录创建或散落临时文件

### 5.3 分支管理

- 分支策略遵循 GitHub Flow（参考：https://docs.github.com/en/get-started/using-github/github-flow）：单一长期分支 `master`（集成分支 + 测试分支）+ `feature/*` 短分支开发
- 团队约定：
  - 开发分支 `feature/<kebab-case 动词短语>`：唯一开发分支，经 worktree 承载，合并 master 后即回收
  - [禁止] 直接向 master 提交开发工作；[禁止] 维护旧版本线（只向前修复，修复同样走 `feature/*` → master → 新 tag）
  - 本条的「开发工作」= 触碰行为契约 / 部署面 / 规范正文的改动；文档措辞类小改按 `./norms/flow/AGENTS-workbench.md` §一 轻量通道处置（流程口径见 workbench §一；白名单 / 阈值取值见 `../agents-defaults.yaml` 的 `admission.lightweight` 段，本处不复述）
  - 合并 master 保留合并提交（--no-ff），一 feature 一 merge 节点；master 测试失败快速恢复（就地修或 revert）
- 发布：master 测试通过后打 tag `<主>.<次>.<补>`，事件驱动，由人工 / CI 执行
  - **产品版本语义**：`主` = 产品代际（产品模型或对外身份换代才 +1）；`次` = 代际内发布（一个代际收尾 +1）；`补` = 已发布版本的缺陷修复
  - **兼容性不在产品 tag 上**：破坏性变更 [必须] 由契约版本独立表达并给弃用窗——端口版本（如 `deploy/v1` → `v2`）、skill 契约版本（`SKILL.md` frontmatter 的 `version`）；[禁止] 用产品 tag 的主号代替兼容性声明
  - **纯库 / SDK 项目**：仍按 semver（参考：https://semver.org/），主号 = 兼容性破坏
  - tag [必须] 为 annotated，message 记一句本次发布内容

## 六、程序项目开发流程

本章节仅适用于程序项目，从原 AGENTS-workbench.md 拆解而来。

### 6.1 TDD 原则

TDD 原则（测试先于实现、测试落位、三类任务归类）见 `./norms/flow/AGENTS-workbench.md` §二。

### 6.2 质量门禁（AI Quality Gate）

质量门禁（检查项、测试运行时机、提交粒度约束）见 `./norms/flow/AGENTS-test-flow.md` §二.2。

### 6.3 文档产物生命周期流程

#### 细化链（权威源）

程序项目的文档产物沿固定细化链组织，从抽象到具体逐级细化，不跳级、不凭空产生。本小节是细化链（**顺序**坐标）的**唯一权威源**（链上成员 / 先后顺序 / 各成员落点 / 必须性）；它区别于 `./norms/core/AGENTS-docs.md` §1.8 的**分层**（放置）坐标——同一产物可有"分层位置"与"链上位置"两个坐标（详见 `./norms/core/AGENTS-glossary.md` §三「分层 ≠ 链」）；缺位处理见下方「change 开工前上游确认」。

```
愿景（docs/charter.md）→ 架构（docs/architecture/）→ 技术方案（docs/technical/<topic>/）→ openspec change（proposal/specs/design/tasks）→ 代码
```

- 上层回答「为什么/怎么做对」，下层回答「怎么实现/改了什么」；每层[必须]比上一层更具体
- **升级从最早的愿景开始、逐层向下**：每次升级迭代先更新愿景（docs/charter.md 任务），再逐层细化架构与技术方案，**技术文档完成后才生成 openspec change**
- 技术方案层对升级类 change 为必需层：升级迭代[必须]生成对应 `docs/technical/<topic>/` 技术文档（README 总览 + 按需拆篇，引用上游架构章节），不得以 change 的 design.md 临时充当
- 概念文档（`docs/concepts/<topic>/`，类型身体见 `./norms/core/AGENTS-docs.md` §1.3）**不在细化链上**：它讲机制理解、不产实现约束，不作为链节点参与上游确认与升级流程；上游变更对它的义务仅限 `./norms/core/AGENTS-docs.md` §三 的精确端同步触发行

#### change 开工前上游确认

每个 openspec change 开工前[必须]完成上游确认：

| 场景 | 处理 |
|------|------|
| 上游（愿景/架构/技术方案）缺失 | 先补上游文档再开工，不得凭 change 本身兜底上游意图 |
| 上游存在但未随变更同步 | change 的 tasks [必须]包含上游文档同步任务，归档前上游须一致 |
| 常规修正（bugfix 等）无技术方案层 | 允许显式标注「该层不存在」，不作硬性缺失 |

## 七、LLM 工作流与检查清单

### 7.1 项目类型声明

LLM 进入项目后，必须按以下格式声明：

```text
检测到 {项目类型}，{报告内容}
```

**示例：**

- "检测到配置项目，应用核心层横切规范"
- "检测到文档项目，应用 AGENTS-notebook.md 规范"
- "检测到 Java 单一项目，应用 ./norms/team/AGENTS-code-java.md 规范"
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

**最后更新**：2026-12-10
**版本**：4.8
**相关文件**：../AGENTS.md（主索引）
**参考规范**：./norms/team/AGENTS-code.md、./norms/core/AGENTS-docs.md、./norms/core/AGENTS-test.md、./norms/team/AGENTS-notebook.md
