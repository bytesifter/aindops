# AGENTS-java.md Java 代码专项规范

## 一、Java 项目规范概述

本规范适用于所有 Java 项目开发，所有 Java 项目必须严格遵守，适用于人工开发及 AI 辅助开发全流程。

## 二、构建工具规范（强制使用 Gradle）

### 2.1 构建工具选择
所有 Java 项目必须使用 Gradle 进行构建，[禁止] 使用 Maven。

### 2.2 命令规范
- ✅ **正确**：`./gradlew build` 构建项目
- ✅ **正确**：`./gradlew test` 运行测试
- ✅ **正确**：`./gradlew run` 运行应用
- ❌ [禁止]：`mvn clean install`、`mvn compile`、任何 Maven 命令
- ❌ [禁止]：在已有 Gradle 项目中使用 Maven 命令

### 2.3 配置文件
- ✅ **正确**：使用 `build.gradle` 或 `build.gradle.kts` 作为构建配置文件
- ❌ [禁止]：使用 `pom.xml` 作为构建配置文件
- ⚠️ **可选**：`settings.gradle` 用于多模块项目配置

### 2.4 依赖管理
- ✅ [推荐]：使用 Gradle 的依赖声明语法
- ✅ [推荐]：使用版本目录（version catalog）管理依赖版本
- ❌ [禁止]：在项目中混合使用 Maven 依赖管理

### 2.5 命令对比表
| 操作 | 正确命令（使用 Gradle） | 错误命令（禁止使用） |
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

### 3.1 标准项目结构（默认）

默认结构见 `./norms/agents-defaults.yaml` 的 `layout.java`（`gradle_project`），可按项目调整。

### 3.2 文件命名规范

| 文件类型 | 命名规则 | 示例 |
|---------|---------|------|
| Java 源文件 | **PascalCase** | `UserService.java`、`OrderController.java` |
| 测试文件 | **PascalCase** + `Test` 结尾 | `UserServiceTest.java` |
| 包名 | **全小写** + 点分隔 | `com.tech.project.module` |
| 资源文件 | **kebab-case** | `application-dev.yml`、`logback-spring.xml` |
| 目录名 | **小写字母** | `src/main/java` |

### 3.3 包结构规范
- **根包名**：使用公司或组织域名反转：`com.tech.project`
- **分层结构**：按功能模块分层组织包
- **避免循环依赖**：包之间保持单向依赖关系

## 四、领域驱动设计规范

### 4.1 DDD 四层包结构

对于采用领域驱动设计的项目，推荐使用四层包结构；默认结构见 `./norms/agents-defaults.yaml` 的 `layout.java`（`structure`）。

**分层依赖原则**：依赖方向由外向内，外层依赖内层，内层不依赖外层。
- interfaces → application → domain ← infrastructure
- domain 层为最内层，零外部依赖
- infrastructure 层实现 domain 层定义的接口

### 4.2 实体、值对象、聚合根规范

| 模式 | 命名后缀 | 核心特征 | 示例 |
|------|---------|---------|------|
| 实体（Entity） | 无特定后缀，业务名词 | 有唯一标识（ID），可变，生命周期可追踪 | `User`、`Order`、`Product` |
| 值对象（Value Object） | 无特定后缀，描述性名词 | 无唯一标识，不可变，通过属性值相等判断 | `Address`、`Money`、`PhoneNumber` |
| 聚合根（Aggregate Root） | 无特定后缀，业务名词 | 实体的一种，作为聚合的入口，外部只能通过聚合根操作聚合内部 | `Order`（包含 OrderItem 实体）、`Customer` |

**规则：**
- 实体[必须]有 `equals()` 和 `hashCode()` 基于唯一标识实现
- 值对象[必须]声明为 `record` 或不可变类，所有属性为 `final`
- 聚合根[必须]保证聚合内部的一致性和不变性
- 禁止外部对象直接修改聚合内部对象的引用

### 4.3 Repository 分层原则

- Repository 接口[必须]定义在 domain 层，体现业务抽象
- Repository 实现[必须]放在 infrastructure 层，隐藏持久化细节
- domain 层[禁止]直接依赖 infrastructure 层的任何实现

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
| 应用服务（Application Service） | application | 事务编排、权限校验、DTO 转换、调用领域服务 | 薄层，不含业务逻辑 |
| 领域服务（Domain Service） | domain | 跨聚合的业务逻辑，一个操作涉及多个聚合 | 无状态，表达领域概念 |

**规则：**
- 应用服务[禁止]包含业务逻辑，仅协调和编排
- 领域服务[必须]以领域语言命名：`TransferService`、`PricingService`
- [推荐] 领域服务优先放在 domain 层，避免放在 application 层

## 五、代码风格与质量

### 5.1 语言版本
- 语言版本默认见 `./norms/agents-defaults.yaml`，以项目 `build.gradle*` 的 Java 版本声明为准
- 优先使用新版本特性，但保持生产环境兼容性

### 5.2 代码规范
- 遵循 Google Java Style Guide 或团队约定
- 通用代码规范（命名、复杂度、常量等）见 `./norms/AGENTS-code.md`

### 5.3 类型系统
- 使用强类型，避免过度使用`Object`
- 优先使用接口而非具体实现
- 合理使用泛型提高代码安全性
- 使用`Optional`避免空指针异常

### 5.4 常量与魔法数字
- 命名风格使用 `UPPER_SNAKE_CASE`；通用规则见 `./norms/AGENTS-code.md`

### 5.5 异常处理
- 使用受检异常（checked exceptions）处理可恢复错误
- 使用非受检异常（unchecked exceptions）处理编程错误
- 通用错误处理原则见 `./norms/AGENTS-code.md`

### 5.6 文档注释

- 公共 API 必须使用 Javadoc 注释
- 注释应说明方法目的、参数、返回值、异常
- 保持注释与代码同步更新
- 避免无意义的注释

**注释通用原则**：详见 `./norms/AGENTS-comments.md`，本节仅定义 Java 特有的 Javadoc 格式规范。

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

## 六、开发实践与示例

### 6.1 新项目初始化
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

> 以上命令为 Unix shell（bash）示例；Windows PowerShell 环境需使用等价命令。

### 6.2 现有项目迁移
对于使用 Maven 的现有项目，迁移到 Gradle：
```bash
# 在Maven项目目录中
gradle init --type pom

# 验证迁移
./gradlew build
./gradlew test
```

> 以上命令为 Unix shell（bash）示例；Windows PowerShell 环境需使用等价命令。

### 6.3 Spring Boot 项目规范
对于 Spring Boot 项目，额外遵守：
- 使用 Spring Boot Starters 管理依赖
- 遵循 Spring Boot 约定优于配置原则
- 使用 Spring Boot Actuator 进行监控
- 配置合理的应用属性

### 6.4 测试规范
- 使用 JUnit 5 进行单元测试
- 使用 Mockito 进行模拟测试
- 集成测试与单元测试分离
- 通用测试要求见 `./norms/AGENTS-code.md`

## 七、质量保障

### 7.1 代码质量工具
- **静态分析**：使用 Checkstyle、PMD、SpotBugs
- **代码格式化**：使用 Google Java Format
- **依赖检查**：使用 Gradle Dependency Check
- **安全扫描**：使用 OWASP Dependency Check

### 7.2 持续集成
- 配置 CI/CD 流水线
- 自动化构建、测试、部署
- 代码质量门禁
- 安全扫描集成

### 7.3 性能优化
- 避免过早优化
- 使用性能分析工具
- 关注内存使用和 GC
- 优化数据库访问

**最后更新**：2026-09-12
**版本**：3.1
**相关文件**：../AGENTS.md（主索引）、./norms/AGENTS-comments.md
**参考规范**：Google Java Style Guide、Gradle 官方文档、Effective Java、Domain-Driven Design