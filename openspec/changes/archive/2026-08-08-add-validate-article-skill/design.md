## Context

myagent 项目用大模型批量产出技术文章，已出现质量漂移（放错目录、用禁用的 `---` 分割线）。opencode 有用户级共享 skill 机制（`arkcli-*` 为先例，从 `~/.config/opencode/skills/` 加载）。`AGENTS-docs.md §1.4` 是跨项目共享的格式规范源。CSDN 官方公开了四维加权质量评分体系（准确性 35% / 完整性 30% / 清晰度 20% / 规范性 15%，S/A/B/C 分级）与社区创作审核红线。opencode 当前只提供 `webfetch`（抓指定 URL），无 web search。动机见 `proposal.md - Why`，需求见 `specs/validate-article/spec.md`。

## Goals / Non-Goals

**Goals:**

- 三层校验标准接地 CSDN 官方体系，非自造
- L1 确定性、可进 CI / pre-commit；L2/L3 为 AI 判断主体
- 作为用户级共享能力跨项目可用，无需项目内配置
- 对不可验证项诚实标注盲区，不臆断

**Non-Goals:**

- 不自造文章写作公式（原「7 段式」降级为作者个人偏好，不进校验标准）
- 不做项目专属的源码级比对（L3 是通用技术事实核查，非「文章代码 == 某项目源码」）
- 不自动修复 L2/L3 发现（只报告）
- 不替代人工审稿，只做发布前自检

## Decisions

### D1: 三层校验映射 CSDN 官方四维评分

**选择**：L1=规范性 15%、L2=完整性 30% + 清晰度 20%、L3=准确性 35%，输出 S/A/B/C 分级。

**理由**：CSDN 官方已有带权重的四维评分体系，直接映射即得官方背书、权重与分级，避免闭门造车。权重分布（L2+L3 占 85%、L1 占 15%）也印证了「确定性检查是小头、AI 判断是主体」的判断。

**备选**：自造评分维度与权重 -- 缺乏权威依据，难以服众。

### D2: L1 走确定性脚本，L2/L3 走 skill AI

**选择**：`lint.py`（纯 stdlib）做 L1 确定性格式检查；`SKILL.md` 内 AI 做 L2 内部质量与 L3 事实核查。

**理由**：L1 是小而稳的确定性规则（禁 `---`、禁跳级、代码块标语言），脚本快、免费、可进 CI；L2/L3 需要语义判断（类型识别、逻辑连贯、事实核对），脚本做不到，正是 skill 之为 skill 的价值所在。

**备选**：纯 skill 全 LLM（慢、烧 token、L1 不可靠、进不了 CI）；纯脚本（L2/L3 无法实现）。

### D3: 标准接地 CSDN 平台规范 + 通用文章类型骨架，弃用自造 7 段式

**选择**：校验标准 = CSDN 官方四维评分 + 审核红线 + 通用文章类型骨架（教程 / 原理深挖 / 概念解释 / 对比 / 实战）。

**理由**：审视发现自造的「7 段式」把两类异质东西混数成 7 个段--题眼 / 收束 / 实战是结构段，而递进叙事 / 机制深度 / 翻译锚点 / 可视化是贯穿全文的技法（「可视化三板斧」根本不是一段）。结构站不住则校验器不应固化它。CSDN 官方体系则稳固可依。

**备选**：固化 7 段式为校验标准 -- 结构站不住，且会误报（可视化 / 翻译锚点无标题可寻）。

### D4: 源 / 部署分离 -- 源在规范体系，symlink 部署到用户级

**选择**：源放 `myagents.md/skills/validate-article/`（git 版本控制 + 复用 `openspec/` 追设计），symlink 到 `~/.config/opencode/skills/validate-article/`（实际加载点）。

**理由**：用户级 skill 只从 `~/.config/opencode/skills/` 加载（硬约束），但该目录非 git 仓库、无 openspec；`myagents.md` 定位即「用户级 agent 规范体系」，文章校验标准本质是一种规范，主题吻合，且已有 git 与 openspec。源放规范体系既得版本控制又得设计追踪。

**备选**：独立新仓库（多仓管理开销）；直接放用户目录（无版本控制、无设计追踪）。

### D5: L3 用 webfetch 抓可预测 URL，盲区标「未验证」

**选择**：L3 对可预测 URL 的断言（GitHub 仓库 / PyPI / release 页）用 `webfetch` 核对；无法通过可预测 URL 核对的断言诚实标注「未验证」；主观类比排除在核查外。

**理由**：opencode 当前只有 `webfetch`（抓指定 URL）无 web search，AI 无法搜索定位权威源，只能抓可预测 URL。诚实标注盲区优于用 AI 参数知识臆断（幻觉风险）。

**备选**：接入 web search MCP（一次性配置增强，所有 skill 受益，但需额外配置）；L3-lite 用 AI 自身知识判断（快但非真核查，幻觉风险）。

### D6: 输出 report + L1 安全项 `--fix`

**选择**：报告模式输出四维评分报告；修复模式仅自动修 L1 安全项（删 `---`），需猜测项（补代码块语言）只报告；L2/L3 永远只报告。

**理由**：文章由 LLM 批量产出，安全项自动修省力；L2/L3 涉及内容语义，自动改写不安全。

### D7: skill 自带 `lint.py` 而非调外部 CLI

**选择**：`lint.py` 与 `SKILL.md` 同目录打包。

**理由**：`arkcli-*` 调外部已安装 CLI，但我们无现成 CLI；L1 规则纯 stdlib 可实现，自带最简、零安装摩擦。

**备选**：打包成独立 CLI 工具再被 skill 调用（过度工程）。

### D8: 语言策略 -- 人读中文，代码标识符英文

**选择**：所有面向人阅读的内容用简体中文，代码标识符与机器字段保留英文。边界：

- 简体中文：`SKILL.md` 正文与 description、`references/` 文档、`lint.py` 注释、报告输出中面向用户的问题描述与维度名
- 英文：`lint.py` 函数名 / 变量名、CLI flags（`--fix` / `--format`）、报告 JSON 字段名、代码块内容

**理由**：`AGENTS-language.md` 是最高优先级横切规则（§三 产物语言、§3.5 代码块不翻译、§5.6 代码标识符保留英文）；现有 skill（`arkcli-*` / `lark-*`）正文与 description 均为简体中文；领域亦为中文（被校验文章中文、CSDN 中文平台、用户中文），报告用中文才对路。

**备选**：全英文 skill（opencode 为国际工具的惯例）-- 违反项目横切语言规范，且领域为中文，不通。

**落地示例**（`lint.py` 报告输出格式）：

```json
{"dimension": "规范性", "severity": "error", "issue": "正文第 42 行含 --- 水平分割线", "fixable": true}
```

字段名（`dimension` / `severity` / `issue` / `fixable`）英文，值（`规范性` / `正文第 42 行...`）中文。

## Risks / Trade-offs

- **[symlink 加载未验证]** opencode 是否穿过 symlink 加载用户级 skill 未知 -> 实现前先验证；不支持则改用 copy + 同步脚本（架构不变，仅部署方式调整）。
- **[L3 web 盲区]** 无 search，部分断言无法核对 -> 诚实标「未验证」不臆断；后续可接 search MCP 增强（不改变 spec）。
- **[网上信息过时]** 权威源版本可能与文章引用版本不一致 -> 核查时记录所用源 URL 与抓取时间。
- **[AI 判断主观性]** L2 质量判断无绝对标准 -> 报告给出扣分依据而非纯打分，允许人工覆核。
- **[lint.py 路径解析]** skill 运行时工作目录是用户项目而非 skill 目录 -> `SKILL.md` 须用 skill 自身位置的绝对路径（经 symlink 解析）调用 `lint.py`。

## Migration Plan

新增能力，无迁移。部署步骤：创建源目录 -> 建 symlink -> 验证 opencode 加载 -> 在 myagent `articles/01-agent-cognition.md` 试校一遍。

## Open Questions

- opencode 是否支持穿过 symlink 加载用户级 skill？（实现前验证；不影响架构，只影响部署用 symlink 还是 copy）
- 是否后续接入 web search MCP 以增强 L3 覆盖率？（可延后；不改变 spec 与分层）
