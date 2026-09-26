## Why

现有 audit-upstream-docs skill 把规范知识（文档类型、落点、结构要求、规范来源章节）写死在 SKILL.md 与 references 里：规范一改就要重写 skill。文档类型与位置本应是规范的产品，应在审计执行时从规范中识别抽取，而非 skill 自带快照。

## What Changes

- 新增 skill `audit-design-system`：规范驱动引擎，替代 audit-upstream-docs 的设计思路（旧 change 与旧 skill 已删除）
- **规范引导发现**：Step 0 读项目根 AGENTS.md 指针 → 定位规范体系 → 判定项目类型 → 确定适用规范集
- **自动抽取文档模型（=门禁）**：Step 1 从规范文本抽取 doc_types 及每类的 location/structure/content，每条抽取必引「规范依据（文件+条款）」；规范冲突或空缺 → 中断，只报事实，不审计文档
- **三关校验**：Step 2-4 位置/结构/内容对照抽取出的模型校验文档，模型内容全部运行时抽取，skill 不写死任何类型/路径
- **报告**：Step 5 文档不合规输出 规范依据/现状/修改方向；规范不合规只报冲突清单；只读不自动修
- **根 AGENTS.md 规范条款**：在用户级 AGENTS.md 写入「程序项目根 AGENTS.md 应为入口指针，指向规范体系与 config.yaml，禁止复制权威源内容」条款，使根引导成为可抽取的文档类型之一

## Capabilities

### New Capabilities

- `design-system-audit`: 规范驱动的程序项目设计文档体系合理性校验——规范引导发现、自动抽取文档模型（门禁）、位置/结构/内容三关校验、双口径只读报告，以及根 AGENTS.md 指针式入口规范条款

### Modified Capabilities

（无）

## Impact

- 新增 `skills/audit-design-system/`（SKILL.md + references/，无 lint.py），部署到用户级 skills 目录
- 修改用户级 `AGENTS.md`（根目录规范引导条款）
- 旧 `add-upstream-doc-audit` change 与 `audit-upstream-docs` skill 已删除（设计被本 change 取代）
- 不新增 openspec 规范规则；判定标准从既有 AGENTS 规范运行时抽取
