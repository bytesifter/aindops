#
 AGENTS.md 团队统一开发规范索引

本文档为 AGENTS 规范体系的主索引文件，**所有开发者（含 AI 辅助开发）进入项目后优先阅读本文档**，根据项目类型和技术栈选择对应专项规范。

## 一、规范体系

### 通用层

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **AGENTS.md** | 规范体系索引、跨栈通用原则 | 所有人 |
| **AGENTS-openspec.md** | OpenSpec 开发流程、质量门禁、冲突处理 | 所有人 |
| **AGENTS-project.md** | 项目形态判定（Monorepo/Multirepo）、-example 匹配规则 | 所有项目 |
| **AGENTS-docs.md** | 注释、文档、README 规范 | 所有项目 |

### Java 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **AGENTS-java.md** | Java 编码规范、工程结构、DDD、安全 | Java 项目 |
| **AGENTS-java-spring-cloud.md** | Spring Cloud + Nacos 微服务技术栈规范 | Java Spring Cloud 项目 |

### TypeScript 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **AGENTS-ts.md** | TypeScript 代码规范、Bun 工具链、类型系统 | TypeScript 项目 |
| **AGENTS-ts-vue.md** | Vue 3 + TypeScript 框架专项规范 | Vue 前端项目 |

### Python 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **AGENTS-python.md** | Python 代码规范、工具链、应⽤（含示例简化规范） | Python 项目 |

### Go 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **AGENTS-go.md** | Go 代码规范、工具链、项目结构 | Go 项目 |

## 二、使用方式

1. **项目形态判定**：进入项目后优先使用 `AGENTS-project.md` 判定项目形态（Monorepo / Multirepo / 示例项目）
2. **技术栈选择**：根据判定结果选择对应技术栈的专项规范
3. **流程遵守**：所有变更必须先走 OpenSpec 流程
4. **冲突处理**：遇规范冲突按 `AGENTS-openspec.md` 冲突处理原则裁决

## 三、跨栈通用原则

- **语言**：所有沟通、注释、文档统一使用**中文**
- **流程**：任何代码编写、功能修改、文件生成前，**必须**遵循 OpenSpec 流程
- **分级**：`-example` 结尾为示例项目，仅需简洁实现；其它为正式项目，全套规范执行
- **项目形态**：LLM 进入项目后优先调用 `AGENTS-project.md` 进行形态判定

---

**最后更新**：2026-05-10