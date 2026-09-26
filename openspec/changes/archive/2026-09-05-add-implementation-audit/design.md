## Context

程序项目设计自洽存在空白：audit-design-system 审文档壳、audit-openspec 审 change 与上游设计的一致性，均未对照真实代码。本 change 新增实现侧审计 skill。动机与范围见 proposal.md。现状约束：

- skill 家族风格：`skills/<name>/SKILL.md` + `references/`（audit-design-system 纯 AI 无 lint.py；audit-openspec 带 lint.py）
- 部署惯例：`skills/<name>/sync.sh` 同步到 `~/.config/opencode/skills/<name>/`
- `openspec/config.yaml` context 是目录结构唯一权威源（AGENTS-openspec.md §三），在既有审计中仅作"权威源参照物"，未被审计
- 规范（AGENTS-*.md 语言规范）含大量表格化代码风格规则（命名/格式化/行宽/常量），可机检

## Goals / Non-Goals

**Goals:**
- 建 `audit-implementation`：四类声明源（openspec/规范/架构/技术方案）运行时抽取 → 双向对照代码 → 四态判定 → 只读报告
- config.yaml context 作为第一声明源精确对照目录/包结构
- 规范中表格化代码风格规则可机检（正则/工具），语义规则 AI 判断
- 声明源冲突/矛盾时中断只报事实（对齐 audit-design-system 门禁哲学）

**Non-Goals:**
- 不审代码质量（风格/性能/坏味道），除非规范或设计有条款
- 不审计 change 的 diff 落地（openspec apply/archive 职责）
- 不新增 openspec 规范规则；判定标准从既有 AGENTS 规范与项目设计文档运行时抽取
- 不修改既有 audit-design-system / audit-openspec 能力

## Decisions

### D1：skill 形态——规范驱动引擎，含轻量确定性辅助

`skills/audit-implementation/SKILL.md` + `references/audit-criteria.md` + `sync.sh`。SKILL.md 定义抽取方法论与工作流，references 只含判定框架不含写死声明类型。

- **依据**：与 audit-design-system 同哲学——判定标准运行时从规范/设计文本抽取，skill 不写死任何声明类型或路径；规范变化 skill 不需重写
- **区别于 audit-design-system**：代码侧有确定性证据源（目录树/依赖清单/格式化工具），可跑轻量辅助（列目录树、解析依赖文件）提升位置关精度，不等同写死知识

### D2：四类声明源与抽取规则

| 源 | 抽取内容 | 规范依据（运行时定位） |
|----|---------|---------------------|
| ① openspec | config.yaml context 目录结构、change 产物声明 | AGENTS-openspec.md §三 |
| ② 规范 | 语言规范命名/格式化/注释/常量表格 | 对应 AGENTS-<lang>.md |
| ③ 架构 | docs/architecture/ 模块/选型/数据/部署/安全/集成 | AGENTS-docs.md §1.2 枚举 |
| ④ 技术方案 | docs/technical/<topic>/ 包名规范/实现决策 | AGENTS-docs.md §1.7 |

- 每条抽取必引「文件+条款」，供人工覆核
- 声明源缺失按「该层不存在」缺位处理，不误报

### D3：双向对照与四态判定

```
声明 → 代码（覆盖）：声明有实现？无 → 空头设计
代码 → 声明（依据）：实现有声明？无 → 无依据；有但冲突 → 跑偏
两者均有且一致 → 自洽
```

- config.yaml context 作为第一声明源：代码实体须有对应目录/包名才判有依据（用户既定边界）
- 机检规则（命名正则/格式化工具/行宽）确定性验证；语义规则（职责分离）AI 判断

### D4：门禁 = 声明源矛盾时中断

config.yaml context 与架构文档对同一实体说法不一致（如模块数不同）时，形态判定无可靠依据 → 中断，输出「声明冲突清单」，只报事实不替设计拍板。

- **依据**：对齐 audit-design-system「规范自洽是审计前提」门禁哲学；声明矛盾时判定无据可依

### D5：报告按声明源分组

finding = `声明源 / 声明位置 / 判定态 / 现状 / 基于声明的修改方向`。修改方向保留 [必须]/[推荐] 语气，不引入严重度分级。

### D6：作用域边界用反触发词锁死

description 明确触发/反触发：审代码与设计自洽；审 change diff 落地 → 提示 openspec；审设计文档体系 → 提示 audit-design-system；文章校验 → 提示 validate-article。

## Risks / Trade-offs

- [AI 从散文式设计文本抽取声明不稳定] → 每条抽取必引声明源位置，报告可人工覆核；与 audit-design-system 一致
- [声明源矛盾时 skill 中断看似不可用] → 设计意图（门禁），中断报告即产出，直到声明修订
- [可机检范围有限，语义声明仍需 AI] → 接受，机检部分（命名/格式化/config.yaml 目录）已覆盖用户最关心的结构对齐
- [config.yaml 目录结构声明粒度不足时形态③难判] → 模板约束 context 含顶层职责/放置规则/禁止区；粒度不足时报告标注「声明粒度不足，需人工确认」

## Migration Plan

新增 `skills/audit-implementation/`（SKILL.md + references/audit-criteria.md + sync.sh），部署到用户级 skills 目录。无既有文件需迁移，无回滚风险（纯新增 skill）。

## Open Questions

- 是否复用/合并 audit-design-system 的抽取方法论（可后续抽取公共 references，不影响本 change 落地）
