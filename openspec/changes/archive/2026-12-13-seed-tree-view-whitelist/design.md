# Design

## Context

动机与问题背景见 proposal.md「Why」（台账 F-212：`AGENTS-audit.md:40` 声明的 `audit.tree_view.whitelist` 取值段缺位，引擎空表运行，29 条孤立候选豁免机制空转，C7 被 `blocked_by=白名单` 卡住）。本文件记录补种方案的落点格式与关键决策。

现状事实（探查确认，HEAD 态）：

- 取值面 `norms/agents-defaults.yaml` `audit.tree_view` 段（:539-556）现为五键：`shingle_similarity` / `shingle_ngram` / `candidate_pool_cap` / `scan_scope` / `exclude`（exclude 现有 `dev-notes/`、`openspec/`、`articles/`、`.dsh/` 四项）；全文件 grep `whitelist` 0 命中。
- 引擎 `skills/aind-project-audit/scripts/tree_view.py` 白名单机制已就绪待喂：:51 缺省 `whitelist_patterns=[]`；:98-100 以独立正则 `(?ms)^    whitelist:\s*$(.*?)(?=^    \S|\Z)` 提取段、`pattern:\s*"([^"]+)"` 提取行；:240 `fnmatch.fnmatch(n, pat)` 对节点相对 posix 路径匹配，命中即 `whitelisted=true`、不进 finding。
- 排除面匹配语义不同：`enumerate_nodes`（:108-112）对 `exclude` 项做**路径段前缀匹配**（rstrip `/` 后按 `/` 切段，与节点路径前 N 段比较），非 glob。
- 2026-12-13 审计 Q-4 四类候选（29 件）：(a) `cli/node_modules/**` 7 件（gitignored 依赖件）；(b) `cli/templates/**` 12 件（CLI 运行时装配消费）；(c) `skills/_shared/templates/**` 12 件（分域细则行内反引号路径引用消费）；(d) `skills/_shared/references/declaration-contract.md` 1 件（生成快照机制）。证据源：`dev-notes/analysis/2026.12.13-project-audit/README.md` Q-4 与 F-5。

## Goals / Non-Goals

**Goals:**

- 补种 `audit.tree_view.whitelist` 取值段（三类 pattern），使 `AGENTS-audit.md:40` 声明与取值面自洽，豁免机制从空转转为可用。
- `exclude` 键补 gitignored 依赖件，`cli/node_modules/**` 不再进节点集。
- C7（`AGENTS-audit.md:111` `blocked_by=白名单`）解除阻塞；C4 格子候选按四类归零。
- 引擎零改动：不改任何 `skills/**` / `cli/**` 代码。

**Non-Goals:**

- 不改 `AGENTS-audit.md:40` 声明句（补种后声明自洽，声明句本就正确）。
- 不引入 `baseline.date` 段（引擎 :101-103 已支持，但裁决案1不含，留待后议）。
- 不解决 (c) 类的引擎建边精度问题（行内反引号引用 `RE_TICK` 不建边、仅 `RE_LINK` markdown 链接建边）——单独立项追踪，不阻塞本 change。
- 不动 29 条候选之外的结构：`scan_scope`、shingle 阈值、`candidate_pool_cap` 均不动。

## Decisions

### D1 裁决案1：补种取值段，不改引擎（已定案）

人裁三选（补种取值段 / 改 `AGENTS-audit.md` 措辞砍豁免 / 引擎建边模型补行内引用）已定案为补种。理由：豁免机制在引擎侧已就绪（`tree_view.py:98-100`、:240 消费面完整），规范声明句正确，缺的只是取值段；改措辞会砍掉豁免通道，与 2026-12-12 白名单裁决推迟时「候选为引擎标定数据非缺陷」的口径相悖；引擎建边补行内引用属精度升级，另立不阻塞。

### D2 `whitelist` 段落点与格式（严格按 :98-100 解析形态）

落点：`audit.tree_view` 段内、`exclude` 键之后（即文件尾部），键缩进**恰好 4 空格**（与段内既有标量键同级；解析正则锚定 `^    whitelist:\s*$`，缩进多或少一个空格即解析失败、静默空表）。段终止符满足：段后为文件尾（`\Z` 分支）。

格式（段内行形态 `pattern: "..."`，与 `pattern:\s*"([^"]+)"` 提取正则一致；缩进 6 空格与段内列表风格一致）：

```yaml
    whitelist:                     # 孤立豁免面（判据见 AGENTS-audit.md §2.1；fnmatch 对节点相对路径匹配）
      pattern: "cli/templates/**"
      pattern: "skills/_shared/templates/**"
      pattern: "skills/_shared/references/declaration-contract.md"
```

三类 pattern 的豁免依据（Q-4 (b)(c)(d)，各有可指认消费方）：

| pattern | 消费机制 | 证据 |
|---|---|---|
| `cli/templates/**` | CLI 运行时装配消费 | `cli/dist/opencode.js:358`、`:491`、`cli/dist/agents.js:61` |
| `skills/_shared/templates/**` | 分域细则行内反引号路径引用消费 | 分域细则行内引用（审计 Q-4 证据短柄照录：`code-face.md:49`、`change-face.md:46`、`docs-face.md:57`） |
| `skills/_shared/references/declaration-contract.md` | 生成快照机制（根 `AGENTS.md` §二.3） | core 契约在 skill 侧同名生成快照 |

匹配语义注记：:240 用 fnmatch，`*` 跨 `/`，故 `cli/templates/**` 匹配子树任意深度的节点文件——本意即整子树豁免，无收窄诉求。

### D3 `exclude` 补项按路径段前缀形态落值（非 glob）

裁决案1意图为「`cli/node_modules/**` 排除」；但 exclude 匹配是路径段前缀（:108-112），写 `cli/node_modules/**` 时第三段为字面 `**`，与任何真实路径段都不相等，**永远不命中**。故按 exclude 自身的解析形态落值为目录前缀 `cli/node_modules/`（rstrip 后切段 `('cli', 'node_modules')`，命中子树下全部 7 件）：

```yaml
    exclude:                     # 扫描排除面（判据见 AGENTS-audit.md §2.1）
      - "dev-notes/"
      - "openspec/"
      - "articles/"
      - ".dsh/"
      - "cli/node_modules/"      # gitignored 依赖件，非仓内容（F-212 裁决案1）
```

白名单（fnmatch glob）与排除面（路径段前缀）两套语义并存是引擎现状，本 change 尊重现状不统一；tasks 验证判据以实跑归零为准，不以书写形态为准。

### D4 C4 / C7 注记随行（视探查结果）

`AGENTS-audit.md:109` C4 格与 `:111` C7 格：C7 状态改「就绪（白名单已就位）」性质的一行注记随本 change 落（解阻说明）；C4 若 apply 阶段实跑归零成立，可在格子处补豁免就位注记。改动限于注记性质，不触判据正文（判据权威在 §2.1，声明句 :40 不动）。此为条件任务，见 tasks.md 第 3 节。

## Risks / Trade-offs

- [whitelist 段缩进或行格式写偏（≠4 空格 / 非 `pattern: "..."` 形态）→ 解析正则不命中，静默退回空表，缺陷复现] → tasks 验证判据强制实跑 `tree_view.py`，核对 29 条候选归零且报告带 `whitelisted=true`，不允许仅以 yaml 库解析通过即验收。
- [exclude 项误落 glob 形态 `cli/node_modules/**` → 前缀匹配永不命中，7 件候选残留] → 同上，实跑判据覆盖；design D3 已固定落值形态。
- [fnmatch `**` 语义宽于 pathlib glob（`*` 跨 `/`）→ 豁免面比直觉更宽（含子目录任意深度）] → 三类 pattern 对象均为「整子树属机制产物」的目录，宽匹配与意图一致；`declaration-contract.md` 用精确路径无放大。
- [`.dsh/` 技能副本内 `tree_view.py` 副本与 `skills/` 正本漂移] → 引擎零改动，两副本行为一致；无新增漂移面。
- [取值段膨胀拖慢全量树扫描] → 3 条 pattern + 1 条 exclude，fnmatch 线性开销可忽略；候选池 cap（60）机制不变。

## Migration Plan

1. apply 按依赖序执行 tasks.md：改 `norms/agents-defaults.yaml`（whitelist 段 + exclude 补项）→ 条件注记 `AGENTS-audit.md` C4 / C7 → 实跑验证（29 条归零 + yaml 解析绿）。
2. 生效即生效：取值面被 `tree_view.py` 每次运行读取，无迁移状态、无回滚残留；回滚 = 删 `whitelist:` 段与 exclude 补项（引擎缺省空表，行为回到现状）。
3. 无下游数据迁移；树快照基线（`dev-notes/analysis/2026.12.13-project-audit/tree-snapshot.json`）由下轮审计重跑自然刷新。

## Open Questions

- 无。裁决已定案（案1）；(c) 类引擎建边精度问题已单独立项追踪，指针见 Goals / Non-Goals。
