## Why

现有审计家族覆盖设计侧与 change 侧，但代码侧存在空白：`audit-design-system` 审设计文档体系合不合规（文档壳），`audit-openspec` 审 change 是否沿细化链细化（change↔上游设计）。没有任何 skill 校验**真实代码与设计声明是否自洽**——设计承诺了没落地（空头设计）、代码里长出了设计没声明的实体（包/模块凭空出现）、实现方式与设计冲突（跑偏）、代码风格不符合规范条款。openspec 的 apply/archive 只管单次 change 的 diff 落地，不负责项目级整体设计自洽。`openspec/config.yaml` 作为目录结构唯一权威源，在现有审计中只被当"权威源参照物"（查 AGENTS.md 有没有复制它），自身从未被审计。

## What Changes

- 新增 skill `audit-implementation`：程序项目**实现侧体检**，设计驱动（判定标准从项目设计声明运行时抽取，不写死）
- **四类声明源**运行时抽取：① openspec（config.yaml context 目录结构 + change 产物）；② 规范（AGENTS-*.md 语言规范中的命名/格式化/注释/常量规则）；③ 架构文档（模块划分/技术选型/数据模型/部署/安全/集成）；④ 技术方案（包名规范/实现决策）
- **双向对照**代码证据（目录树/包名/依赖清单/import/格式化工具运行结果），四种判定态：自洽 / 空头设计（声明无实现）/ 无依据（实现无声明）/ 跑偏（实现与声明冲突）
- **config.yaml 纳入审计**：其 `context` 目录结构描述作为第一声明源，精确对照真实目录/包结构
- **代码风格可机检**：规范中的命名规则、行宽、格式化工具条款（表格化）直接比对代码
- **边界**：不审代码质量（风格/性能/坏味道本身），除非规范有对应条款；不审计 openspec change 的 diff 落地（openspec 职责）
- 只读不自动修：报告输出「声明源/依据/现状/修改方向」，保留规范 [必须]/[推荐] 语气

## Capabilities

### New Capabilities
- `implementation-audit`: 程序项目实现侧审计——从四类声明源（openspec/规范/架构/技术方案）运行时抽取声明与规则清单，对照真实代码结构、依赖与命名，输出自洽/空头/无依据/跑偏四种判定态的只读报告；config.yaml context 目录结构作为第一声明源精确对照

### Modified Capabilities
（无）

## Impact

- 新增 `skills/audit-implementation/`（SKILL.md + references/，无确定性脚本或含轻量辅助脚本，部署惯例同 audit-design-system）
- 同步部署到用户级 skills 目录 `~/.config/opencode/skills/audit-implementation/`
- 不新增 openspec 规范规则；判定标准从既有 AGENTS 规范与项目设计文档运行时抽取
- 不修改 `design-system-audit` / `openspec-upstream-audit` 既有能力（config.yaml 在实现审计中被覆盖，设计侧审计的 config.yaml 缺口属后续事项）
