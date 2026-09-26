## 1. 配置承载结构

- [x] 1.1 `agents-defaults.yaml` 增补 `layout.java`：`base_package: "com.tech"` + 基础结构树（含 DDD 四层），验证：YAML 可解析且含 `base_package` 与 `structure`
- [x] 1.2 `agents-defaults.yaml` 增补 Java 微服务变体结构（多模块 + 服务内四层/分层），验证：与基础结构同源、不并列冲突
- [x] 1.3 `agents-defaults.yaml` 增补 `layout.go` / `layout.typescript` / `layout.typescript-vue` / `layout.python` 的结构树，验证：四语言结构均存在

## 2. 语言规范改为指针

- [x] 2.1 `AGENTS-java.md` §三（标准项目结构）、§四（DDD 四层树）删除结构树，改指针 `./agents-defaults.yaml` 的 `layout.java`；保留依赖方向等规则，验证：规范内不再有结构树
- [x] 2.2 `AGENTS-java-spring-cloud.md` §2.1/§2.2 删除结构树，改指针（微服务变体），只保留 gateway/common、Feign 解耦等特有说明，验证：与 java 不再并列两套
- [x] 2.3 `AGENTS-go.md` §3.1、`AGENTS-ts.md` §2.1、`AGENTS-ts-vue.md` §2.1、`AGENTS-python.md` §2.1 的结构树改指针，验证：各文件不再内联结构树

## 3. 包基线名

- [x] 3.1 `com.company` → `com.tech`（`AGENTS-java.md` 3 处、`AGENTS-java-spring-cloud.md` 1 处），验证：无 `com.company` 残留；示例与 `base_package` 一致

## 4. 校验与收尾

- [x] 4.1 运行 `openspec validate centralize-structures-in-defaults --strict`，验证：无 ERROR
- [x] 4.2 运行 `.githooks/check-spec-consistency.sh`，验证：输出 `OK`
- [x] 4.3 扫描确认：6 个语言规范正文不再内联目录树（`├──`/`└──` 结构块），结构仅在 `agents-defaults.yaml`
