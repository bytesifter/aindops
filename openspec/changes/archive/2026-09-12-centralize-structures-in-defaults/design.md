## Context

动机见 `proposal.md` - Why。承接 B3a「默认值与规范分离」与 B2「主题单一权威」：结构是默认值，应单一来源。当前 `openspec/` 有活动 change（本 change 与 `unify-norm-markers`）。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 各语言结构（含目录树）集中到 `agents-defaults.yaml`，唯一来源
- 消除 java ↔ spring-cloud 结构重复 / 冲突
- 包基线名作为默认值放配置

**Non-Goals:**
- 不改模态 / 空格（属 `unify-norm-markers`）
- 不改各语言的语法 / 工具链 / 方言内容
- 不新增「父默认 + 专项覆盖」条款（唯一来源后不需要）

## Decisions

### 决策1：配置承载结构

**选择**：`agents-defaults.yaml` 增补：

```yaml
layout:
  java:
    base_package: "com.tech"
    structure: |
      <Java 包/模块结构树>
  java-spring-cloud:        # 或并入 java 的微服务变体（见决策2）
    structure: |
      <微服务多模块 + 服务内结构树>
  go:  { structure: "..." }
  typescript: { structure: "..." }
  typescript-vue: { structure: "..." }
  python: { structure: "..." }
```

**理由**：结构是默认值、随项目/组织变化；放配置可迭代，规范稳定。

**替代方案**：结构留规范、只把包名放配置——否决，用户明确「结构也是默认推荐，放配置」。

### 决策2：spring-cloud 结构归入 Java 变体

**选择**：微服务结构作为 `layout.java` 的一个变体（如 `layout.java.spring_cloud_structure`），与基础结构同处一个来源；`AGENTS-java-spring-cloud.md` 只引用它并补充其独有的模块说明（gateway/common、Feign 解耦）。

**理由**：避免 java 与 spring-cloud 各一套并列冲突；同源。

### 决策3：规范保留规则、只移结构

**选择**：规范保留「概念与原则」（Java 用包分层、DDD 分四面、依赖方向由外向内、命名风格），删除**目录树**，改为指针。

**理由**：规则稳定、属语言约定；结构是默认值、可换。

### 决策4：包基线名 `com.tech`

**选择**：`base_package: "com.tech"` 作为组织基线默认；示例按配置显示。

## Risks / Trade-offs

- [YAML 放目录树笨重] → 用块标量（`|`）承载，可接受；换取唯一来源
- [指针跳转、读者要多看一处] → 规范中给一句摘要 + 明确指针
- [迁移遗漏某语言结构] → tasks 逐语言列点，末项扫描「规范内不再有结构树」
- [配置与规范语义脱节] → 规范指针句统一格式「结构见 `./agents-defaults.yaml` 的 `layout.<lang>`」

## Migration Plan

- apply：先扩 `agents-defaults.yaml` → 逐语言删结构树改指针 → 扫描校验
- 回滚：规范文件与配置可 git 还原
- 归档：无 spec 变更（`skip_specs`）

## Open Questions

（无）
