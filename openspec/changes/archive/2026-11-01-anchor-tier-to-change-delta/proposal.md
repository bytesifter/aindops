# Proposal

## Why

合并门禁的档位判据（档位 1 无代码实现任务 / 档位 2 含代码实现任务）当前由 `has_code_tasks()` 实现：扫描 `tasks.md` 每个任务行，**行内出现「实现」二字即判为代码实现任务**。这条判据把**任务行里引用的他处原文**当成了**本任务的动作**——`sweep-norm-topic-authority-residue` 的 18 个任务行中有 4 行命中「实现」，全部来自引用待修订的规范原文（如 `凡含「实现代码」任务的 change…`），使一个纯规范文本变更被判为档位 2，被迫补三层测试证据或走显式豁免。

同一缺陷还制造了一条**隐形写作文禁忌**：tasks.md 里不能出现「实现」二字，否则被判带代码——而「清扫规范中『实现代码』相关表述」这类变更**必须**引用该词才能说清要改什么。要求作者回避某个词，是判据缺陷而非作者责任。

简单的对症修法（扫描前剥离引号 / 代码跨度）经实测不成立：即便按嵌套引号剥离，本 change 仍有 1 行命中（`（无实现任务则不适用）` 位于嵌套引号内层），且会让 9 个已归档 change 由档位 2 翻为档位 1，其中包含真实代码任务。**启发式判据无法靠调整扫描窗口修准**。

## What Changes

- `skills/_shared/worktree_merge_check.py`：**档位判据换锚**——由「任务文本关键词」改为「change 增量产物类型」：增量（相对合并基）中文件全部为 `.md` 时判档位 1，否则判档位 2；任务关键词降为**增量不可得**（非 git 环境等）时的兜底，保持既有语义。判定结果新增 `tier_basis`（`delta` / `task_keywords`）留痕字段，其余输出契约（`allowed` / `tier` / `reasons` / `per_layer` / `task_completeness`）不变。
- `skills/and-feature-admit/references/integration-standards.md` §三：改写档位判据表述，并写明两个消费者分工——**任务三类分类（关键词）服务 propose / apply 钩子**（测试下限、文档任务，面向人可读），**门禁档位只看增量事实**（面向机械判定）。
- `skills/and-feature-admit/SKILL.md`：门禁义务行同步判据口径（一句话）。
- `skills/_shared/tests/test_worktree_merge_check.py`：新增用例覆盖换锚后的三态（纯 `.md` 增量 → 档位 1；含非 `.md` 增量 → 档位 2；增量不可得 → 回退关键词）。

## Capabilities

### New Capabilities

- 无——本变更不引入系统能力

### Modified Capabilities

- 无——门禁档位是 `and-feature-admit` 的编排判据（skill 内部标准），不构成能力级行为声明；按 `AGENTS.md` §六.9 本项目不设能力 spec 目录，`.openspec.yaml` 置 `skip_specs: true`

## Impact

- **改动面**：`skills/_shared/worktree_merge_check.py`（判据实现）、`skills/and-feature-admit/`（内部标准 + 编排一句话）、`skills/_shared/tests/test_worktree_merge_check.py`（用例）；不触及 `norms/`、`cli/`、`deploy/`、`.opencode/`
- **不复述规范正文**：`norms/AGENTS-openspec.md` §二的三类任务关键词归类规则**不改**——它服务于 propose / apply 钩子，与门禁档位是不同消费者；本变更只改门禁侧的判据选择，并在 skill 内部标准里记明分工
- **行为变化**：纯 `.md` 增量的 change 不再进入 G3（不再需要测试计划或显式豁免）；含非 `.md` 增量的 change 仍需三层证据——含 `deploy/project.yaml` 等声明面改动（保守：非 `.md` 一律视为行为产物）
- **不可逆性**：档位只影响「是否要求测试证据」，不影响合并动作本身；已归档 change 的既往判定不回改
- **验证方式**：单元测试（新增用例）+ 对 `sweep-norm-topic-authority-residue` 的真实增量做一次判定复算（期望由档位 2 变档位 1）
