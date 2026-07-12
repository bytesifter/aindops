#
 AGENTS.md 团队统一开发规范索引

本文档为 AGENTS 规范体系的路由表，**所有开发者（含 AI 辅助开发）进入项目后优先阅读本文档**，根据以下步骤加载对应专项规范。

## 一、规范体系

> 以下规范文件位于当前目录中。

### 通用层

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS.md** | 规范体系路由表（本文件） | 所有人 |
| **./AGENTS-project.md** | 项目形态判定（单一项目 / 多项目仓库） | 所有项目 |
| **./AGENTS-openspec.md** | OpenSpec 开发流程、质量门禁、冲突处理 | 所有人 |
| **./AGENTS-comments.md** | 代码注释规范（原则、场景、格式、AI 策略） | 所有项目 |
| **./AGENTS-docs.md** | 文档、README 编写规范 | 所有项目 |
| **./AGENTS-feishu.md** | 飞书 CLI 集成规范 — URL 路由、文档读写、认证规则 | 所有项目 |

### 文档项目

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS-worknotebook.md** | 纯文档项目结构、临时文件管理、加载规范 | 纯文档项目 |

### Java 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS-java.md** | Java 编码规范、工程结构、DDD、安全 | Java 项目 |
| **./AGENTS-java-spring-cloud.md** | Spring Cloud + Nacos 微服务技术栈规范 | Java Spring Cloud 项目 |

### TypeScript 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS-ts.md** | TypeScript 代码规范、Bun 工具链、类型系统 | TypeScript 项目 |
| **./AGENTS-ts-vue.md** | Vue 3 + TypeScript 框架专项规范 | Vue 前端项目 |

### Python 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS-python.md** | Python 代码规范、工具链、应用 | Python 项目 |

### Go 技术栈

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS-go.md** | Go 代码规范、工具链、项目结构 | Go 项目 |

## 二、使用方式

进入项目后按以下步骤执行：

1. **Step 1 — 项目形态判定**：读取 `./AGENTS-project.md`，判定当前项目是"单一项目"还是"多项目仓库"
2. **Step 2 — 技术栈规范加载**：根据判定结果，读取对应语言的技术栈规范文件
3. **Step 3 — 通用规范加载**：读取 `./AGENTS-openspec.md`、`./AGENTS-comments.md`、`./AGENTS-docs.md`、`./AGENTS-feishu.md`
4. **Step 4 — 冲突处理**：遇规范冲突按 `./AGENTS-openspec.md` 冲突处理原则裁决

**最后更新**：2026-06-26