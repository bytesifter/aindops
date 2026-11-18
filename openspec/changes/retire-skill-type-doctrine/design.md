# Design

## Context

见 `proposal.md` - Why。设计侧只补三件事实：

1. **这句话的落点比它看着的多**：除 3 处文档外，它还是 17 份 `skills/*/SKILL.md` 的「模式」抬头固定语、`mode-schema.md` §三 的模板、2 处 checker 夹具，并由 `local_copy_sync.py` 复制进 `.dsh/skills` 镜像。删不干净会留下"半删除"状态。
2. **checker 不依赖这句话**：`check_skill_contracts.py` 的 `mode_issues()` 只认 `**模式**` 子串与固定的 7 列表头行，括号内的说明文字不参与解析；`check_docs.py` 只按 `DOC_TYPES` 分类、不按标题断言。删除不会使守卫变红。
3. **禁则另有依据**：`SKILL_TYPE_LABELS = ("流程类", "能力类", "入口层")` 的断言依据是 `norms/AGENTS-skill.md` §七 的禁则，而不是那句"不属于 skill"。

## Goals / Non-Goals

**Goals：**

- 全仓不残留「类型/环不属于 skill」类否定句（含 17 份 SKILL 抬头与镜像副本）；
- 保留「skill = 一组 mode 的包」这一肯定句，保住 mode 表为何在 mode 层的解释力；
- 禁 skill 级标签的规则与 checker 断言继续有效且有规范依据。

**Non-Goals：**

- 不改 `mode_issues()` 的任何断言（`SKILL_TYPE_LABELS`、7 列表头、终态/门判据）；
- 不改 `dev-notes/backlog.md` D-06 行的拒绝理由（台账单写者归 master 侧，另案复评）；
- 不与「台账进出闭环」能力补齐合并（主题不同，见 `AGENTS-openspec` 主题单一）。

## Decisions

### D1 删否定句、留肯定句

删「类型属于 mode，不属于 skill」「类型与环属于 mode，不属于 skill」的全部字面；保留「一个 skill = 一组 mode 的包」「同一 skill 可同时有 flow 与 capability mode」。

备选「改写为『类型按 mode 判定；skill 的类型 = 其 mode 类型集合』」被否：这句话的功能只有两个——解释类型列（表已自证）与禁标签（另有规则），改写成更长的命题只会再制造一个需要维护的表述。

### D2 禁则改写而非删除

`norms/AGENTS-skill.md` §二：「[禁止] 把 skill 当作类型（流程类 / 能力类 / 入口层）」→「[禁止] 给 skill 赋**单一**类型标签（流程类 / 能力类 / 入口层）」。

理由：原句是同一命题的禁则形态，改写后语义收窄为"标签"（可机械核对），同时保住 `SKILL_TYPE_LABELS` 断言的规范依据。

### D3 三处文档各自处理

| 文件 | 处理 |
|---|---|
| `docs/technical/mode-system.md` | §2 标题「类型属于 mode，不属于 skill」→「skill 与 mode（包与格子）」；正文不动 |
| `docs/reference/mode-matrix.md` | §3 读法整条删除（表内已逐 mode 列类型与环） |
| `docs/architecture/system-model.md` | 删尾句，留「**skill**：mode 的包；一个 skill 可有多个 mode。」 |

### D4 抬头统一为选择器说明

`**模式**（\`profile\` / \`action\` 选择；类型属于 mode，不属于 skill）：` → `**模式**（\`profile\` / \`action\` 选择）：`（17 份 SKILL + mode-schema §三 模板 + 2 处夹具同改）。

### D5 范围外置

D-06 拒绝理由的更正需要走台账（master 单写者），本 change 只在 proposal 里登记为"上游"，不写台账。

## 出处与语义漂移（保留供后人复核）

```text
2026-11-13 13:47  00a0753e  引入：docs/technical/mode-system.md §2 标题即该句
                             change define-andops-2x design §D2：
                             「D2 类型 = 6 档权限，且类型属于 mode 而非 skill」
                             被否备选：「skill 级流程/能力二分」（会把多 mode skill 判错）
2026-11-14 23:58  30f0ff15  W7：mode-schema 副标题改「mode 类型契约」；
                             checker 断言 类型 ∈ {流程, 能力}
                             —— 句子原样保留，而「类型」的含义从「6 档权限」换成「流程/能力」
```

结论：无外部出处；这是本仓对 D2 的一次转写，且转写后与它要表达的意思（"类型表的作用域在 mode"）脱节。本 change 撤回的是**措辞**，不是 D2 的决策本体。

## Risks / Trade-offs

- [17 处抬头机械替换可能漏改或误伤] → 用 `git grep` 全仓复核 `不属于 skill` / `类型属于 mode` 零命中；镜像由 `local_copy_sync.py` 生成，不手改。
- [改标题影响引用锚] → 引用一律用 `§x.y` 数字锚（D-06 行引 `mode-system.md §二`），不依赖标题文字，页面不改。
- [禁则改写被读成放宽] → 改写后仍是禁则（[禁止] 单一类型标签），强度不变；同时在 design 记下 checker 依据。
- [与在飞 change 冲突] → 本 change 只动 docs / norms / SKILL 抬头；`deploy/`、`skills/_shared/worktree_merge_check.py` 不在面内，与 e679730d 的入口链正交。

## 验证面

`check_skill_contracts.py`（I9 模式/禁标签/I1 副本一致）→ `check_docs.py` → `local_copy_sync.py` → `check_skill_copy_sync.py` → `check_norms.py <仓库根>`，另加全仓 `git grep` 零命中复核。
