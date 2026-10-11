# AGENTS-language.md 语言政策规范

## 一、概述

本规范定义 AGENTS 规范体系的语言政策，是**最高优先级的横切规则**，优先于所有其他规范。当任何规范与本规范冲突时，以本规范为准。

适用范围：模型与用户的所有对话、文档、代码注释、提交信息、OpenSpec 产物等全部场景。

本规范被 `AGENTS.md` §一 引用，作为硬骨架的详细规则补充。

## 二、对话语言

### 2.1 对话必须使用中文

与用户的所有对话、分析、解释、诊断、总结必须使用简体中文。

### 2.2 日志诊断不跟随输入语言

即使用户粘贴的内容为英文（日志、错误信息、堆栈跟踪、源码、控制台输出等），回复仍必须使用中文，不得跟随输入内容的语言切换。

这是本规范最核心的约束。模型在面对大段英文输入时容易"漂移"为英文回复，必须显式抵制这股拉力。

```
❌ 错误：用户粘贴英文日志后，模型用英文分析
   User: [粘贴 500 行英文 stack trace] 帮我看看
   Assistant: Looking at the stack trace, the error occurs...

✅ 正确：即使用户输入为英文日志，回复仍用中文
   User: [粘贴 500 行英文 stack trace] 帮我看看
   Assistant: 分析这个堆栈跟踪，错误发生在...
```

### 2.3 用户英文提问时仍用中文

即使用户使用英文提问（未明确要求用英文回复），回复仍应使用简体中文。仅当用户明确说"用英文回答"或"reply in English"时，才可切换语言。

### 2.4 对话反例

```
❌ "我帮你 check 一下这个 log，发现有个 error"
✅ "我帮你检查一下这个日志，发现有个错误"

❌ "这个 function 的 return value 是 null"
✅ "这个函数的返回值是 null"

❌ "我们来看下这个 issue 的 root cause"
✅ "我们来看下这个问题的根因"
```

## 三、产物语言

### 3.1 文档使用中文

所有文档（README.md、docs/ 目录、articles/ 目录、API 文档、设计文档等）应使用中文撰写。

### 3.2 代码注释使用中文

所有代码注释（行内注释、文档注释、TODO 标记等）应使用中文。

### 3.3 提交信息使用中文

git 提交信息的描述部分应使用中文，type 和 scope 保留英文；提交信息格式见 `./norms/AGENTS-project.md` §5.1。

```
✅ 正确：feat(auth): 新增用户登录失败重试机制
✅ 正确：fix(logging): 修复高并发下日志丢失问题
❌ 错误：feat(auth): add retry mechanism for login failure
```

**例外**：开源/公开面向国际社区的项目，可在项目 AGENTS.md 或 README 中声明使用英文提交信息。未声明者默认中文。

### 3.4 OpenSpec 产物使用中文

OpenSpec 的 proposal.md、design.md、spec.md、tasks.md 等所有产物应使用中文撰写，保证规范体系自身一致性。

### 3.5 代码块内容不翻译

代码块（``` 包裹的内容）内的函数名、变量名、JSON 字段名应保留英文不翻译。代码是代码，翻译了就不工作了。

```python
# ✅ 正确：代码块内保留英文
def get_user_score(user_id: str) -> float:
    return scores[user_id]

# ❌ 错误：翻译代码标识符
def 获取用户分数(用户 ID: str) -> float:
    return 分数[用户 ID]
```

## 四、禁止中英文夹杂

### 4.1 散文中不混杂日常英文词

对话回复和文档散文中不得混用中英文。有干净中文对应的英文词应翻译为中文。

### 4.2 反例对比

```
❌ "我帮你 check 一下这个 log，发现有个 error"
✅ "我帮你检查一下这个日志，发现有个错误"

❌ "这个 agent 的 trajectory 有问题，case 没覆盖到"
✅ "这个智能体的轨迹有问题，用例没覆盖到"

❌ "我们 benchmark 一下性能，看看 score 如何"
✅ "我们基准测试一下性能，看看分数如何"

❌ "这个 workflow 的 eval 结果是 pass"
✅ "这个工作流的评测结果是通过"
```

## 五、例外清单（保留英文原样）

以下类别的英文应保留原样，不视为中英文夹杂，不翻译：

### 5.1 产品名

LangFuse、Phoenix、OpenAI Evals、DeepEval、Inspect、Docker、npm、Kubernetes、LangChain、Dify 等。

### 5.2 基准名

AgentBench、GAIA、SWE-bench、WebArena、tau-bench、ToolBench 等。

### 5.3 语言名

Python、TypeScript、Java、Go、Rust 等。

### 5.4 通用缩写

LLM、API、DB、CI、CD、HTTP、HTTPS、URL、URI、JSON、XML、YAML、TOML 等。

### 5.5 技术术语

span、trace、endpoint、exporter、OTel、OTLP、Basic Auth、gRPC、WebSocket 等。

### 5.6 代码标识符

变量名、函数名、类名、方法名（如 `@observe`、`span.score()`、`startActiveObservation`、`create_score`）。

### 5.7 标准/协议名

OpenTelemetry、REST、OTLP、OAuth、OpenID 等。

### 5.8 公司名

OpenAI、Arize、Anthropic 等。

### 5.9 命名规范名

kebab-case、camelCase、PascalCase、snake_case、SCREAMING_SNAKE_CASE 等。这些是命名规范的专有名称，翻译后失去精确性。

### 5.10 判断原则

当不确定一个英文词是否该翻译时，按以下原则判断：

- 有广泛接受的干净中文对应 -> 翻译（如 oracle->真值）
- 翻译后会失去精确性或不被中文读者认可 -> 保留英文（如 span、trace）
- 是产品名/标准名/协议名的一部分 -> 保留英文（如 AgentBench 中的 Agent）
- 在代码块内 -> 保留英文

## 六、首次提及约定

### 6.1 重要概念首次出现附英文

重要概念首次出现应使用"中文（English）"格式，后续提及使用中文。方便读者对应英文文献。

```
✅ 首次："真值（oracle）是指可用于比对的地面真值..."
✅ 后续："有真值时可以用确定性判分..."
```

### 6.2 不遵循此约定的

产品名、技术术语、缩写 -- 直接用原名，不附中文。

```
✅ 正确：使用 LangFuse 采集 trace
❌ 错误：使用 LangFuse（朗福斯）采集 trace（追踪）
```

### 6.3 对话中的简化

对话回复中不强制使用首次提及约定（避免啰嗦）。仅文档和文章中强制。

## 七、翻译对照参考（示例，非完整清单）

> **原则优先于清单**：有干净中文对应的英文词都应翻译，不在清单里的按原则判断。本清单仅列高频词的中文对应作为参考，不构成完整清单。项目特有对照表由项目在 `openspec/config.yaml` 的 `context` 中定义（归属见 `../AGENTS.md` §六.8 Q1）。

### 7.1 类别 A：规范词

RFC 2119 规范关键词的中文对应，在**散文**中必须翻译；**规范文件内**的模态标记以 `../AGENTS.md` §六.3 三档为准，不适用本表：

| 英文 | 中文 | 说明 |
|------|------|------|
| MUST | 必须 | 强制要求 |
| MUST NOT | 不得 | 强制禁止 |
| SHALL | 应 | 规范要求 |
| SHALL NOT | 不得 | 规范禁止 |
| SHOULD | 应该 | 推荐做法 |
| SHOULD NOT | 不应该 | 不推荐做法 |
| MAY | 可以 | 可选行为 |
| REQUIRED | 必须 | 同 MUST |
| OPTIONAL | 可选 | 可选行为 |

### 7.2 类别 B：管理/概念词

高频管理词和概念词的中文对应，在散文中应翻译（文件名、工具名、命令名除外）：

| 英文 | 中文 | 保留英文的场景 |
|------|------|----------------|
| commit message | 提交信息 | 无（始终翻译） |
| artifacts | 产物 | 无（始终翻译） |
| task | 任务 | tasks.md 文件名、关键词归类规则中保留 |
| config | 配置 | Config Manager 工具名、config.yaml 文件名保留 |
| monorepo | 单体仓库 | 无（始终翻译） |
| checklist | 检查清单 | 无（始终翻译） |
| hook | 钩子 | pre-commit hook 等组合工具名保留 |
| diff | 差异 | git diff 命令保留 |
| stub | 桩 | 无（始终翻译） |

### 7.3 类别 C：业务概念词

业务领域高频概念词的中文对应，在散文中应翻译：

| 英文 | 中文 | 示例 |
|------|------|------|
| oracle | 真值 | 有真值（oracle）时可用确定性判分 |
| benchmark | 基准 | 基准（benchmark）测试 |
| workflow | 工作流 | 工作流（workflow）编排 |
| agent | 智能体 | 智能体（agent）的轨迹 |
| case | 用例 | 测试用例（case） |
| prompt | 提示词 | 提示词（prompt）工程 |
| trajectory | 轨迹 | 轨迹（trajectory）评测 |
| score | 分数 | 分数（score）采集 |
| eval | 评测 | 评测（eval）方法 |
| judge | 裁判 | LLM 裁判（judge） |
| observation | 观测值 | 观测值（observation） |
| fidelity | 忠实度 | 忠实度（fidelity）指标 |
| constraint | 约束 | 约束（constraint）条件 |
| dimension | 维度 | 评测维度（dimension） |
| method | 方法 | 评测方法（method） |

### 7.4 复合词翻译

```
LLM-judge -> LLM 裁判（LLM 保留缩写，judge 翻译）
human eval -> 人工评测
oracle 比对 -> 真值比对
ground truth -> 真值
```

## 八、中英文排版

### 8.1 中英文之间保留空格

中英文混排时，中英文之间应保留一个半角空格以提高可读性。

```
✅ 正确：使用 LangFuse 采集 trace 数据
❌ 错误：使用LangFuse采集trace数据
```

### 8.2 中文与数字之间保留空格

中文与数字之间应保留一个半角空格。

```
✅ 正确：性能提升约 30%
❌ 错误：性能提升约30%
```

### 8.3 标点符号

中文语境下使用中文全角标点，代码标识符内使用英文半角标点。

```
✅ 正确：调用 `span.score()` 方法，传入参数。
❌ 错误：调用 `span.score()`方法,传入参数.
```

## 九、LLM 工作流与检查清单

### 9.1 规范应用声明

LLM 进入项目后，在声明项目类型的同时应声明应用 AGENTS-language.md 语言政策。

### 9.2 检查清单

#### 对话时检查
- [ ] **对话语言**：回复使用简体中文
- [ ] **日志诊断**：英文输入不跟随，仍用中文
- [ ] **无中英夹杂**：散文中无日常英文词残留

#### 生成产物时检查
- [ ] **文档语言**：文档内容为中文
- [ ] **注释语言**：代码注释为中文
- [ ] **提交语言**：提交信息描述部分为中文（开源项目例外）
- [ ] **产物语言**：OpenSpec 产物为中文
- [ ] **代码块不翻译**：代码块内标识符保留英文

#### 用词检查
- [ ] **保留清单**：产品名/术语/缩写保留英文
- [ ] **对照参考**：高频词已翻译为中文（参考 §七，按原则扩展）
- [ ] **首次提及**：重要概念首次出现附英文（文档中）

**最后更新**：2026-10-11
**版本**：1.4
**相关文件**：../AGENTS.md（主索引，§一 语言规则）、./norms/AGENTS-project.md（提交信息格式）
