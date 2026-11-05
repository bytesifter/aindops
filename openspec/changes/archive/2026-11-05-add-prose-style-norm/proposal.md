# Proposal：文风纪律立法与语言规范改名（add-prose-style-norm）

## Why

两件事，一个载体：

1. **文风纪律全体系无覆盖**。查证结论：关于「AI 味」的规则一行都没有——唯一沾边的条款全部位于 `AGENTS-article.md` 且只管 `articles/` 的**结构层**（禁空壳章节、禁空靶反驳、禁写作过程叙述）；词汇层（「总之」「综上」「值得注意的是」「赋能」等填充词）对 docs 文档、代码注释、对话回复零约束。「总之 X」类零信息断言与体系已有的出处闸门（`AGENTS-article.md` §3.4 断言三类归属）是同一性质——三类皆不属则删——词汇纪律是它在声音层的推论，立法不引入新审美。
2. **`AGENTS-language.md` 名实错位**。language 在编程语境下默认指编程语言，而讲编程语言的文件恰是 `AGENTS-code.md`（TS/Java/Python/Go 各语言小节）；家族史上曾存在 `AGENTS-ts.md`/`AGENTS-go.md` 等文件，「语言名」语义被编程语言文件用过。文风纪律一旦进该文件，「语言政策」之名更不副实——改名的最佳时机天然是 scope 变更时，两事捆绑只付一次审计成本。

## What Changes

- **改名** `norms/AGENTS-language.md` → `norms/AGENTS-writing.md`（标题与正文自引用同步改），scope 从「语言政策」扩为「语言 + 文风」：
  - 引用迁移：8 个活文件 13 处（AGENTS.md ×5、AGENTS-article.md ×1、AGENTS-code.md ×2、AGENTS-docs.md ×1、AGENTS-project.md ×1、language 自身 ×2——行号已在本仓 HEAD 4.10 逐行复核）+ `check_norms.py` L63 `SHALL_MUST_EXEMPT_FILES` 常量（唯一硬代码依赖，不改会把 RFC2119 对照表误报为违例）
  - 旧名台账：`norms/retired-names.yaml` 登记 `AGENTS-language.md → AGENTS-writing.md`（机制现成，有标题级改名先例；mynewapi 已核实零引用；归档与 dev-notes 冻结不动）
- **文风纪律新节**（改名后 writing.md 内新增词汇/语气纪律节）：
  - 判据一刀：删掉该词/句，信息不丢 → 删（猎杀填充，不猎杀文学腔——对偶排比等承重修辞不在射程）
  - 法理指针：出处闸门（`AGENTS-article.md` §3.4）三类归属的第四类推论，只指针不复述（§六.7 主题单一权威；结构层禁令权威不动）
  - 豁免面：代码块、日志诊断、RFC2119 对照表、引号提及（谈这个词本身）、语境实义词（如 deploy.md 的「抓手」若承重）
  - 初版黑名单（纯填充词）落 `norms/agents-defaults.yaml` 新 `prose:` 段（可 grep、机器可查）：总之、综上、值得注意的是、赋能、不难发现、众所周知等
- `.opencode` 装配面同步：`skills/_shared/tests/check_norms.py` 镜像副本 L63 随改（`check_skill_copy_sync.py` 守卫校验）
- 与并行 change `add-concept-docs-norm` 互留指针：两者均编辑 `agents-defaults.yaml` 不同顶层段（`prose:` vs `layout.docs`），合入序互不阻塞

**不在本 change 范围**：黑名单的自动检查脚本（规范先行，靠 and-norm-audit 语义维度 + grep，工具化留待真实痛点）；`AGENTS-article.md` 结构禁令的任何改动；`.opencode/` 下两处他人未提交文件。

## Capabilities

> 本 change 属**规范内容变更**，按工作台规范（`AGENTS-openspec.md` §一）[必须] 走 `skip_specs`：不建 spec delta，`.openspec.yaml` 已登记 `skip_specs: true`。

- `prose-style-norm`（规划索引，不建 delta）: 词汇/语气层文风纪律——零信息断言判据、法理指针、豁免面、黑名单默认值，以及语言规范文件的命名权威（AGENTS-writing.md）。

## Impact

- **编辑/改名目标**：`norms/AGENTS-language.md`（→ `AGENTS-writing.md` + 新节）、`AGENTS.md`、`norms/AGENTS-article.md`、`norms/AGENTS-code.md`、`norms/AGENTS-docs.md`、`norms/AGENTS-project.md`（各 1-2 处引用）、`norms/retired-names.yaml`（登记）、`norms/agents-defaults.yaml`（prose: 段）、`skills/_shared/tests/check_norms.py` 及其 `.opencode` 镜像
- **校验面**：`check_norms.py`（常量更新后全量）、`check_skill_contracts.py`（旧名扫描清零）、`check_skill_copy_sync.py`（镜像一致）、`and-norm-audit` 八维度重跑
- **下游**：mynewapi 零引用，无下游债；目标项目侧随 and init/update 分发自然继承
