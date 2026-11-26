# Java Spring Cloud 代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**团队层**（团队约定，团队可整份改，项目可声明特例）；父规则（跨语言通用 / 注释原则）见 `./AGENTS-code.md`；加载条件：命中该语言栈。
> 类型：**规范正文**

- 版本接线：同 `./AGENTS-code-java.md`（`build.gradle*`；Spring Boot BOM 定依赖版本）；未声明取 `toolchain.java`
- 遵循 Spring（https://docs.spring.io/）与 Spring Cloud Alibaba（https://sca.aliyun.com/）官方文档
- [必须] 配置统一 `@ConfigurationProperties`（[禁止] 散落 `@Value`）；服务间调用用 OpenFeign + `fallback` / `fallbackFactory`（[禁止] 裸 RestTemplate）
- [必须] Controller 统一返回 `Result<T>`（[禁止] 直接返回实体）；全局唯一 `@RestControllerAdvice`
- Nacos：Data ID 命名 `{应用名}-{环境}.{格式}`；命名空间按环境划分、Group 按业务域划分
- 静态检查工具：同 `./AGENTS-code-java.md`（`spotless`）；推荐命令 `./gradlew spotlessCheck`
- 项目结构默认见 `./norms/agents-defaults.yaml` 的 `layout.java`（`spring_cloud`）

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
