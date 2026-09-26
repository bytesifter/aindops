## Context

动机见 `proposal.md`；行为契约见 `specs/validate-article/spec.md`。约束与现状要点：

- `validate-article` 现为"自包含 + 复述规范"：`lint.py` 硬编码格式规则并引 `AGENTS-docs.md §1.4`、D8；`SKILL.md` 的 L2/L3 规则表与 `references/article-types.md`、`references/red-lines.md` 复述 `AGENTS-article` 正文。
- 同仓已有**规范驱动**的家族范式：`audit-design-system`、`audit-implementation` 在运行时经项目根 `AGENTS.md` 定位规范并抽取判定标准（见 `AGENTS.md` 层归属与 spec `design-system-audit`）。本设计对齐该范式。
- skill 经 `sync.sh`（`rsync -a --delete`）部署到 `~/.config/opencode/skills/`，运行时工作目录是用户项目而非 skill 目录。

## Goals / Non-Goals

**Goals:**

- 让 `validate-article` 的判定标准全部来自"运行时从适用规范抽取"，skill 源文件不再内嵌规范正文
- 以"规则集（数据）+ 固定解释器"实现，避免运行期生成并执行 LLM 写的代码
- 规范未变时零抽取开销；规范变更自动重编译，杜绝静默漂移
- 无法编译的规则优雅降级且缺口可见

**Non-Goals:**

- 不改变三层校验结构、CSDN 四维权重与 S/A/B/C 分级（评分透镜属 skill 固有）
- 不把解释器做成可自我扩展原语的通用引擎（新增原语仍是人工代码变更）
- 不改造其他 skill（见 `align-audit-skills-norm-driven`）
- 不做跨 skill 的共享契约 spec（本次为每 skill 各自声明）

## Decisions

### 决策 1：规范驱动三段式（定位 → 抽取 → 执行）

- **选择**：Step 0 读项目根 `AGENTS.md` → 定位规范体系、判定项目类型、确定适用规范集；Step 1 从适用规范文本抽取规则集，每条引「规范依据（文件 + 节）」；Step 2+ 依据规则集执行 L1/L2/L3。
- **理由**：与 `audit-design-system` 的 Step 0 一致；规范是唯一权威，skill 只做发现与执行。
- **备选**：硬编码规范文件名（现状，规范演进即漂移）；只写指针不抽取（仍耦合文件路径且无法缓存判定标准）。均否决。

### 决策 2：抽取器是 LLM，解释器是脚本

- **选择**：规则的**抽取**（散文 → 结构化）由 LLM 完成；规则的**执行**由固定 `engine.py` 完成。
- **理由**：从规范散文识别规则是语义任务（LLM 强项）；机械事实（编码 / 行尾 / 行号 / 围栏内外的穷举扫描）LLM 不可靠，脚本强项。
- **备选**：全 LLM 执行（编码/行尾等二进制事实 `Read` 归一化后 LLM 看不见）；脚本硬编码规则（即现状，复述规范）。均否决。

### 决策 3：产物是规则集（数据），不是生成的代码

- **选择**：LLM 输出 `ruleset.json`；`engine.py` 是固定、可测试的解释器，只认识一组有限原语。规范内容全部在数据里，解释器里没有。
- **理由**：运行期生成并执行 LLM 写的代码引入不可控风险；数据化后，单条规则出错只影响该条，解释器不坏。
- **备选**：LLM 生成 `lint.py`（运行期代码生成 + 执行，风险高）；纯人工维护规则集（失去自动抽取意义）。均否决。

### 决策 4：有限解释原语（ISA）

- **选择**：`engine.py` 实现固定原语目录，规则集引用原语并给参数：

```
原语                参数                              覆盖（示例）
--------------------------------------------------------------------------
regex_line_scan     pattern, scope(body|outside_fence) 正文禁 `---`
heading_sequence    max_delta                          标题跳级
code_fence_info     required                           代码块须标语言
filename_pattern    pattern                            文件名 kebab-case
bytes_fact          kind(encoding|bom|eol), expected   UTF-8 / LF
wordlist_match      scope(heading|body), words[]       标题党词表
paragraph_stat      kind(no_blank|no_punct), min_len   排版混乱
fix 动作            delete_line                        安全项自动修
```

- **理由**：现有 `lint.py` 的 8 条规则可全部映射到上表，说明原语集足够覆盖格式类需求；有限原语让解释器可测试、可审计。
- **备选**：让 LLM 生成正则表达式（脆弱）；把原语做成可插拔自我扩展（超出本次范围）。均否决。

### 决策 5：规则集 schema

- **选择**：缓存/交换格式为 JSON，含 `schema_version`、`source_hash`、`rules[]`、`coverage_gaps[]`。每条规则：`{id, mode: machine|llm, primitive?, params?, severity, dimension, norm, fix?, desc}`；`mode=llm` 的规则不含 primitive，作为 AI 判定清单项并携带规范依据指针。
- **理由**：机械项与语义项统一在同一规则集内，规则集即"规范摘要"；`dimension` 把规则映射到 CSDN 四维（映射知识属 skill 固有）。
- **备选**：机械项与语义项分两个文件（缓存失效需同时管理，复杂）。否决。

### 决策 6：缓存 key 与位置

- **选择**：`cache_key = sha256( 适用规范内容 + extractor_version + isa_version + 项目补充规范内容 )`；规则集缓存于用户级缓存目录（如 `~/.cache/opencode/validate-article/`；Windows 用 `%LOCALAPPDATA%`），**不置于 skill 目录**。每次运行先算哈希、命中即跳过抽取。
- **理由**：`sync.sh` 的 `rsync --delete` 会清 skill 目录；哈希里含抽取器/原语版本，避免"改了抽取逻辑却复用旧缓存"。
- **备选**：缓存写回 skill 目录（会被同步清除）；只哈希规范内容不含版本（抽取逻辑变更后复用旧结果）。均否决。

### 决策 7：回落策略——`llm_judge` + 覆盖缺口

- **选择**：规范规则无法映射到任何原语时，标 `mode=llm`，由 AI 判定，并在 `coverage_gaps` 记录，报告显式列出。
- **理由**：不丢检查、不静默降级；缺口是"该补原语"的信号。
- **备选**：静默降级（看不见能力缺口）；中断要求先补原语（规范演进时频繁卡死）。均否决。

### 决策 8：参考文件与脚本收敛

- **选择**：删 `references/article-types.md`（并入抽取）；`references/red-lines.md` 瘦身为"红线 → hard-fail 映射机制 + 权威源说明"，红线清单改抽取；`references/scoring-rubric.md` 保留；`lint.py` 删除，能力迁入 `engine.py`。
- **理由**：`article-types.md` 与 `red-lines.md` 的清单属规范内容，复述即漂移；评分透镜是 skill 固有，保留。
- **备选**：保留参考文件作为兜底（退回内置规则，违背契约）。否决。

### 决策 9：清理 `AGENTS-article.md §一` 的实现性声明

- **选择**：删除 §一 中「不改变校验 skill 的自包含性」等规定 skill 内部实现的表述，使层模型只描述"规范 / 规划 / 校验"的职责与遵循关系。
- **理由**：规范是产品面，不应规定工具面实现方式（与当初 lint.py 引 D8 同性质）。

## Risks / Trade-offs

- [运行时依赖规范体系] → 项目无 `AGENTS.md` 时无法工作；按 spec 声明规范缺位并提示，不退回内置规则。
- [LLM 抽取非确定] → 通过"每条必引规范依据 + 缓存 + 报告可复核"降低影响；抽取产物是派生数据，可人工检视。
- [缓存失效漏洞] → key 必须含规范内容哈希与抽取器/原语版本；任一遗漏都会把漂移藏进缓存。
- [原语集不覆盖新规则] → 以 `llm_judge` 回落 + `coverage_gaps` 暴露，人工决定是否补原语。
- [编码/行尾检查跨平台] → `bytes_fact` 用 Python 标准库实现，避免依赖平台命令。
- [技能目录部署] → 缓存不得写 skill 目录，`sync.sh` 需约定缓存路径。

## Migration Plan

1. 新增 `engine.py`（原语目录 + 规则集加载/执行 + `--fix`），先以现有规则集内容做等价性验证，确保与 `lint.py` 输出一致。
2. 抽取器写入 `SKILL.md`（Step 0/1）与 `ruleset.json` 约定。
3. 切换 `SKILL.md` 工作流到规则集；删除 `lint.py`、`article-types.md`；瘦身 `red-lines.md`。
4. 清理 `AGENTS-article.md §一`。
5. 更新 `sync.sh` 缓存目录约定；重新同步部署。
6. 回滚：`git` 还原 skill 文件；缓存可弃（派生数据）。

## Open Questions

- 缓存目录的确切跨平台落点（`~/.cache` vs opencode 自己的数据目录）待实现时按现有约定确定。
- 抽取器版本号的具体命名/来源（常量 vs 文件哈希）待实现时定。
