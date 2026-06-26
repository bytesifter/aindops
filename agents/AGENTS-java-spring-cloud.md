# AGENTS-java-spring-cloud.md Java Spring Cloud 微服务专项规范

## 一、概述

本规范适用于所有基于 Spring Boot + Spring Cloud + Nacos 的 Java 微服务项目，**所有 Spring Cloud 项目必须同时遵守本规范和 `./AGENTS-java.md`**。本规范聚焦微服务技术栈的编码实践，不涉及基础设施层面（链路追踪、容器编排、CI/CD 等）。

## 二、工程结构

### 2.1 多模块工程结构

对于微服务项目，推荐使用多模块 Gradle 工程：

```text
spring-cloud-project/
├── common/                    # 公共模块：DTO、工具类、统一返回体
│   └── src/main/java/
├── gateway/                   # 网关服务（如Spring Cloud Gateway）
│   └── src/main/java/
├── service-user/              # 用户服务
│   └── src/main/java/
├── service-order/             # 订单服务
│   └── src/main/java/
├── build.gradle.kts           # 根构建文件
├── settings.gradle.kts        # 模块声明
└── gradle.properties
```

**模块间依赖原则：**
- `common` 模块可被所有服务模块依赖，但 `common` 自身**禁止**依赖任何服务模块
- 服务模块之间**禁止**直接依赖，通过 Feign 接口解耦
- Feign 接口可抽取为独立 API 模块或放在调用方模块中

### 2.2 包结构规范

每个服务模块内部，推荐按分层组织：

```text
com.company.service.order/
├── controller/          # Controller 层（仅做参数校验和路由转发）
├── service/             # 应用服务/领域服务
├── repository/          # 数据访问
├── model/
│   ├── dto/             # 数据传输对象（接口入参/出参）
│   ├── entity/          # 数据实体
│   └── vo/              # 值对象（业务概念）
├── config/              # 配置类（@Configuration）
├── nacos/               # Nacos 配置监听器（可选）
└── common/              # 该服务私有的常量、异常、工具类
```

### 2.3 配置属性规范

**强制使用 @ConfigurationProperties，禁止散落 @Value：**

```java
// ✅ 正确：集中管理配置
@ConfigurationProperties(prefix = "order")
public class OrderProperties {
    private int maxRetryCount = 3;       // 带默认值
    private Duration timeout = Duration.ofSeconds(30);
    private List<String> supportedChannels;
    // getters / setters
}

// ❌ 禁止：散落的 @Value
@Value("${order.maxRetryCount:3}")       // 禁止
private int maxRetryCount;
```

**规则：**
- 每个领域模块**至少**有一个对应的 `@ConfigurationProperties` 类
- `prefix` **必须**与模块名一致（如 `order`、`user`、`payment`）
- 配置类**必须**在启动类或专用配置类上使用 `@EnableConfigurationProperties` 启用
- 所有配置项**必须**提供合理的默认值

## 三、Nacos 配置管理规范

### 3.1 Data ID 命名规则

```
格式：{应用名}-{环境}.{格式}
示例：service-order-dev.yml、service-user-prod.yaml
```

| 字段 | 规则 | 示例 |
|------|------|------|
| 应用名 | 与 `spring.application.name` 一致 | `service-order` |
| 环境 | `dev` / `test` / `pre` / `prod` | `dev` |
| 格式 | `yml` / `yaml` / `properties` | `yml` |

### 3.2 Group 与命名空间规范

| 层级 | 用途 | 命名规则 |
|------|------|---------|
| 命名空间（Namespace） | 环境隔离 | `dev` / `test` / `prod` |
| 分组（Group） | 模块/业务域隔离 | `DEFAULT_GROUP`（默认），或 `ORDER_GROUP`、`USER_GROUP` |

- **命名空间**按环境划分：开发、测试、预发、生产各一个命名空间
- **Group** 按业务域划分，同一业务域的服务共享同一 Group
- 敏感配置（数据库密码、密钥）**必须**使用 Nacos 配置加密或独立 namespace 隔离

### 3.3 配置热更新

```java
// 方式一：@RefreshScope（推荐用于简单配置）
@RefreshScope
@Component
@ConfigurationProperties(prefix = "order")
public class OrderProperties { }

// 方式二：NacosListener（需要自定义逻辑时）
@Component
public class OrderConfigListener {
    @NacosConfigListener(dataId = "service-order-dev.yml", groupId = "DEFAULT_GROUP")
    public void onConfigChange(String config) {
        // 自定义配置刷新逻辑
    }
}
```

**规则：**
- 需要动态刷新的配置**优先**使用 `@RefreshScope` + `@ConfigurationProperties`
- `@NacosConfigListener` 仅用于需要在配置变更时执行额外逻辑的场景
- 配置变更**必须**兼容旧值格式，避免消费者反序列化失败

## 四、Nacos 服务发现与调用规范

### 4.1 服务名命名规则

```
格式：{业务域}-{功能名}
示例：service-order、service-user、service-payment、gateway
```

- 服务名**必须**全小写，单词间用 `-` 分隔
- 服务名**必须**与 `spring.application.name` 一致
- 服务名**禁止**包含环境标识（环境通过 Nacos 命名空间区分）

### 4.2 健康检查配置

```yaml
# application.yml
spring:
  cloud:
    nacos:
      discovery:
        health-check-interval: 5000      # 健康检查间隔（毫秒）
        health-check-timeout: 3000       # 健康检查超时
        metadata:
          version: 1.0                   # 版本号，用于灰度发布
```

- **必须**配置 `spring.boot.admin.client` 或 Actuator 健康端点
- **推荐**自定义健康指示器检查关键依赖（数据库、Redis、Nacos 配置加载状态）

### 4.3 OpenFeign 声明式调用

```java
// ✅ 正确：Feign 接口 + 统一降级
@FeignClient(name = "service-user", fallbackFactory = UserClientFallback.class)
public interface UserClient {
    @GetMapping("/api/users/{id}")
    Result<UserDTO> getUser(@PathVariable Long id);
}

// ✅ 正确：统一降级工厂，可获取异常原因
@Component
@Slf4j
public class UserClientFallback implements FallbackFactory<UserClient> {
    @Override
    public UserClient create(Throwable cause) {
        log.error("调用 UserClient 失败", cause);
        return id -> Result.error("用户服务暂不可用");
    }
}

// ❌ 禁止：在 Controller 中直接使用 RestTemplate 调用
@RestController
public class BadController {
    @Autowired
    private RestTemplate restTemplate;  // 禁止：裸 RestTemplate 调用
    
    @GetMapping("/users/{id}")
    public User getUser(@PathVariable Long id) {
        // ❌ 无法利用 Nacos 负载均衡
        return restTemplate.getForObject("http://localhost:8081/api/users/" + id, User.class);
    }
}
```

**规则：**
- 服务间调用**必须**使用 OpenFeign，**禁止**裸 RestTemplate（无 `@LoadBalanced`）
- 每个 Feign 接口**必须**配置 `fallback` 或 `fallbackFactory`，提供降级逻辑
- Feign 接口的返回值**必须**使用统一返回体 `Result<T>`

## 五、统一异常处理与返回体规范

### 5.1 统一返回体 Result\<T\>

```java
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Result<T> {
    private int code;
    private String message;
    private T data;
    private long timestamp = System.currentTimeMillis();

    public static <T> Result<T> success(T data) {
        return new Result<>(200, "success", data, System.currentTimeMillis());
    }

    public static <T> Result<T> error(String message) {
        return new Result<>(500, message, null, System.currentTimeMillis());
    }

    public static <T> Result<T> error(int code, String message) {
        return new Result<>(code, message, null, System.currentTimeMillis());
    }
}
```

**规则：**
- 所有 Controller 接口**必须**返回 `Result<T>`，**禁止**直接返回实体对象
- 错误码**必须**有业务含义（200=成功、400=参数错误、500=服务端错误）
- 错误信息**禁止**暴露堆栈信息或数据库细节

### 5.2 统一异常处理

```java
@RestControllerAdvice
@Slf4j
public class GlobalExceptionHandler {

    @ExceptionHandler(ValidationException.class)
    public Result<Void> handleValidation(ValidationException e) {
        return Result.error(400, e.getMessage());
    }

    @ExceptionHandler(BusinessException.class)
    public Result<Void> handleBusiness(BusinessException e) {
        log.warn("业务异常: {}", e.getMessage());
        return Result.error(e.getCode(), e.getMessage());
    }

    @ExceptionHandler(Exception.class)
    public Result<Void> handleUnknown(Exception e) {
        log.error("未知异常", e);
        return Result.error(500, "系统繁忙，请稍后重试");
    }
}
```

**规则：**
- **必须**只有一个 `@RestControllerAdvice`（全局异常处理类）
- 业务异常**必须**使用自定义 `BusinessException`，而非直接抛出 `RuntimeException`
- 未知异常**禁止**暴露原始异常信息给前端

## 六、代码质量规范

### 6.1 Controller 规范
- Controller **只做**参数校验和路由转发，**禁止**包含业务逻辑
- Controller 方法签名**必须**使用 DTO 作为入参，**禁止**直接使用 Entity
- 所有分页查询**必须**使用统一分页参数对象

### 6.2 DTO/PO/VO 分层使用

| 对象 | 位置 | 用途 | 说明 |
|------|------|------|------|
| PO（Persistent Object） | `model/entity/` | 数据库映射 | 与表结构一一对应 |
| DTO（Data Transfer Object） | `model/dto/` | 接口入参/出参 | Controller ↔ Service |
| VO（Value Object） | `model/vo/` | 业务概念值对象 | 聚合计算结果、组合数据 |

**规则：**
- PO **禁止**直接暴露给 Controller 层（使用 DTO 转换）
- DTO **必须**包含 `jakarta.validation` 校验注解
- DTO 到 PO 的转换**必须**使用 MapStruct 或手动转换，**禁止**直接赋值

### 6.3 参数校验

```java
// ✅ 正确：在 DTO 上声明校验规则
public class CreateOrderDTO {
    @NotBlank(message = "用户ID不能为空")
    private String userId;

    @NotNull(message = "金额不能为空")
    @Positive(message = "金额必须为正数")
    private BigDecimal amount;

    @Size(max = 200, message = "备注不超过200字")
    private String remark;
}

// Controller 中启用校验
@PostMapping("/orders")
public Result<Long> createOrder(@Valid @RequestBody CreateOrderDTO dto) { }
```

- **必须**使用 `@Valid` 或 `@Validated` 触发参数校验
- 校验错误信息**必须**提供有业务含义的描述，而非默认英文提示

## 七、LLM 工作流与检查

### 7.1 Spring Cloud 项目识别

LLM 进入项目后，在确认 Java 项目（检测到 `build.gradle.kts`）的基础上，进一步识别是否使用 Spring Cloud：
- 检查是否存在 `spring-cloud-starter-alibaba-nacos-discovery` 等 Nacos 依赖
- 检查是否存在 `@SpringBootApplication` + `@EnableDiscoveryClient`（或自动配置）
- 检查是否存在 Nacos 配置（`bootstrap.yml` 中的 `spring.cloud.nacos.config`）

```bash
# LLM识别Spring Cloud项目
if grep -q "nacos" "build.gradle" 2>/dev/null || grep -q "nacos" "pom.xml" 2>/dev/null; then
  echo "检测到Spring Cloud项目（Nacos）"
fi
```

### 7.2 规范应用声明

- **Spring Cloud 项目**："检测到 Java Spring Cloud 项目，同时应用 `./AGENTS-java.md` 和 `./AGENTS-java-spring-cloud.md` 规范"
- **普通 Spring Boot 项目**："检测到 Java Spring Boot 项目，应用 `./AGENTS-java.md` 规范"

### 7.3 检查清单

#### 进入项目时检查
- [ ] **项目类型识别**：正确识别Spring Cloud项目（Nacos依赖或配置）
- [ ] **技术栈识别**：确认使用 Spring Boot + Spring Cloud + Nacos
- [ ] **规范选择**：选择 ./AGENTS-java.md + ./AGENTS-java-spring-cloud.md
- [ ] **规范声明**：明确声明应用Spring Cloud规范

#### Spring Cloud 专项检查
- [ ] **配置检查**：确认使用 @ConfigurationProperties，无散落 @Value
- [ ] **Nacos 配置检查**：确认 Data ID/Group/命名空间命名合规
- [ ] **Feign 检查**：确认 Feign 接口有 fallback 降级
- [ ] **异常检查**：确认存在统一异常处理（@RestControllerAdvice）
- [ ] **返回体检查**：确认所有接口返回 Result\<T\>
- [ ] **DTO 检查**：确认 Controller 使用 DTO 而非 Entity 作为入参

#### 任务完成时检查
- [ ] **构建验证**：运行 `./gradlew build` 通过
- [ ] **配置验证**：确认 Nacos 配置可正常加载
- [ ] **规范符合性**：检查工作是否符合本规范和 ./AGENTS-java.md 要求

### 7.4 执行示例

```
用户：开发订单服务 order-service，集成Nacos和Feign

LLM执行：
1. 检测到 nacos 依赖，识别为 Spring Cloud 项目
2. 选择规范：./AGENTS-java.md + ./AGENTS-java-spring-cloud.md
3. 声明规范："检测到Java Spring Cloud项目，同时应用./AGENTS-java.md和./AGENTS-java-spring-cloud.md规范"
4. 检查关键约束：
   - 使用 @ConfigurationProperties 管理配置
   - Nacos Data ID 按命名规则：service-order-dev.yml
   - Feign 接口配置 fallback 降级
   - Controller 返回 Result<T> 统一格式
5. 执行开发，持续验证规范符合性
```

## 八、开发实践

### 8.1 项目初始化

```bash
# 初始化 Gradle 多模块项目
gradle init --type java-application

# build.gradle.kts 中添加 Nacos 依赖
```

### 8.2 bootstrap.yml 配置模板

```yaml
spring:
  application:
    name: service-order
  cloud:
    nacos:
      config:
        server-addr: ${NACOS_ADDR:127.0.0.1:8848}
        namespace: ${NACOS_NAMESPACE:dev}
        file-extension: yml
      discovery:
        server-addr: ${NACOS_ADDR:127.0.0.1:8848}
        namespace: ${NACOS_NAMESPACE:dev}
```

**参考规范**：Spring Boot 官方文档、Spring Cloud Alibaba 官方文档、Feign 官方文档  
**版本**：1.0  
**相关文件**：./AGENTS.md、./AGENTS-java.md  
**参考规范**：Spring Boot 官方文档、Spring Cloud Alibaba 官方文档、Feign 官方文档
