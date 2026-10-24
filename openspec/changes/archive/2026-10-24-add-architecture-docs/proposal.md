# Proposal

## Why

`docs/architecture/` 目前只有一篇 158 行的 `README.md`（「系统概览 v1.4」），全部架构叙述挤在一个入口文件里。对照 `./norms/AGENTS-docs.md` §1.2 的架构文档类型枚举（业务 / 应用 / 部署 / 数据 / 技术五类必备，按枚举分篇），现状缺全部五个必备分篇；且「README / 系统概览」不是枚举类型，承载完整架构内容属「未定义文档类型」，`and-design-system-audit` 审计时会标注「需人工确认归属」。README 的角色应是目录导航（项目入口：简介、快速开始），不是内容载体。

同时，细化链（`./norms/AGENTS-project.md` §6.3：愿景 → 架构 → 技术方案 → change）中架构层是下游 `docs/technical/` 与 change 的引用上游——单篇概览没有分篇锚点，下游只能引用整篇。

## What Changes

- 新建五篇枚举分篇（内容主体迁移自现有 README，迁移即删、不复制）：
  - `docs/architecture/business.md` 业务架构：业务域划分（规范域 / 技能执行域 / 审计校验域 / 安装分发域）、能力地图、迭代端到端流程、三条时间线语义分工（现 README §3 + §4 业务面 + 新写「为什么这样切域」）
  - `docs/architecture/application.md` 应用架构：系统分层与组件、组合根（`and init` / `and update` 装配）、`_shared` 共享引擎、skill 间编排、四条契约缝合点（现 README §2 + §3 + §5 + §7）
  - `docs/architecture/deployment.md` 部署架构：分发拓扑（源仓库 → git → 目标项目 `.opencode/`）、环境清单、三条时间线部署面、运行时依赖、常见漂移（现 README §4 部署面 + §7 漂移，重画拓扑图）
  - `docs/architecture/data.md` 数据架构：无数据库的文件形态总述、四类数据模型（声明面 / 证据面 / 契约面 / 规则面）、存储落点表、数据流转图（现 README §2 声明面 + §6）
  - `docs/architecture/technology.md` 技术架构：技术栈清单、选型依据、自检基础设施（`check_*` 检查器族）、基础设施立场——本篇为全新内容（现 README 几乎空白）
- `docs/architecture/README.md` 瘦身为约 30 行导航：一段定位 + 分篇索引表 + 指针（`../roadmap.md`、`../ops-skills-manual.md`、`cli/README.md`），原内容迁出即删
- 可选枚举类型（安全 / 集成与开放）本轮不建，按「文档类型有无决定」
- 假设记录：分篇文件名为项目自定的英文 kebab-case（`agents-defaults.yaml` 的 `layout.docs` 只锁定 `architecture/` 目录落点，未定内部文件名）
- **不改动** `norms/`、`skills/`、`cli/`、`openspec/`、`articles/`、根 `README.md` 与 `docs/roadmap.md`

## Capabilities

### New Capabilities

（无——本 change 只重组与补齐 `docs/` 文档产物，不引入系统行为。）

### Modified Capabilities

（无——无 spec 级行为变更。）

> 本 change 无 spec 级行为变更，仅文档结构治理；`.openspec.yaml` 已置 `skip_specs: true`（沿用 2026-10-07-add-skill-dev-survey-article 的文档类 change 惯例）。
> 上游引用说明：上游愿景层 `docs/roadmap.md` 已存在且不需变更；本 change 产物即细化链中的架构层本体；技术方案层不存在（本 change 为文档结构治理，非升级类迭代，不触发 `docs/technical/` 必需）。

## Impact

- 新增：`docs/architecture/` 下 5 个分篇文件；重写：`docs/architecture/README.md`（瘦身）。
- 引用关系：五篇分篇互设指针（业务流程 ↔ 部署拓扑、契约缝合点归应用篇被部署篇引用）；每篇结尾保留「最后更新 / 版本 / 相关文件」元数据（随现有 README 惯例）。
- 细化链影响：架构层从 1 篇变 6 篇，下游 `docs/technical/<topic>/` 与后续 change 获得分篇引用锚点。
- 无 API、依赖或运行时影响；不触碰规范正文与 skill 行为契约。
