# Java 代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**默认值层**（AndOps 出默认、项目可覆盖；覆盖公式见根 `AGENTS.md` §二）；父规则（跨语言通用 / 注释原则）见 `norms/core/AGENTS-code.md`（项目经根 `AGENTS.md` 指针回读）。

- 版本接线：`build.gradle*`（`sourceCompatibility` / toolchain 块）；未声明取 `toolchain.java`
- 代码风格 / 命名遵循 Google Java Style Guide（https://google.github.io/styleguide/javaguide.html）与 Effective Java
- [必须] 构建工具统一 Gradle（[禁止] Maven）；`repositories` 优先级：`mavenLocal()` → 阿里云镜像（https://maven.aliyun.com/repository/public）→ `mavenCentral()`
- DDD：推荐四层包结构 `interfaces → application → domain ← infrastructure`（domain 最内层零外部依赖）；Repository 接口定义在 domain 层、实现在 infrastructure 层
- 注释格式：Javadoc（`/** ... */`，`@param` / `@return` / `@throws`），原则见 §二
- 静态检查工具：`spotless`（推荐，内置 `google-java-format`）或裸 `google-java-format`；推荐命令 `./gradlew spotlessCheck`
- 项目结构 / 文件命名默认见 `./norms/defaults/agents-defaults.yaml` 的 `layout.java`

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
