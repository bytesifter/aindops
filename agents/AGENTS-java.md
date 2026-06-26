# AGENTS-java.md Java代码专项规范

## 一、Java项目规范概述

本规范适用于所有Java项目开发，**所有Java项目必须严格遵守**，适用于人工开发及AI辅助开发全流程。

## 二、构建工具规范（强制使用Gradle）

### 2.1 构建工具选择
所有Java项目必须使用Gradle进行构建，**禁止使用Maven**。

### 2.2 命令规范
- ✅ **正确**：`./gradlew build` 构建项目
- ✅ **正确**：`./gradlew test` 运行测试
- ✅ **正确**：`./gradlew run` 运行应用
- ❌ **禁止**：`mvn clean install`、`mvn compile`、任何Maven命令
- ❌ **禁止**：在已有Gradle项目中使用Maven命令

### 2.3 配置文件
- ✅ **正确**：使用 `build.gradle` 或 `build.gradle.kts` 作为构建配置文件
- ❌ **禁止**：使用 `pom.xml` 作为构建配置文件
- ⚠️ **可选**：`settings.gradle` 用于多模块项目配置

### 2.4 依赖管理
- ✅ **推荐**：使用Gradle的依赖声明语法
- ✅ **推荐**：使用版本目录（version catalog）管理依赖版本
- ❌ **禁止**：在项目中混合使用Maven依赖管理

### 2.5 命令对比表
| 操作 | 正确命令（使用Gradle） | 错误命令（禁止使用） |
|------|----------------------|-------------------|
| 构建项目 | `./gradlew build` | `mvn clean install` |
| 运行测试 | `./gradlew test` | `mvn test` |
| 清理构建 | `./gradlew clean` | `mvn clean` |
| 运行应用 | `./gradlew run` | `mvn exec:java` |
| 依赖更新 | `./gradlew dependencies` | `mvn dependency:tree` |

### 2.6 仓库配置

所有 Gradle 项目的 `repositories` 块必须按以下优先级配置，确保国内构建效率：

| 优先级 | 仓库 | 说明 |
|--------|------|------|
| 1 | `mavenLocal()` | 本地缓存，避免重复下载 |
| 2 | 阿里云公共镜像 | 国内加速，覆盖主流仓库 |
| 3 | `mavenCentral()` | 兜底回源 |

阿里云镜像地址：`https://maven.aliyun.com/repository/public`

**Groovy DSL（build.gradle）：**
```groovy
repositories {
    mavenLocal()
    maven { url 'https://maven.aliyun.com/repository/public' }
    mavenCentral()
}
```

**Kotlin DSL（build.gradle.kts）：**
```kotlin
repositories {
    mavenLocal()
    maven("https://maven.aliyun.com/repository/public")
    mavenCentral()
}
```

> **注意**：`gradle init` 生成的默认 `mavenCentral()` 无需去除，在上述配置中作为兜底保留。CI 环境可省略 `mavenLocal()` 以保证构建一致性。

## 三、项目结构与命名

### 3.1 标准项目结构
```text
java-project/
├── src/
│   ├── main/
│   │   ├── java/          # Java源代码
│   │   └── resources/     # 资源文件
│   └── test/
│       ├── java/          # 测试代码
│       └── resources/     # 测试资源
├── build.gradle           # Gradle构建文件（必须）
├── settings.gradle       # 项目设置（可选）
├── gradle.properties     # Gradle属性（可选）
├── gradlew               # Gradle包装器（必须）
├── gradlew.bat           # Windows包装器（必须）
└── README.md             # 项目说明
```

### 3.2 文件命名规范

| 文件类型 | 命名规则 | 示例 |
|---------|---------|------|
| Java 源文件 | **PascalCase** | `UserService.java`、`OrderController.java` |
| 测试文件 | **PascalCase** + `Test` 结尾 | `UserServiceTest.java` |
| 包名 | **全小写** + 点分隔 | `com.company.project.module` |
| 资源文件 | **kebab-case** | `application-dev.yml`、`logback-spring.xml` |
| 目录名 | **小写字母** | `src/main/java`

### 3.3 包结构规范
- **根包名**：使用公司或组织域名反转：`com.company.project`
- **分层结构**：按功能模块分层组织包
- **避免循环依赖**：包之间保持单向依赖关系

## 四、领域驱动设计规范

### 4.1 DDD 四层包结构

对于采用领域驱动设计的项目，推荐使用以下四层包结构：

```text
com.company.project/
├── interfaces/          # 接口层：Controller、DTO、请求/响应对象
│   └── controller/
├── application/         # 应用层：应用服务、任务调度、DTO转换
│   └── service/
├── domain/              # 领域层：实体、值对象、聚合根、领域服务、Repository接口
│   ├── entity/
│   ├── vo/
│   ├── aggregate/
│   ├── service/
│   └── repository/
└── infrastructure/      # 基础设施层：Repository实现、消息、持久化、外部集成
    ├── repository/
    ├── message/
    └── config/
```

**分层依赖原则**：依赖方向由外向内，外层依赖内层，内层不依赖外层。
- interfaces → application → domain ← infrastructure
- domain 层为最内层，零外部依赖
- infrastructure 层实现 domain 层定义的接口

### 4.2 实体、值对象、聚合根规范

| 模式 | 命名后缀 | 核心特征 | 示例 |
|------|---------|---------|------|
| 实体（Entity） | 无特定后缀，业务名词 | 有唯一标识（ID），可变，生命周期可追踪 | `User`、`Order`、`Product` |
| 值对象（Value Object） | 无特定后缀，描述性名词 | 无唯一标识，不可变，通过属性值相等判断 | `Address`、`Money`、`PhoneNumber` |
| 聚合根（Aggregate Root） | 无特定后缀，业务名词 | 实体的一种，作为聚合的入口，外部只能通过聚合根操作聚合内部 | `Order`（包含OrderItem实体）、`Customer` |

**规则：**
- 实体**必须**有 `equals()` 和 `hashCode()` 基于唯一标识实现
- 值对象**必须**声明为 `record`（Java 16+）或不可变类，所有属性为 `final`
- 聚合根**必须**保证聚合内部的一致性和不变性
- 禁止外部对象直接修改聚合内部对象的引用

### 4.3 Repository 分层原则

- Repository 接口**必须**定义在 domain 层，体现业务抽象
- Repository 实现**必须**放在 infrastructure 层，隐藏持久化细节
- domain 层**禁止**直接依赖 infrastructure 层的任何实现

```java
// domain/repository/ — 接口定义（业务语言）
public interface OrderRepository {
    Order findById(OrderId id);
    void save(Order order);
}

// infrastructure/repository/ — 实现（技术细节）
public class OrderRepositoryImpl implements OrderRepository {
    // JPA/MyBatis 实现
}
```

### 4.4 领域服务与应用服务

| 服务类型 | 所属层 | 职责 | 特征 |
|---------|-------|------|------|
| 应用服务（Application Service） | application | 事务编排、权限校验、DTO转换、调用领域服务 | 薄层，不含业务逻辑 |
| 领域服务（Domain Service） | domain | 跨聚合的业务逻辑，一个操作涉及多个聚合 | 无状态，表达领域概念 |

**规则：**
- 应用服务**禁止**包含业务逻辑，仅协调和编排
- 领域服务**必须**以领域语言命名：`TransferService`、`PricingService`
- 领域服务**优先**放在 domain 层，避免放在 application 层

## 五、代码风格与质量

### 5.1 语言版本
- 使用Java 11+ 语法
- 优先使用新版本特性，但保持生产环境兼容性

### 5.2 代码规范
- 遵循Google Java Style Guide或团队约定
- 使用有意义的类名、方法名、变量名
- 保持方法简短，单一职责原则
- 避免过度复杂的嵌套和逻辑

### 5.3 类型系统
- 使用强类型，避免过度使用`Object`
- 优先使用接口而非具体实现
- 合理使用泛型提高代码安全性
- 使用`Optional`避免空指针异常

### 5.4 常量与魔法数字
- 模块级别常量使用 `UPPER_SNAKE_CASE` 命名
- 所有非 0/1/-1 的数字字面量**必须**定义为常量
- 业务魔法数字（如超时时间、重试次数、分页大小）**必须**有注释说明含义
- 推荐使用枚举或常量类集中管理关联常量

### 5.5 异常处理
- 使用受检异常（checked exceptions）处理可恢复错误
- 使用非受检异常（unchecked exceptions）处理编程错误
- 避免捕获通用异常（`catch (Exception e)`）
- 提供有意义的异常信息和上下文

### 5.6 文档注释

- 公共API必须使用Javadoc注释
- 注释应说明方法目的、参数、返回值、异常
- 保持注释与代码同步更新
- 避免无意义的注释

**注释通用原则**：详见 `./AGENTS-comments.md`，本节仅定义 Java 特有的 Javadoc 格式规范。

**格式要求：**

- 使用 `/** ... */` 格式
- 第一行为方法用途的简要描述
- 必须使用 `@param` 标注每个参数（无参方法除外）
- 必须使用 `@return` 标注返回值（void 方法除外）
- 必须使用 `@throws` 标注可能抛出的受检异常（无受检异常除外）

**适用范围：**

- 所有 `public` 类
- 所有 `public` 方法
- 所有 `public` 构造方法

**示例：**

```java
/**
 * 根据用户ID查询用户信息。
 *
 * @param userId 用户唯一标识，不能为 null
 * @return 用户信息，不存在时返回 Optional.empty()
 * @throws IllegalArgumentException 当 userId 为 null 时抛出
 */
public Optional<User> findById(String userId) {
    if (userId == null) {
        throw new IllegalArgumentException("userId 不能为 null");
    }
    return userRepository.findById(userId);
}
```

**反例：**

```java
// ❌ 错误：无意义的注释
/**
 * 获取用户名。
 *
 * @param user 用户
 * @return 用户名
 */
public String getUserName(User user) {
    return user.getName();
}
```

对于 getter/setter 等自解释方法，如果逻辑简单且命名清晰，可不添加 Javadoc 注释。

## 六、LLM工作流与检查

### 6.1 Java项目识别
LLM进入项目后，必须识别Java项目特征：
- 检查是否存在 `build.gradle` 或 `build.gradle.kts` 文件
- 检查是否存在 `pom.xml`（Maven项目，提示迁移到Gradle）


```bash
# LLM识别Java项目示例
if [ -f "build.gradle" ] || [ -f "build.gradle.kts" ]; then
  echo "检测到Java项目"
fi
```

### 6.2 规范应用声明
根据识别结果，LLM必须明确声明应用的规范：
- **Java项目**："检测到Java项目，应用 `./AGENTS-java.md` 规范"
- **Java Spring Cloud项目**："检测到Java Spring Cloud项目，同时应用 `./AGENTS-java.md` 和 `./AGENTS-java-spring-cloud.md` 规范"

> **Monorepo 环境**：当在 Monorepo 根目录操作时，优先遵循 `./AGENTS-project.md` 的项目形态判定流程，先确认子项目归属再应用对应规范。

### 6.3 Java项目检查清单

#### 进入项目时检查
- [ ] **项目类型识别**：正确识别Java项目类型
- [ ] **构建工具检查**：确认使用Gradle，禁止Maven
- [ ] **规范选择**：选择./AGENTS-java.md及配套规范
- [ ] **规范声明**：明确声明应用Java规范

#### Java特定约束检查
- [ ] **Gradle使用检查**：确认使用Gradle，禁止Maven
- [ ] **项目结构检查**：检查标准Java项目结构
- [ ] **代码规范检查**：检查代码是否符合Java风格指南
- [ ] **依赖管理检查**：检查依赖管理是否规范
- [ ] **仓库配置检查**：检查 repositories 是否为 mavenLocal() → 阿里云镜像 → mavenCentral()

#### 任务完成时检查
- [ ] **规范符合性**：检查工作是否符合本规范要求
- [ ] **构建验证**：运行`./gradlew build`验证构建
- [ ] **测试验证**：运行`./gradlew test`验证测试

### 6.4 Java项目执行示例

#### 场景：正式Java项目开发
```text
用户：开发一个新的Spring Boot微服务

LLM执行：
1. 检查项目名称：user-service
2. 识别技术栈：Java项目（包含.java文件和build.gradle）
3. 选择规范：./AGENTS-java.md
4. 声明规范："检测到Java项目，应用./AGENTS-java.md规范"
5. 检查关键约束：
   - 必须使用Gradle：检查现有命令，替换任何Maven使用
   - 遵循Java代码规范
   - 使用标准项目结构
6. 执行开发，持续验证规范符合性
```

#### 场景：Java+Spring Cloud项目开发
```
用户：开发一个订单服务 order-service，使用Nacos和Feign

LLM执行：
1. 检查项目名称：order-service
2. 识别技术栈：Java+Spring Cloud项目（包含Nacos/Feign依赖）
3. 选择规范：./AGENTS-java.md + ./AGENTS-java-spring-cloud.md
4. 声明规范："检测到Java Spring Cloud项目，同时应用./AGENTS-java.md和./AGENTS-java-spring-cloud.md规范"
5. 检查关键约束：
   - 必须使用Gradle：检查现有命令，替换任何Maven使用
   - 遵循Spring Cloud规范（配置管理、Feign调用、统一异常处理等）
6. 执行开发，持续验证规范符合性
```


## 七、开发实践与示例

### 7.1 新项目初始化
```bash
# 使用Gradle初始化新Java项目
mkdir my-java-project
cd my-java-project

# 初始化Gradle项目
gradle init --type java-application

# 构建项目
./gradlew build

# 运行测试
./gradlew test
```

### 7.2 现有项目迁移
对于使用Maven的现有项目，迁移到Gradle：
```bash
# 在Maven项目目录中
gradle init --type pom

# 验证迁移
./gradlew build
./gradlew test
```

### 7.3 Spring Boot项目规范
对于Spring Boot项目，额外遵守：
- 使用Spring Boot Starters管理依赖
- 遵循Spring Boot约定优于配置原则
- 使用Spring Boot Actuator进行监控
- 配置合理的应用属性

### 7.4 测试规范
- 使用JUnit 5进行单元测试
- 使用Mockito进行模拟测试
- 测试覆盖率不低于80%
- 集成测试与单元测试分离

## 八、质量保障

### 8.1 代码质量工具
- **静态分析**：使用Checkstyle、PMD、SpotBugs
- **代码格式化**：使用Google Java Format
- **依赖检查**：使用Gradle Dependency Check
- **安全扫描**：使用OWASP Dependency Check

### 8.2 持续集成
- 配置CI/CD流水线
- 自动化构建、测试、部署
- 代码质量门禁
- 安全扫描集成

### 8.3 性能优化
- 避免过早优化
- 使用性能分析工具
- 关注内存使用和GC
- 优化数据库访问

**参考规范**：Google Java Style Guide、Gradle官方文档、Effective Java、Domain-Driven Design  
**版本**：3.0（新增DDD与Spring Cloud规范）  
**相关文件**：./AGENTS.md（主索引）  
**参考规范**：Google Java Style Guide、Gradle官方文档、Effective Java、Domain-Driven Design