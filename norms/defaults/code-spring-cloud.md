# Java Spring Cloud 代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**默认值层**（AndOps 出默认、项目可覆盖；覆盖公式见根 `AGENTS.md` §二）；父规则（跨语言通用 / 注释原则）见 `norms/core/AGENTS-code.md`（项目经根 `AGENTS.md` 指针回读）。

- 版本接线：同 §3.3（`build.gradle*`；Spring Boot BOM 定依赖版本）；未声明取 `toolchain.java`
- 遵循 Spring（https://docs.spring.io/）与 Spring Cloud Alibaba（https://sca.aliyun.com/）官方文档
- [必须] 配置统一 `@ConfigurationProperties`（[禁止] 散落 `@Value`）；服务间调用用 OpenFeign + `fallback` / `fallbackFactory`（[禁止] 裸 RestTemplate）
- [必须] Controller 统一返回 `Result<T>`（[禁止] 直接返回实体）；全局唯一 `@RestControllerAdvice`
- Nacos：Data ID 命名 `{应用名}-{环境}.{格式}`；命名空间按环境划分、Group 按业务域划分
- 静态检查工具：同 §3.3（`spotless`）；推荐命令 `./gradlew spotlessCheck`
- 项目结构默认见 `./norms/defaults/agents-defaults.yaml` 的 `layout.java`（`spring_cloud`）

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
