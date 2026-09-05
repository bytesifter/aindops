# AGENTS-openspec.md OpenSpec Skill 协作契约

## 一、tasks.md 组织规则

每个 OpenSpec 变更的 tasks.md **必须**以功能点为单位，按 TDD 循环顺序排列任务（TDD 详细规则见 `./AGENTS-project.md` §6.1）：

| 任务模式 | 说明 | 示例 |
|---------|------|------|
| `编写测试` -> `实现代码` | 同一功能点的测试先于实现 | 登录编写测试 -> 登录实现代码 |
| 测试直接写入 `tests/` | 测试是持久资产，不经过临时目录 | `tests/user-auth.test.ts` |
| 无需改动归类 | 三类任务（代码实现/测试编写/文档更新）通过任务文本关键词自动归类 | `实现`->代码实现、`测试`->测试编写、`文档`->文档更新 |

## 二、Skill 协作规范

以下钩子点定义了各 openspec skill 阶段必须执行的检查动作。执行 openspec skill 时，必须在对应阶段完成检查。

### openspec-propose 阶段

| 触发时机 | 检查动作 | 失败处理 |
|----------|----------|----------|
| tasks.md 创建完成后 | 验证 tasks.md 按"编写测试->实现代码"功能点配对排列 | 提示用户改用功能点配对结构 |
| tasks.md 创建完成后 | 文档影响分析：分析 proposal/design 变更范围，对照映射表（见 `./AGENTS-docs.md` 变更-文档映射章节）判断是否影响文档。命中则生成精确到文件+章节的具体文档任务；未命中则要求 tasks.md 写入豁免声明 `> 本文档变更无需更新：[原因]` | 补充文档任务或豁免声明后重试 |
| tasks.md 创建完成后 | 验证 tasks.md 通过关键词可归出三类任务（代码实现/测试编写/文档更新）各至少一项 | 自动补充缺失任务后告知用户 |
| tasks.md 创建完成后 | 校验程序项目 `openspec/config.yaml` 的 `context` 含目录结构描述 | 阻止 propose 完成，提示补充目录结构到 context |
| tasks.md 创建完成后 | 上游引用完整性：proposal 的 Why/Impact 引用三层上游——① 愿景/路线图（docs/roadmap.md + 任务 ID）；② 架构文档（docs/architecture/ 对应章节）；③ 技术方案（docs/technical/<topic>/，升级类必须）。缺失层须显式标注该层不存在 | 提示补充上游引用或标注缺失层后重试 |

### openspec-apply-change 阶段

| 触发时机 | 检查动作 | 失败处理 |
|----------|----------|----------|
| 开始实施前 | 读取 tasks.md，通过关键词统计三类任务（含"实现"->代码实现、含"测试"->测试编写、含"文档"->文档更新），验证每类至少 1 项 | 提示用户补充缺失类别后重试 |
| 所有任务完成后 | 按关键词分类统计已勾选任务，确认三类各有至少一项已标记完成 | 报告缺失的类别，暂停归档流程 |
| 每项"实现代码"任务完成后 | 立即运行对应测试文件，确认新增测试通过 | 排查并解决失败问题后继续 |

### openspec-archive-change 阶段

| 触发时机 | 检查动作 | 失败处理 |
|----------|----------|----------|
| 归档操作前 | 最终确认 tasks.md 中所有三类任务均已勾选完成 | 阻止归档，提示先完成缺失任务 |
| 归档操作前 | 文档差异验证：若 tasks.md 包含文档任务（非豁免），执行 `git diff --name-only` 确认文档文件出现在差异中；若有豁免声明则确认声明仍有效 | 阻止归档，列出缺失文件 |
| 归档操作前 | 确认 `openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致 | 阻止归档，提示先更新 context |
| 归档操作前 | 确认 `openspec/config.yaml` 协议和技术栈描述与当前代码一致 | 阻止归档，提示先更新 config.yaml |

## 三、项目配置要求与模板

程序项目的 `openspec/config.yaml` 是目录结构的唯一权威源（取代已废弃的 `openspec/project.md`）。openspec 在 propose 与 apply 阶段自动将 `context` 注入 AI 上下文（`<project_context>` 块），使放置规则在写代码时即可见。

### 3.1 必须配置

每个程序项目的 `openspec/config.yaml` **必须**包含 `context`，且 `context` **必须**含目录结构描述（顶层目录职责、放置规则、禁止区）。

### 3.2 config.yaml 模板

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

### 3.3 遗留 project.md 迁移

已存在 `openspec/project.md` 的项目：将其有用内容迁至 `openspec/config.yaml` 的 `context` 后删除该文件。openspec v1.7 已将 `openspec/project.md` 标记为遗留文件，明确推荐迁移至 `context`（「在每次 openspec 请求时注入，比旧 project.md 方式更可靠」）。

## 四、工具用法

OpenSpec 工具详细用法见 openspec 自带 skills：

- `openspec list --json`：查看所有变更
- `openspec status --change "<name>" --json`：查看变更状态
- `openspec instructions <artifact-id> --change "<name>" --json`：获取 artifact 构建指令

openspec skills 位于 `.opencode/skills/openspec-*/`：

| Skill | 用途 |
|-------|------|
| openspec-new-change | 新建变更 |
| openspec-propose | 生成提案 |
| openspec-continue-change | 继续变更 |
| openspec-apply-change | 实施变更 |
| openspec-verify-change | 验证变更 |
| openspec-archive-change | 归档变更 |
| openspec-explore | 探索模式 |

**最后更新**：2026-08-30
**版本**：2.3
**相关文件**：./AGENTS.md（主索引）、./AGENTS-project.md（TDD、质量门禁）、./AGENTS-docs.md（变更-文档映射）
