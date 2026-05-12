# AGENTS-docs.md 项目文档编写规范

## 一、规范

### 1.1 根目录文件

| 优先级 | 文件 | 要求 |
|--------|------|------|
| [必须] | `README.md` | 项目入口：简介、特性、快速开始 |
| [必须] | `LICENSE` | 明确开源许可证 |
| [必须] | `.gitignore` | Git 忽略文件 |
| [推荐] | `CONTRIBUTING.md` | 贡献指南 |
| [推荐] | `CODE_OF_CONDUCT.md` | 行为准则 |
| [推荐] | `CHANGELOG.md` | 版本变更记录（SemVer） |
| [推荐] | `.editorconfig` | 编辑器配置 |

### 1.2 文档目录结构

详细文档存放在 `docs/` 目录。档位由项目名后缀决定：`-example` 结尾为示例项目（A 档），否则为正式项目（B 档）。

**[必须] A 档（示例项目，项目名以 `-example` 结尾）：**

```
docs/
├── getting-started/   # 安装和快速上手
└── user-guide/        # 核心概念和用法
```

**[必须] B 档（正式项目，非 `-example` 项目）：**

```
docs/
├── getting-started/   # 安装和快速上手（installation.md, quick-start.md）
├── user-guide/        # 核心概念、教程、最佳实践（concepts.md, tutorials.md）
├── api-reference/     # API 接口文档（overview.md, endpoints.md）
├── developer-guide/   # 架构和开发贡献（architecture.md, development.md）
└── assets/            # 图片等静态资源（images/, diagrams/）
```

### 1.3 文档类型定位

| 类型 | 面向 | 重点 |
|------|------|------|
| 入门文档 | 新手 | 5 分钟内上手 |
| 概念文档 | 学习者 | 设计哲学和核心思想 |
| 教程文档 | 用户 | 步骤引导完成任务 |
| 参考文档 | 开发者 | 详尽参数和 API |
| 架构文档 | 开发者 | 系统设计和实现 |

### 1.4 格式要点

- [必须] 使用 `.md` 格式，编码 UTF-8，换行符 LF
- [推荐] 标题层级清晰（`#` 到 `######`），代码块标注语言类型
- [推荐] 表格展示结构化数据，引用块突出重要信息
- [参考] 用 Mermaid 绘制流程图、时序图

---

## 二、LLM 工作流指南

### 2.1 项目识别

LLM 进入项目后检查文档比例和项目名称特征，判断是否为文档密集型项目，据此选择规范并声明：
- **文档项目**："检测到文档密集型项目，应用 AGENTS-docs.md 规范"
- **混合项目**："项目包含重要文档组件，同时应用技术栈规范和文档规范"

### 2.2 检查清单

**进入项目时：**
- [ ] 检查核心文档文件是否存在
- [ ] 确认规范选择并明确声明
- [ ] 识别项目档位（A/B）

**文档质量：**
- [ ] README 包含必需章节
- [ ] 目录结构符合对应档位
- [ ] Markdown 格式合规
- [ ] 内容清晰完整
- [ ] 内部和外部链接有效
- [ ] 术语和风格一致
- [ ] 文档可读性良好
- [ ] 文档版本与代码版本一致

### 2.3 文档编写要点

| 文档类型 | 必须包含 |
|----------|---------|
| README.md | 简介、特性、快速开始、安装、使用示例 |
| API 文档 | 端点说明、参数说明、请求示例、响应示例 |
| 教程文档 | 步骤说明、代码示例、预期结果 |
| 架构文档 | 系统概览、组件说明、数据流、部署说明 |

---

**参考链接**：[Standard Readme](https://github.com/RichardLitt/standard-readme) · [Keep a Changelog](https://keepachangelog.com/) · [Contributor Covenant](https://www.contributor-covenant.org/)

---

**最后更新**：2026-05-09
**适用范围**：所有项目文档编写和维护
**参考规范**：AGENTS.md（总规范）
