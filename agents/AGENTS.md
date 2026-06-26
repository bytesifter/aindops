#
 AGENTS.md 团队统一开发规范索引

本文档为 AGENTS 规范体系的主索引文件，**所有开发者（含 AI 辅助开发）进入项目后优先阅读本文档**，根据项目类型和技术栈选择对应专项规范。

## 一、规范体系

> 以下规范文件位于当前目录（`openspec/agents/`）中。

### 通用层

| 文件 | 用途 | 适用对象 |
|------|------|----------|
| **./AGENTS.md** | 规范体系索引、跨栈通用原则 | 所有人 |
| **./AGENTS-openspec.md** | OpenSpec 开发流程、质量门禁、冲突处理 | 所有人 |
| **./AGENTS-project.md** | 项目形态判定（Monorepo/Multirepo） | 所有项目 |
| **./AGENTS-comments.md** | 代码注释规范（原则、场景、格式、AI 策略） | 所有项目 |
| **./AGENTS-docs.md** | 文档、README 编写规范 | 所有项目 |
| **./AGENTS-feishu.md** | 飞书 CLI 集成规范 — URL 路由、文档读写、认证规则 | 所有项目 |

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

1. **项目形态判定**：进入项目后优先使用 `./AGENTS-project.md` 判定项目形态（Monorepo / Multirepo）
2. **技术栈选择**：根据判定结果选择对应技术栈的专项规范
3. **流程遵守**：所有变更必须先走 OpenSpec 流程
4. **冲突处理**：遇规范冲突按 `./AGENTS-openspec.md` 冲突处理原则裁决
5. **飞书集成**：遇到飞书/Lark/豆包文档链接时，遵循 `./AGENTS-feishu.md` 使用 `lark-cli` 进行文档读写操作

## 三、跨栈通用原则

- **语言**：所有沟通、注释、文档统一使用**中文**（注释规范详见 `./AGENTS-comments.md`）
- **流程**：任何代码编写、功能修改、文件生成前，**必须**遵循 OpenSpec 流程

- **项目形态**：LLM 进入项目后优先调用 `./AGENTS-project.md` 进行形态判定
- **飞书工具**：涉及飞书文档、表格、知识库等飞书生态资源操作时，参考 `./AGENTS-feishu.md` 使用 `lark-cli` 命令，禁止使用 `webfetch` 加载飞书链接

**最后更新**：2026-06-19