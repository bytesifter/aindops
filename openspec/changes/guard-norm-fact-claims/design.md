# Design

## Context

- `skills/_shared/tests/check_norms.py` 是根 `AGENTS.md` §六 声明的**唯一**规范一致性检查器；规则注册表在 `:30-45`，元数据检查（`:315`）只作用于 norms 文件，`SKILL.md` 只进模态 / 引用类检查——故 3/29 页脚不会让 checker 变红，改规范即可收敛。
- 29 份 `SKILL.md`：frontmatter `x.y.z` 29/29；结尾页脚仅 `aind-feature-assess` / `aind-requirement-harvest` / `aind-worktree-audit` 三份。
- 计数断言现状：`RE_SKILL_COUNT`（`:114-115`）认「N 个 `aind-*` skill」；声明位写死 `docs/reference/mode-matrix.md`（`:621`）；文件缺失（`:624`）与措辞不符（`:626-629`）均 `error`。
- 只读探测（本轮）：`norms/**/*.md` 反引号内仓内前缀路径 199 处（去重 69），11 处不存在——`norms/defaults/`（退役层，3 处）、`norms/project/`（外置层，3 处）、`norms/business/`、`docs/concepts/stateful-inference/`、`docs/api-reference/`、`deploy/.env`、`deploy/v1`。
- 既有半机械先例：`norm-ref-direction` 以 warning 清单化输出、供 AI 复核（现 11 条）。

## Goals / Non-Goals

**Goals:**

- 版本单一锚：`SKILL.md` 只认 frontmatter；结尾字段约束面收紧到规范 / 标准 / `docs/`。
- 计数断言不再因措辞、路径或声明缺失而红。
- 规范正文的路径断言可执行，且误报面可收敛（11 条 → 白名单 + 清零）。
- `norms/defaults/` 退役层名清零。

**Non-Goals:**

- 不统一规范链接基址（`F-178` 另议）。
- 不改 `AGENTS.md` §六.6 规则正文（只补守卫）。
- 不做全仓 docstring 扫描（`F-169` 只修一处）。

## Decisions

**D1 版本唯一锚 = frontmatter `version`。**

- 理由：`AGENTS-skill.md` §五 已定「frontmatter 是行为契约唯一版本锚」，§六.2 的「结尾必备」对它形成双锚；分发副本一致性由 `check_skill_copy_sync.py` 守护，与页脚无关。
- 备选：允许「可选页脚」——否决：双锚会让同一 skill 有两种契约版本真值，且无法机械判定哪个算数。

**D2 计数断言 = 声明驱动 + 缺声明降级。**

- 实现：常量 `SKILL_COUNT_DECLARATION`；文件缺失 → `note`（不再 `error`）；文件在但无计数声明 → `note`；有声明且与目录数不符 → `error`。
- 理由：本仓永远绿，价值在下游副本；降级让「没有该声明面的规范体系」不假红，同时保留强断言。
- 备选：继续写死（现状脆性）；从目录自动生成声明——否决：等于造第二权威，违背 `AGENTS-skill.md` §7.2「mode-matrix 是唯一投影」。

**D3 `norm-path-existence` 首版 `warning`，同 change 收敛后转 `error`。**

- 解析基址依次试：仓根 / `norms/` / `norms/<layer>/` / `skills/_shared/`；去掉 `#锚` 与 `:行号`。
- 白名单闭集：外置层（`norms/project/`、`norms/business/`）；行内含「示例 / 如 / 例如」的示例标记；退役层 `norms/defaults/` 单独记 `note`（不白名单，否则真缺陷被一起放掉）。
- 备选：直接 `error`——否决：11 条需一次人裁，会把 change 拖出一轮；永远 `warning`——否决：等于没装门。

**D4 不并入 `check_docs.py`。**

- 理由：`check_docs` 只覆盖 `docs/**/*.md` 的元数据与链接；norms 正文的基址层级（`F-178` 未收）需要层感知解析，双解析器会分叉。

## Risks / Trade-offs

- [白名单可被滥用] → 白名单写进 checker 常量，单测断言条目集合；新增需评审。
- [warning 期被忽略] → 「转 error」列为本 change 验收条件之一，不转即不满足。
- [基址多形态导致漏判] → 解析按多基址尝试，漏判只影响漏报；解析失败记 note 不误报。

## Migration Plan

1) 先改规范与产物（版本分派 / 去数字 / 删页脚）→ 2) 改计数断言 → 3) 上线路径守卫 `warning` 并清存量 → 4) 转 `error`。
回滚：三步各自独立可 revert；守卫保留常量开关（severity 单点可调）。
