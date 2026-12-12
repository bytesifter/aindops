# Design：add-skill-lifecycle-doc-mapping

## Context

映射表补「skill 增删」行的动机与实例见 proposal.md（Why）。约束：涉改文件面仅 `norms/flow/AGENTS-docs-flow.md`（改 norms/ 面 → 全三件套）；验证 = check_norms rc=0；本仓不设 specs（AGENTS.md §六.9）。

台账 D-53 已立项本 change，裁决已定案（2026-12-13 承接 open-ledger-sweep），本 design 只做落地形态与衔接记录，不重开裁决：

> **裁决 A（一行合并）**：映射表新增一行——
> `| skill 新增/退役/重命名 | "skill""新增""退役""重命名""SKILL.md" | docs/reference/skill-map.md（§3 加删行 + §5 计数）+ docs/reference/mode-matrix.md（§2 对应行）；退役/重命名另登记 norms/core/retired-names.yaml（old→new，一行多新名允许） |`

## Goals / Non-Goals

**Goals:**

- `AGENTS-docs-flow.md` §二 映射表落地 skill 行（裁决 A 原文），skill 增删类迭代的文档映射从「零触发」→「映射行命中」
- §二 说明区补三条配套口径：mode 清单投影权威锚（`AGENTS-skill.md:104`）、纯内部调整豁免口径（:74 既有声明）、retired-names 硬义务
- 与 `AGENTS-skill.md:104` 唯一投影条款的分工衔接成文（见 D3），防误读

**Non-Goals:**

- 不改 `skills/`、`docs/` 投影文件（skill-map / mode-matrix）与 `norms/core/retired-names.yaml` 本体——映射行只是规则面的同步义务声明
- 不新增 / 不改机械校验器（checker 不感知映射表；映射校验仍是 propose / archive 两阶段的流程面消费）
- 不为 skill 行新设豁免通道（纯内部调整走 :74 既有豁免声明）

## Decisions

### D1 映射行落 §二 映射表，裁决 A 原文照录

行落位 §二 映射表（现有十行之后），内容 = 裁决 A 原文（见 Context）。理由：§二 映射表是 propose / archive 两阶段映射判定的共同消费点（:55「propose 阶段根据此表生成具体文档任务，archive 阶段根据此表验证文档差异」），落他处（如 AGENTS-skill.md）两阶段均不读。备选「拆成 skill 新增 / skill 退役 / skill 重命名三行」否决：触发面与目标文档完全同集（三动作都动 skill-map §3/§5 + mode-matrix §2），拆行徒增关键词列重复；退役/重命名的 retired-names 登记以分号并入目标列，不另开行。

### D2 关键词列与目标列形态对齐既有行

- 关键词列取引号词列表形态（对齐 :59「"接口""API""端点""路由"」）：`"skill""新增""退役""重命名""SKILL.md"`——五词覆盖新增（skill / 新增）、退役（退役 / skill）、重命名（重命名 / SKILL.md 改名必然触碰 SKILL.md 文件名）三类场景；不取 :64 的形态描述形态（Dockerfile/docker-compose/构建脚本），因 skill 触发词可枚举且稳定。
- 目标列单行多目标有先例（:65 `CHANGELOG.md` + 所有受影响文档、:66 requirements.md），`skill-map + mode-matrix + retired-names` 三目标以「+ / ；」串联合规；保持映射表 3 列结构不变。

### D3 与 AGENTS-skill.md:104 唯一投影条款的分工衔接（正交）

`:104` 规定**谁是权威**：`docs/reference/mode-matrix.md` 是 skill × mode 清单唯一投影，[禁止] 维护第二份清单或计数。映射行规定**投影何时必须同步更新**：skill 新增 / 退役 / 重命名时必须改 skill-map §3 加删行 + §5 计数、mode-matrix §2 对应行。两者正交——投影的更新义务由映射行承载，权威落点不动；mode 清单投影一律以 `AGENTS-skill.md:104` 为准（mode 行只进 mode-matrix，不进 skill-map）。此衔接写入 §二 说明区配套句，防止映射行被误读为「映射表里又长出一份 skill 清单」。同一权威锚、强度一致（§六.7）。

### D4 豁免口径：不新设通道，retired-names 为硬义务

- 不改 skill 集合的纯内部调整（mode 行修正、references 小改）按 :74 既有豁免声明处理（`> 本文档变更无需更新：[原因]`），skill 行不另设豁免形态——豁免通道单一（§六.7 主题单一权威）。
- 退役 / 重命名的 retired-names 登记（old→new，一行多新名允许，先例 `retired-names.yaml` :113-125）为**硬义务、不在豁免范围**：旧名回归活跃面是 `check_skill_contracts` 的红灯，漏登记的代价不对称（登记成本低、漏登成本高）。

## Risks / Trade-offs

- [关键词匹配漏触发（变更描述不含五词）] → 映射表本身是兜底而非强校验（:73 映射表仅作兜底、用户可手动调整 tasks.md），不追求 100% 命中；本行把高频触发词（skill / SKILL.md / 重命名）纳入后，实例类场景（skill 集合 9→2）可命中。
- [目标列三文档串接后行宽较大] → 先例 :65/:66 在案，表格形态守卫（check_norms）不受影响；不拆行（D1 已裁）。
- [映射行与 :104 双锚疑虑] → D3 正交衔接 + 说明区配套句消除；`AGENTS-skill.md:104` 本身零改动。

## Migration Plan

单文件单回滚单元（revert `AGENTS-docs-flow.md` 即回滚）。落地序列：映射行 → 说明区配套句 → 元数据 bump（最后更新 / 版本）→ check_norms rc=0。无数据迁移、无下游联动面（checker / 投影文件零改动）。

## Open Questions

无——裁决 A 已定案，行文与列形态按 D2 对齐既有形态执行，无待定项。
