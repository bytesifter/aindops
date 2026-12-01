# AINDops — 研发流程，装进项目就能跑

**AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。**

本仓库统一托管团队使用的 `AGENTS*.md` 规范文件、配套技能（`skills/`）与自举安装器（`cli/`）。AINDops 以定义、实现、环境、发布、运营五个活动环组织产品迭代——五环的主语是 AINDops 自身的产品生命周期（自举）；其他产品借用环的能力跑自己的迭代。每个环由 skill 部分（调用面）、机制部分（执行面：入口 / 引擎 / 声明面）与判据部分（判据面：规范与契约的指针）三部分构成。产品的组织坐标随认知迁移，判据（规则 / 门 / 证据 / 回收 / 自举）不变；规范与 skill 是定义环固化出来的耐用产物，同时运行这些环。

> 名字：AINDops = AI Native DevOps（A-I-N-D-O-P-S，逐字母可指认）。AI 在这里是执行者，不是产品的组织原则。

## 特性

- **五环闭环**：定义 / 实现 / 环境 / 发布 / 运营；每环给出目的、触发、对象、负责、门、处置、证据、终态。
- **三部分载体**：调用面（可调用的 skill）、执行面（入口 / 引擎 / 声明面）、判据面（规范与契约的指针）。
- **判定与放行分离**：评估只出 findings 与建议，放行 / 阻断归流程。
- **证据可复核**：`summary.json` + 指纹口径 + 报告 schema，门禁只读机器面。
- **环境可回收**：盘点 / 看管 / 受控废弃 / 本机清理，覆盖 worktree、分支、会话、ns、镜像。
- **自举分发**：`aind init` / `aind update` 把规范入口、skill 命令与副本装配到目标项目。

## 工作方式

```text
定义环 --> 实现环 --> 发布环 --> 运营环
   ^                              |
   +----- 使用反馈 / 使用事故 -----+
        （运营观测 AINDops 在所有安装处的使用行为）

环境环（并行外环）：就绪 --> 供给 --> 部署 --> 盘点 --> 看管 --> 废弃 --> 本机
```

细节见 `docs/architecture/system-model.md`；五环契约见 `docs/reference/loops.md`。

## 仓库内容

| 目录 | 内容 |
|---|---|
| `AGENTS.md` | 规范体系路由表（层归属与加载的唯一权威源） |
| `norms/` | 规范正文与可迭代默认值 |
| `skills/` | 可调用 skill（清单见 `docs/reference/skill-map.md`） |
| `cli/` | 自举安装器 `@aindops/cli` |
| `deploy/` | 部署入口与声明面 |
| `openspec/` | 变更工作台（仅本仓，不设 specs） |
| `docs/` | 项目文档（地图见 `docs/README.md`） |
| `articles/` | 技术文章产物 |
| `dev-notes/` | 迭代、证据、治理与台账 |

## 快速开始

```bash
# 1. 安装 CLI（开发模式）
cd <本仓库>/cli && npm link

# 2. 到目标项目接入
cd <你的项目>
aind init --repo <本仓库>

# 3. 更新
aind update
```

详见 `cli/README.md` 与 `docs/getting-started/quick-start.md`。

## 文档导航

- 产品章程：`docs/charter.md`
- 系统模型：`docs/architecture/system-model.md`
- 五环契约：`docs/reference/loops.md`
- 环资源清单：`docs/reference/skill-map.md`
- 项目接入 / 操作 / 维护：`docs/user-guide/`
- 快速开始：`docs/getting-started/quick-start.md`

## 协作约定

- 规范加载按 `AGENTS.md` §二；修改 `norms/` 或 `skills/` 前对照既有体例，质量由审计 skill 按需校验。
- 工具依赖目录（`node_modules/`）与敏感文件（`.env*`、`*.pem`、`*.key` 等）不入版本库，见 `.gitignore`；`.dsh/` 部署产物随 git 走。

**最后更新**：2026-11-30
**版本**：1.3.0
