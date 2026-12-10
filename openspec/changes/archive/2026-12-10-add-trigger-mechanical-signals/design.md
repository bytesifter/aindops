# Design: add-trigger-mechanical-signals

## Context

动机与范围见 `proposal.md`。约束：

- **§2.2 是清单唯一权威**（§六.1）：`triggers:` 段只能存「路径 → 文件」的机械取值数据，不得承载「何时加载」的规则正文；规则句仍在 §2.2 表行。
- **既有 checker 风格**：advisory 与 error 分级（`check_norms.py` 有 11 条 `norm-ref-direction` advisory 常态滞留），退出码 0/1/2 约定。
- **同树 change 依赖**：`audit-norm-meta-injection`（D-34）新增 `norms/core/AGENTS-norm-authoring.md`，其触发条件是「写 / 改 `AGENTS-*.md`」——本 change 必须给这条触发面一个映射行，否则 D-34 的落点立刻退回无锚状态。
- **触发层 6 行现状**（`AGENTS.md` §2.2）：`AGENTS-skill.md`（改 `skills/`）、`AGENTS-workbench.md`（openspec 操作）、`AGENTS-deploy.md`（改 `deploy/` 或收口链）、`AGENTS-priority.md`（登记 / 定级 / 派批）、`AGENTS-test-flow.md`（准出 / 测试计划）、`AGENTS-docs-flow.md`（文档编写）、`AGENTS-article.md`（`articles/` 产物）、`AGENTS-feishu.md`（飞书链接）。

## Goals / Non-Goals

**Goals:**

- 任一轮改动可机械输出「本次触碰了 X，因此应加载 Y 规范」的清单，并区分「已声明 / 未声明」。
- 映射数据与规则正文分离（§2.2 判据、`triggers:` 取值）。
- 收口报告能引用该清单留证。

**Non-Goals:**

- 不做硬门禁：不因 missing 阻断收口（advisory 优先，避免造出「未读即不能提交」的假红）。
- 不做「已读锚」判定：会话是否真读某规范无机械可观测面。
- 不接宿主 hook（强依赖、不可移植）。
- 不替代 `AGENTS-workbench.md` §三 钩子表（那是 openspec 阶段检查，对象不同）。

## Decisions

### D1 信号形态 = 路径触碰映射（清单化 advisory）

判据：信号的消费点在**收口报告**（人在读报告时复核），不是提交门禁；因此清单化即可。

**否决的替代**：① 宿主 hook（DSH / opencode 能力不同，降级路径无定义）；② 已读锚硬判（无可观测面，只能靠自述，硬判 = 假红）。两者的否决理由都属「不可机械复核」，与 §六.6 事实纪律同类。

### D2 映射数据落 `norms/agents-defaults.yaml` 的 `triggers:` 段

结构（示意，最终由 tasks 落地时按实测目录校准）：

```yaml
triggers:
  paths:
    - match: "skills/**"
      norms: ["norms/core/AGENTS-skill.md"]
    - match: "deploy/**"
      norms: ["norms/flow/AGENTS-deploy.md"]
    - match: "AGENTS.md"
      norms: ["norms/core/AGENTS-norm-authoring.md"]
    - match: "norms/**/AGENTS-*.md"
      norms: ["norms/core/AGENTS-norm-authoring.md"]
    - match: "articles/**"
      norms: ["norms/team/AGENTS-article.md"]
    ...
```

落取值面的理由：路径集合随目录演进变化（属可迭代默认值，§六.5）；且「哪个路径对应哪个规范」是数据不是规则。

**否决的替代**：把映射写进 §2.2 表（会让路由表变宽且复制清单，违反 §六.1）；写进 checker 源码（数据进代码，改路径要改代码）。

### D3 checker 口径

`check_trigger_load.py`：

- 输入：`--paths`（显式路径集）或 `--base`（git base，缺省 `origin/master`），取 `git diff --name-only <base>...HEAD`。
- 输出：JSON `{expected: [{path, norms: [...]}], declared: [...], missing: [...]}`。
- `declared` 来源：本轮报告（`dev-notes/feature/<iter>/test-reports/*.md` 或治理报告）中 `触发面加载清单` 小节里出现的规范文件路径——按字符串匹配，不做自然语言抽取。
- 退出码：`missing` 为空 → 0；非空 → 1（调用方可选择忽略，报告如实列）。

### D4 收口报告消费

`verify-standards.md` / `integration-standards.md` 生成「触发面加载清单」的模板行：

```text
触发面加载清单（check_trigger_load.py）：expected 3 / declared 2 / missing 1（norms/flow/AGENTS-deploy.md）
```

不复制 checker 判据正文（指针 + 输出行即可，§六.7）。

### D5 与 D-34 的闭环

`AGENTS.md` 与 `norms/**/AGENTS-*.md` 的触碰 → `AGENTS-norm-authoring.md`。这条映射是本 change 对 D-34 的承接交付：D-34 立落点，本 change 给信号。

## Risks / Trade-offs

- **[风险] 映射不全导致假性 missing** → 缓解：`triggers:` 段作为可迭代默认值，缺漏按「新增受管目录同轮加清单」的既有纪律处理；checker 只 advisory，不阻断。
- **[风险] `declared` 靠报告字符串匹配，格式漂移即失配** → 缓解：报告模板行固定格式（D4），格式由模板守卫；失配时 missing 变多，人可从报告的清单行直接读出。
- **[风险] 与 `check_no_loose_defaults.py` 冲突（它把 `idle_days` 等赋值默认视为违规）** → 缓解：`triggers:` 是取值面（`agents-defaults.yaml` 本身就是默认值的合法落点），不属「散落默认值」；tasks 中跑该 checker 验证不引入新红。
- **[权衡] 信号不阻断 → 漏加载仍可能发生** → 接受：阻断会把「未读规范」变成提交障碍，代价高于收益；本 change 目标是「可复核」而非「强制」。

## Migration Plan

1. 顺序：`triggers:` 段 → checker + 单测 → §2.2 指针 → 收口报告模板行。
2. 回滚：`git revert` 单提交，无状态残留。
3. 下游：`triggers:` 随 `aind update` 分发；下游项目可经声明面覆盖。
4. 承接：D-34 的 `AGENTS-norm-authoring.md` 触发面由本 change 首行覆盖。

**最后更新**：2026-12-09
