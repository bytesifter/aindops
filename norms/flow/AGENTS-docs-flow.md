# AGENTS-docs-flow.md 文档流程规范（流程层）

> 归属：**流程层**（AINDops 内置流程，可调整与扩充，机制另立）；文档类型 / 目录结构 / 落点见 `./norms/core/AGENTS-docs.md`；加载条件：文档编写 / 变更映射判定（见 `./AGENTS.md` §二）。
> 类型：**规范正文**

## 一、LLM 工作流指南

### 1.1 项目识别

LLM 进入程序项目后，声明应用 AGENTS-docs.md 规范：

- **程序项目**："检测到程序项目，加载 AGENTS-docs.md 规范"

### 1.2 检查清单

**进入项目时：**
- [ ] 检查核心文档文件是否存在
- [ ] 确认规范选择并明确声明


**文档结构：**
- [ ] 目录结构符合规范（docs/ 必建；子目录按文档类型有无）
- [ ] articles/ 目录结构符合规范（如有宣传文章）

**文档质量：**
- [ ] README 包含必需章节
- [ ] Markdown 格式合规

**Markdown 格式：**
- [ ] 无 `---` 分割线
- [ ] 标题层级未跳级
- [ ] 代码块已标注语言类型
- [ ] 列表符号统一

**文档内容：**
- [ ] 内容清晰完整
- [ ] 内部和外部链接有效
- [ ] 术语和风格一致
- [ ] 文档可读性良好
- [ ] 文档版本与代码版本一致
- [ ] 文档语言统一为中文（技术专有名词除外）

### 1.3 文档编写要点

| 文档类型 | 必须包含 |
|----------|---------|
| README.md | 简介、特性、快速开始、安装、使用示例 |
| API 文档 | 端点说明、参数说明、请求示例、响应示例 |
| 教程文档 | 步骤说明、代码示例、预期结果 |
| 概念文档（`docs/concepts/<topic>/`，类型身体见 §1.3） | 按主题类型选骨架（解释型 / 对比型 / 机制型，见 §1.3）+ 头部声明行（`真值锚：不朽端 / 真值锚：精确端`）+ 附录台账（不朽端证据带 as-of 戳） |
| 架构文档（docs/architecture/ 按枚举分篇） | 架构文档族整体覆盖系统概览/组件说明/数据流/部署说明；单篇按枚举类型含相应组成 |

## 二、变更-文档映射规则

以下映射表定义什么变更类型必须同步修改什么文档文件。propose 阶段根据此表生成具体文档任务，archive 阶段根据此表验证文档差异。

| 变更类型 | 判断关键词 | 必须修改的文档 |
|---------|-----------|--------------|
| 新增/修改 API 端点 | "接口""API""端点""路由" | `docs/api-reference/` 对应文件 |
| 新增功能/用户可见特性 | "新增""功能""特性""feature" | `README.md` + `docs/user-guide/` 对应文件 |
| 新增/修改配置项 | "配置""参数""选项""config" | `docs/getting-started/` 或 `docs/user-guide/` 配置章节 |
| 架构/模块结构调整 | "架构""模块""重构结构""拆分" | `docs/architecture/` 对应文件 |
| 立项材料变更 | "charter""立项""愿景""路线图""北极星" | `docs/charter.md` |
| 安装/部署/构建变更 | Dockerfile/docker-compose/构建脚本 | `docs/getting-started/installation.md` |
| 破坏性变更 | "breaking""不兼容""移除""废弃" | `CHANGELOG.md` + 所有受影响文档 |
| 契约 / 破坏性变更影响下游项目 | "契约""接口""BREAKING""下游""外仓" | `dev-notes/feature/<YYYY.MM.DD>-<迭代>/requirements.md`（下游承接项） |
| 技术方案/设计决策变更 | "技术方案""设计决策""技术文档""docs/technical" | `docs/technical/<topic>/` 对应文件 |
| 上游事实变更影响概念文档正文事实 | "上游数值""版本""接口符号""概念文档" | `docs/concepts/<topic>/` 对应文件（仅声明 `真值锚：精确端` 的篇目随改；`真值锚：不朽端` 零义务） |
| skill 新增/退役/重命名 | "skill""新增""退役""重命名""SKILL.md" | `docs/reference/skill-map.md`（§3 加删行 + §5 计数）+ `docs/reference/mode-matrix.md`（§2 对应行）；退役/重命名另登记 `norms/core/retired-names.yaml`（old→new，一行多新名允许） |

**规则说明：**

- 目标文档文件不存在时，文档任务应包含创建该文件及必要的父目录
- 映射表依赖关键词匹配，用户可手动调整 tasks.md 中的文档任务，映射表仅作兜底
- 纯内部变更（对外接口、行为、配置无变化）允许豁免声明：`> 本文档变更无需更新：[原因]`
- 「契约 / 破坏性变更影响下游项目」面向下游项目的承接记录（见 `./norms/core/AGENTS-docs.md` §1.8），与本项目对外文档的「破坏性变更」行（`CHANGELOG.md`）并行、互不替代
- 概念文档行的同步触发只命中声明 `真值锚：精确端` 的篇目；声明 `真值锚：不朽端` 的篇目零同步义务，其台账过时不触发文档任务（端别判据见 §1.3）
- skill 行的 mode 清单投影以 `./norms/core/AGENTS-skill.md:104` 唯一投影条款为准（mode 行只进 mode-matrix，不进 skill-map）
- 不改 skill 集合的纯内部调整（mode 行修正、references 小改）按本节「纯内部变更」豁免声明条款处理，映射行不新设豁免通道
- 退役 / 重命名的 `norms/core/retired-names.yaml` 登记为硬义务、不在豁免范围

**参考链接**：[Standard Readme](https://github.com/RichardLitt/standard-readme) · [Keep a Changelog](https://keepachangelog.com/) · [Contributor Covenant](https://www.contributor-covenant.org/)

**最后更新**：2026-12-13
**版本**：1.2
**相关文件**：`./norms/core/AGENTS-docs.md`（文档类型与落点）、`./norms/core/AGENTS-project.md`（细化链）
