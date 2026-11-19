# AGENTS-code.md 程序代码规范

> 本规范归属于**程序项目层**（层归属与加载见 `../AGENTS.md` §二）；适用于所有程序项目。承载跨语言通用代码规范、注释原则与各语言/框架专项规范；语言特有内容见本文档 §三 各语言小节。

## 一、跨语言通用

### 1.1 命名

- [必须] 命名使用有意义的名称，禁止无意义缩写（`id`、`url` 等通用词除外）

> 文件 / 目录命名与标识符命名风格（变量 / 函数 / 类 / 常量的大小写）随语言惯例，见 §三 各语言小节。

### 1.2 常量与魔法数字

- [必须] 除 0/1/-1 外的数字字面量定义为命名常量
- [必须] 业务魔法数字（超时、重试次数、分页大小等）附注释说明含义
- [推荐] 关联常量集中于枚举或常量模块管理

### 1.3 复杂度与嵌套

- [必须] 函数 / 方法保持简短、单一职责
- [必须] 避免过度复杂的嵌套与逻辑
- [必须] 删除未使用的导入与死代码

### 1.4 错误处理原则

- [必须] 不得忽略错误返回
- [必须] 错误须提供有意义的上下文信息
- [必须] 不得以错误 / 异常作为常规控制流
- [禁止] 捕获通用异常后静默吞掉

> 错误 / 异常处理的**形式**（Go 的 `%w`、Java 的受检异常、Result 类型等）见 §三 各语言小节。

### 1.5 测试

测试对象与范围、分层、目录、测试计划、过程与语言专项见 `./norms/AGENTS-test.md`（测试主题唯一权威源）。

### 1.6 重复实现检查

- [必须] 新建文件 / 模块前搜索现有实现是否存在相同或高度相似功能
- [推荐] 重叠 >90% 合并到现有；50%–90% 重构提取公共部分；<50% 可新建并说明理由

### 1.7 依赖镜像源（出网策略）

- [必须] 依赖获取（包管理安装 / 拉取）默认走**加速镜像源或内网代理**，[禁止] 默认直连官方源；具体源取值见 §三 各语言小节
- [必须] 变更镜像源 / 加速源时，连带重锁受影响的锁文件（如包管理器锁文件中的源登记），保证「锁文件与配置」一致
- 容器镜像依赖的本地化与「零公网」不变量见 `./norms/AGENTS-deploy.md` §十（机器半归 `and-machine-provision`、应用半归入口）

## 二、注释原则

### 2.1 核心原则

- 注释解释"为什么"而非"是什么"：解释设计意图、业务规则、决策原因，不复述代码逻辑（代码本身已表达"做了什么"）
- 修改代码逻辑时相关注释同步更新，过时注释比没有注释更有害
- 注释语言规则见 `./norms/AGENTS-writing.md`

### 2.2 必须写注释的场景

- [必须] 公共 API：所有 public 类 / 方法、导出函数 / 接口 / 类型添加文档注释，说明用途、参数、返回值、异常（如适用）
- [必须] 实现复杂算法、状态机、位运算、递归或非直观业务逻辑时，添加行内注释解释逻辑意图
- [必须] 采用临时方案、变通实现或非标准做法时，添加注释说明原因和后续计划
- 魔法数字的处置见 §1.2

### 2.3 禁止的注释模式

- [禁止] 保留被注释掉的代码（不再需要的代码直接删除，依赖 Git 历史追溯）
- [禁止] 添加重复代码逻辑的注释（代码本身清晰表达意图时不复述）
- [禁止] 用注释解释命名不清的变量 / 函数（应改进命名本身）
- [禁止] 为不言自明的操作添加注释

### 2.4 标记注释格式

所有标记注释统一格式：`标记(YYYY-MM-DD): 描述`

| 标记 | 用途 | 示例 |
|------|------|------|
| `TODO` | 待完成的工作 | `// TODO(2026-06-05): 迁移到新支付网关后移除此兼容逻辑` |
| `FIXME` | 需要修复的已知问题 | `// FIXME(2026-06-05): 高并发下存在竞态条件，需加锁` |
| `HACK` | 临时变通方案 | `// HACK(2026-06-05): 绕过第三方库 v1.2.3 的缓存 bug` |
| `NOTE` | 值得注意的设计决策 | `// NOTE(2026-06-05): 使用 Map 而非 Array 以保证 O(1) 查找` |

### 2.5 AI 生成代码的注释策略

- 生成新的公共 API（导出函数 / 类 / 接口）时，自动添加符合 §三 对应语言格式的文档注释
- 生成的代码命中 §2.2 必须场景时，添加对应的行内注释
- 修改已有代码逻辑时，检查相关注释与代码是否一致，不一致时同步更新

## 三、各语言小节

**版本接线**（六节共用）：语言 / 运行时版本以项目**自身声明文件**为准；未声明时取 `./norms/agents-defaults.yaml` 的 `toolchain.<lang>`——那是**兜底默认**，[禁止] 把默认值当项目事实。各节只列自己的声明文件与键名。

**静态检查**（六节共用）：各节给出的工具与命令为[推荐]（项目按需取用），并经 `deploy/project.yaml` 的 `static_checks` 声明后执行；判定口径与证据形态见 `./norms/AGENTS-test.md` §4.4，[禁止] 另设执行点（如 CI、pre-commit）。

### 3.1 TypeScript（TS）

- 版本接线：`package.json`（`engines`）/ `bun.lock`；未声明取 `toolchain.typescript` 与 `toolchain.bun`
- 代码风格 / 命名 / 类型系统遵循 TypeScript 官方规范 + ESLint / Prettier 社区标准（https://www.typescriptlang.org/docs/ · https://eslint.org/）
- [必须] **包管理器**统一 Bun（[禁止] npm / pnpm / yarn）；tsconfig [必须]开启 `strict`
- Bun 在此仅指**包管理器与运行时**；**测试运行器**是独立决策，见 `./norms/AGENTS-test.md` §五
- [推荐] 使用 `@/` 路径别名映射 `src/`，避免深层相对路径
- [必须] 依赖安装经 npm 加速镜像源（如 `https://registry.npmmirror.com`），[禁止] 默认直连 `registry.npmjs.org`
- 注释格式：JSDoc（`/** ... */`，`@param` / `@returns`），原则见 §二
- 静态检查工具：`eslint`（含 `@typescript-eslint`）+ `prettier`；推荐命令 `bunx eslint . && bunx prettier --check .`
- 项目结构 / 文件命名默认见 `./norms/agents-defaults.yaml` 的 `layout.typescript`

### 3.2 Vue（TypeScript）

- 版本接线：同 §3.1（`package.json` / `bun.lock`；未声明取 `toolchain.typescript` 与 `toolchain.bun`）
- 遵循 Vue 官方 Style Guide（https://vuejs.org/style-guide/）
- [必须] 功能自治目录组织：页面 / 组件 / composable / store 同居；纯 UI 且跨功能组件放 `shared/`
- [必须] Composition API + `<script setup lang="ts">`（[禁止] Options API）；状态管理统一 Pinia（[禁止] Vuex）
- [必须] 组件样式默认 `scoped`；单个 `.vue` 文件超过 300 行[必须]拆分为子组件或 composable
- 静态检查工具：同 §3.1（另加 `eslint-plugin-vue`）；推荐命令 `bunx eslint . && bunx prettier --check . && vue-tsc --noEmit`
- 项目结构 / 文件命名默认见 `./norms/agents-defaults.yaml` 的 `layout.typescript-vue`

### 3.3 Java

- 版本接线：`build.gradle*`（`sourceCompatibility` / toolchain 块）；未声明取 `toolchain.java`
- 代码风格 / 命名遵循 Google Java Style Guide（https://google.github.io/styleguide/javaguide.html）与 Effective Java
- [必须] 构建工具统一 Gradle（[禁止] Maven）；`repositories` 优先级：`mavenLocal()` → 阿里云镜像（https://maven.aliyun.com/repository/public）→ `mavenCentral()`
- DDD：推荐四层包结构 `interfaces → application → domain ← infrastructure`（domain 最内层零外部依赖）；Repository 接口定义在 domain 层、实现在 infrastructure 层
- 注释格式：Javadoc（`/** ... */`，`@param` / `@return` / `@throws`），原则见 §二
- 静态检查工具：`spotless`（推荐，内置 `google-java-format`）或裸 `google-java-format`；推荐命令 `./gradlew spotlessCheck`
- 项目结构 / 文件命名默认见 `./norms/agents-defaults.yaml` 的 `layout.java`

### 3.4 Java Spring Cloud

- 版本接线：同 §3.3（`build.gradle*`；Spring Boot BOM 定依赖版本）；未声明取 `toolchain.java`
- 遵循 Spring（https://docs.spring.io/）与 Spring Cloud Alibaba（https://sca.aliyun.com/）官方文档
- [必须] 配置统一 `@ConfigurationProperties`（[禁止] 散落 `@Value`）；服务间调用用 OpenFeign + `fallback` / `fallbackFactory`（[禁止] 裸 RestTemplate）
- [必须] Controller 统一返回 `Result<T>`（[禁止] 直接返回实体）；全局唯一 `@RestControllerAdvice`
- Nacos：Data ID 命名 `{应用名}-{环境}.{格式}`；命名空间按环境划分、Group 按业务域划分
- 静态检查工具：同 §3.3（`spotless`）；推荐命令 `./gradlew spotlessCheck`
- 项目结构默认见 `./norms/agents-defaults.yaml` 的 `layout.java`（`spring_cloud`）

### 3.5 Python

- 版本接线：`pyproject.toml` 的 `requires-python`；未声明取 `toolchain.python`
- 代码风格 / 命名遵循 PEP 8（https://peps.python.org/pep-0008/）与 Google Python Style Guide；构建遵循 PEP 517 / 518
- [必须] 工具链统一 uv（[禁止] pip / `uv pip install`）；采用 src-layout（`src/<package_name>/`，与 `pyproject.toml` 项目名一致）
- [必须] 禁止 `print()` 代替 `logging`；函数参数与返回值[必须]完整类型注解，mypy [必须]strict
- 版本号单一真相来源（`importlib.metadata.version`）；敏感字段列表（token / password / secret 等）[必须]在唯一模块定义
- [必须] 依赖安装经 PyPI 加速镜像源（如 `https://mirrors.aliyun.com/pypi/simple/`），[禁止] 默认直连 `pypi.org`
- 注释格式：docstring（Google 风格，`Args:` / `Returns:` / `Raises:`），原则见 §二
- 静态检查工具：`ruff`（lint + format）+ `mypy`；推荐命令 `ruff check . && ruff format --check . && mypy src`
- 项目结构默认见 `./norms/agents-defaults.yaml` 的 `layout.python`

### 3.6 Go

- 版本接线：`go.mod` 的 `go` 指令；未声明取 `toolchain.go`
- 代码风格遵循 Go 官方（https://go.dev/doc/effective_go）与 Effective Go
- [必须] 使用 Go 原生工具链 + `golangci-lint` 静态检查；测试约定见 `./norms/AGENTS-test.md` §五（Go 原生 `testing` 包）
- 静态检查工具：`golangci-lint`（含 `go vet`）；推荐命令 `golangci-lint run ./...`
- [必须] 布局：`cmd/`（每可执行程序一目录，main 仅放此处）+ `internal/`（私有）+ `pkg/`（公开）；错误用 `%w` 包装保留错误链（[禁止] panic 作常规错误处理）
- [必须] 模块下载经 `GOPROXY` 加速镜像源（如 `https://goproxy.cn,direct`），[禁止] 默认直连官方 `proxy.golang.org`
- 注释格式：godoc（`//` 行注释，注释以标识符名开头），原则见 §二
- 项目结构默认见 `./norms/agents-defaults.yaml` 的 `layout.go`

**最后更新**：2026-11-05
**版本**：1.4
**相关文件**：../AGENTS.md（主索引）、./norms/AGENTS-writing.md（语言与文风）、./norms/AGENTS-project.md（开发流程）、./norms/AGENTS-docs.md（文档规范）、./norms/AGENTS-test.md（测试规范）
**参考规范**：TypeScript 官方、Vue Style Guide、Google Java Style Guide、Spring 官方、PEP 8、Go 官方 + Effective Go
