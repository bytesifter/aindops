# AndOps 系统概览（架构文档族导航）

AndOps（AI 原生产研工具）是**仓库形态的工具**（不是运行时服务）：以 git 分发「规范 + skill + 安装器」，装配到各目标项目的 `.opencode/`。

本目录按 `../../norms/AGENTS-docs.md` §1.2 架构文档类型枚举分篇（可选类型「安全 / 集成与开放」暂未建）：

| 分篇 | 枚举类型 | 一句职责 |
|------|---------|---------|
| [business.md](business.md) | 业务 | 业务域、能力地图、迭代端到端流程、三条时间线语义 |
| [application.md](application.md) | 应用 | 系统分层、组合根、共享引擎与契约、skill 编排、扩展点 |
| [deployment.md](deployment.md) | 部署 | 分发拓扑、环境、三条时间线部署过程、运行时依赖、常见漂移 |
| [data.md](data.md) | 数据 | 四类数据模型、存储落点、数据流转、数据纪律 |
| [technology.md](technology.md) | 技术 | 技术栈、选型依据、自检基础设施、基础设施立场 |

相关权威源（主题 → 权威源）：

| 主题 | 权威源 |
|------|--------|
| 规范体系路由 / 元规则 | `../../AGENTS.md` |
| 规则正文（语言 / 项目 / 代码 / 测试 / 文档 / 部署 / skill …） | `../../norms/AGENTS-*.md` |
| 愿景 / 未完成清单 | `../roadmap.md` |
| skill 运行手册 | `../ops-skills-manual.md` |
| 安装器 | `../../cli/README.md` |
| skill 行为契约 | `../../openspec/specs/` |

**最后更新**：2026-10-24
**版本**：2.0
**相关文件**：../roadmap.md（愿景 / 未完成清单）、../../norms/AGENTS-docs.md §1.2（架构文档枚举）、../../norms/AGENTS-project.md §6.3（细化链）
