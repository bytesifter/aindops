# AGENTS-openspec.md OpenSpec Skill 协作契约

## 一、openspec 与规范体系的边界

openspec 与 AGENTS-*.md 是「引擎与规则层」的关系，本小节是边界表述的唯一权威源（§六.7 主题单一权威）：

- **定位**：openspec 是变更加工的**执行引擎**（new / propose / apply / archive）；AGENTS-*.md 是**规则层**，定义引擎的团队约定（worktree 门禁 / 钩子检查 / tasks 组织 / 产物语言）；openspec 工具原生强制的部分（schema 校验 / artifact 结构）不写进规范（§六.10 引用化原则）
- **成果物 vs 加工工具**：规范正文（AGENTS-*.md）与完整文档（`docs/`、`dev-notes/`）是成果物；`openspec/changes/<x>/` 下的产物（proposal / specs / design / tasks）是加工过程，非成果物
- **规范内容变更 [必须] 走 skip_specs**：AGENTS-*.md 变更不建行为 spec（§六.9）；`openspec/specs/` 只保留 skill 行为契约
- **关系继承**：其他项目通过 `AGENTS.md` 指针继承本边界；项目内 openspec 加工项目代码，同样遵守指针指向的 AGENTS-*.md
- **skill 采用声明 [必须] 为指针式**：以 `openspec/specs/<s>/spec.md` 采用 skill 时，[必须] 只声明采用与指向，[禁止] 复述 skill 内部 `references/` 的行为正文（该规则由 `./norms/AGENTS-skill.md` 委派至本规范）
- **自指闭环**：本规范（及整个 AGENTS-*.md）的修改也走 openspec 加工——修宪走修宪程序

## 二、tasks.md 组织规则

tasks.md 组织规则（功能点配对、测试落位、三类任务归类）见 `./norms/AGENTS-test.md` §四.1。

## 三、Skill 协作规范

以下钩子点定义各 openspec skill 阶段必须执行的检查。执行 openspec skill 时必须在对应阶段完成检查；检查所依据的规则正文见「依据」列所指文件，本节不复述。

### openspec-propose 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| tasks.md 创建后 | tasks.md 按功能点配对（编写测试 → 实现代码） | `./norms/AGENTS-test.md` §四.1 |
| tasks.md 创建后 | 文档影响分析，生成文档任务或豁免声明 | `./norms/AGENTS-docs.md` §三 |
| tasks.md 创建后 | 三类任务（代码实现/测试编写/文档更新）各至少一项 | `./norms/AGENTS-test.md` §四.1 |
| tasks.md 创建后 | `openspec/config.yaml` 的 `context` 含目录结构描述 | `./norms/AGENTS-openspec.md` §4.1 |
| tasks.md 创建后 | 上游引用完整性（愿景/架构/技术方案，缺层显式标注） | `./norms/AGENTS-project.md` §6.3 |

### openspec-apply-change 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| 开始实施前 | 三类任务各至少一项 | `./norms/AGENTS-test.md` §四.1 |
| 每项「实现代码」完成后 | 运行对应测试并确认新增测试通过 | `./norms/AGENTS-test.md` §四.2 |
| 所有任务完成后 | 三类已勾选任务各有至少一项 | `./norms/AGENTS-test.md` §四.1 |

### openspec-archive-change 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| 归档前 | 当前 worktree 处于 master 分支（feature worktree 不执行归档） | `./norms/AGENTS-openspec.md` §六 |

> 归档动作前，原 5 项前置检查中的 4 项质量判据（三类任务均已勾选完成 / 文档差异验证或豁免 / `config.yaml` 目录结构一致 / `config.yaml` 协议与技术栈一致）已**前移至合并门禁**（`and-admit` 合并门禁，读取 feature 侧产物，见 `skills/and-admit/references/integration-standards.md` §三）；归档动作保留「master 分支」位置约束，openspec 工具原生 validate 作第二道防线。

## 四、项目配置要求与模板

程序项目的 `openspec/config.yaml` 是目录结构的唯一权威源（取代已废弃的 `openspec/project.md`）。openspec 在 propose 与 apply 阶段自动将 `context` 注入 AI 上下文（`<project_context>` 块），使放置规则在写代码时即可见。

### 4.1 必须配置

每个程序项目的 `openspec/config.yaml` [必须]包含 `context`，且 `context` [必须]含目录结构描述（顶层目录职责、放置规则、禁止区）。

### 4.2 config.yaml 模板

公共规范仓库只提供模板（占位符），不含任何具体目录名或技术栈；具体内容由每个项目自填：

```yaml
schema: spec-driven

context: |
  # 目录结构
  <顶层目录及职责 -- 每个项目自填>
  # 放置规则
  <按文件类型/模块的归属 -- 每个项目自填>
  # 禁止区
  <不可放置的位置 -- 每个项目自填>

# 可选：apply 阶段行为强化（advisory，openspec 原生注入，不可阻断）
operations:
  apply:
    guidance:
      - 新建文件前依据 context 目录结构确定目标目录；无法确定时暂停询问
      - 新建文件后自检路径符合 context 描述；不符则移动修正
```

### 4.3 遗留 project.md 迁移

已存在 `openspec/project.md` 的项目：将其有用内容迁至 `openspec/config.yaml` 的 `context` 后删除该文件。openspec 已将 `project.md` 视为遗留，推荐迁移至 `context`（`context` 会在每次请求时注入，比旧 `project.md` 方式更可靠）。

## 五、工具用法

OpenSpec 工具用法与 skill 清单以 openspec **自带 skills** 与 `openspec --help` 为准；本仓库不固化具体 skill 名与子命令（随工具版本变化）。

## 六、worktree 分治

### 生成与实施（feature worktree）

- [禁止] 在 master worktree 执行 `openspec new change` / `openspec propose` / `openspec apply-change`
- [必须] 新 change 的生成与实施在 feature worktree（opencode 沙箱 / feature 分支 worktree）执行

### 归档时机（master 分支）

- [必须] 归档（含 spec 合并进主 spec）在 **master 分支**上执行
- [禁止] 在 feature worktree 上执行归档；feature 合入 master 后再归档
- [必须] 归档动作在 feature 分支合并进 master **之后**执行（`and-admit` 合并门禁通过后自动合并，归档随合并后执行）；合并门禁未过 → 不归档，未合并原因记集成收口报告

**最后更新**：2026-10-04
**版本**：2.10
**相关文件**：../AGENTS.md（主索引）、./norms/AGENTS-test.md（TDD、质量门禁）、./norms/AGENTS-docs.md（变更-文档映射）
