## Context

程序项目设计文档体系沿细化链（愿景→架构→技术方案→openspec change→代码）组织，旧 skill（audit-upstream-docs）将文档类型、落点、结构要求写死在 SKILL.md 与 references 中，规范变化即需重写。本 change 将 skill 重构为规范驱动引擎：判定标准全部在审计执行时从规范抽取，skill 不写死任何文档类型与路径。动机与范围见 proposal.md。

现状约束：
- skill 家族风格：`skills/<name>/SKILL.md` + `references/`（validate-article 有 lint.py/sync.sh，audit-openspec 有 lint.py）
- 部署惯例：`skills/<name>/sync.sh` 同步到 `~/.config/opencode/skills/<name>/`
- 旧 change `add-upstream-doc-audit` 与旧 skill `audit-upstream-docs` 已删除，设计被本 change 取代

## Goals / Non-Goals

**Goals:**
- 建规范驱动引擎 `audit-design-system`：规范引导发现 → 自动抽取文档模型（门禁）→ 三关校验 → 双口径报告
- skill 不写死文档类型/落点/结构/规范章节，全部运行时抽取，每条抽取必引规范依据
- 在用户级 AGENTS.md 写入根 AGENTS.md 指针式入口条款

**Non-Goals:**
- 不修订既有规范冲突（架构落点、愿景落点仍可能触发门禁中断，属未来事项）
- 不删除旧 skill / 旧 change（用户决定保留）
- 不审计 openspec change（audit-openspec 职责）、不校验技术文章（validate-article 职责）
- 不新增 openspec 规范规则，判定标准从既有 AGENTS 规范运行时抽取

## Decisions

### D1：skill 形态——纯 AI 工作流，无 lint.py

`skills/audit-design-system/SKILL.md` + `references/audit-criteria.md`，不写确定性脚本。

- **依据**：核心是「从散文式规范抽取模型」，本质语义判断，写确定性脚本反而固化知识
- **备选**：仿 audit-openspec 加 lint.py → 否决，脚本会重新引入写死知识，与设计目标冲突

### D2：文档模型 = 审计执行时的抽取产物，skill 只含抽取方法论

references/audit-criteria.md 不再维护「文档类型 × 三关」的映射表（那会把类型与路径写死），只维护：

- **抽取方法论**：如何从规范文本识别文档类型（细化链中的文档产物）、每类的 location（落点表述）、structure（结构要求）、content（内容要求）；如何判定「该层不存在」（配置/文档项目声明缺位）
- **门禁判定**：冲突（同一类型多处落点说法不一）与空缺（类型无落点）的判定标准
- **三关定义**：位置/结构/内容为通用审计维度框架，具体内容全部来自运行时抽取的模型
- **报告口径**：双模板（文档审计 / 规范中断）

skill 的执行约束（SKILL.md）：每条抽取结果必须引「规范依据（文件+条款）」，抽取过程可被人工覆核。

- **依据**：规范是活尺子，模型随规范演化自动更新，skill 永不因规范变化而重写
- **备选**：在 references 冻结快照 → 否决，正是旧 skill 的病根

### D3：门禁 = 抽取的副产品，不设独立检查步

抽取过程本身即自检：规范冲突导致抽取矛盾、空缺导致抽取失败，均在抽取时发现并中断。

- **依据**：冲突/空缺就是「模型抽不出来」的两种表现，无需单独一步去「检查规范」
- **备选**：独立 Step 0 规范检查 → 冗余，且隐含规范与模型分离的错误假设

### D4：Step 0 规范引导发现 = 项目级入口

Step 0 读项目根 AGENTS.md 指针，定位用户级规范体系（如 myagents.md/AGENTS.md），判定项目类型，确定适用规范集（文档规范 AGENTS-docs.md、迭代规范 AGENTS-project.md §6.3 等）。

- **依据**：不同项目可能挂不同规范体系，skill 不能假设规范位置
- **备选**：硬编码规范路径 → 否决，违背规范驱动原则

### D5：根 AGENTS.md 条款写入用户级 AGENTS.md

「程序项目根 AGENTS.md 应为入口指针：指向权威源、禁止复制权威源内容、保持精简」写入用户级 AGENTS.md（规范体系入口），使根引导成为抽取模型中的一类文档类型。

- **依据**：规范落点由用户定在 AGENTS.md（规范体系路由表自述其消费方式）
- **备选**：放 AGENTS-docs.md §1.1 / AGENTS-project.md → 用户已定 AGENTS.md

### D6：报告双模板

- **文档审计报告**（规范自洽）：每条 finding = 关 / 文档 / 判断 / 规范依据（文件+条款）/ 现状 / 基于规范的修改方向
- **规范中断报告**（门禁命中）：仅 类型(冲突/空缺) / 涉及文档类型 / 规范位置 / 事实

给依据而非纯判定，允许人工覆核（对齐 audit-openspec 报告哲学）。

### D7：作用域边界用反触发词锁死

description 明确触发/反触发：审计设计文档体系；change 审计 → 提示 audit-openspec；文章校验 → 提示 validate-article。

## Risks / Trade-offs

- [AI 从散文抽取模型不稳定，两次可能不同] → 每条抽取必引规范依据（文件+条款），报告可人工覆核；与 audit-openspec「给依据而非纯打分」一致
- [规范冲突/空缺期间 skill 中断，看似不可用] → 设计意图（门禁），中断报告即产出，直到规范修订
- [无确定性检查，位置关全凭 AI] → 接受，换取不写死知识；规范自洽后可评估补轻量辅助（如列 docs/ 树），不影响本 change
- [旧 skill 与新 skill 功能并存、有重叠] → 用户决定保留旧 change；新 skill description 反触发指向明确，避免误路由

## Migration Plan

新增 `skills/audit-design-system/`（SKILL.md + references/audit-criteria.md + sync.sh），部署到用户级 skills 目录；修改用户级 `AGENTS.md` 加根引导条款。旧 `audit-upstream-docs` 与旧 change `add-upstream-doc-audit` 已删除。

## Open Questions

- 是否需要为位置关补轻量确定性辅助（如列 docs/ 树清单供 AI 对照）？当前纯 AI，待规范自洽后评估，不影响本 change 落地
- skill 命名 `audit-design-system` 是否长期合适？可后续重命名，不影响行为
