# Design：add-modality-guard-and-spec-version-sync

## Context

守卫现状：`skills/_shared/tests/check_skill_contracts.py` 已锁三条不变式——I1 五面一致、I2 旧名台账、I3 指针式（正向关键词存在性）。实测漂移面（见 proposal.md Why）：`skills/**/*.md` 有 7 处 SHALL 无守卫；3 份行为契约式 spec（requirement 数 6/6/12）复述行为正文且自声明「不同步」，复述文本可静默过时。模态词表在 norms 侧由 `check_norms.py` 硬校验（[必须]/[禁止]/[推荐]，禁 SHALL/MUST），校验域不含 `skills/`。

## Goals / Non-Goals

**Goals:**

- 模态统一成为可机器判定：`skills/**/*.md` 与 `skills/**/*.py` 与 norms 同族词表，SHALL/MUST 归零且有守卫
- spec↔skill 漂移从不可见变可见：契约式 spec 携带对齐版本声明，守卫比对 SKILL.md `version`
- 存量一次性清零，守卫上线时全绿

**Non-Goals:**

- 不改 `check_norms.py` 管辖域（仍限 `norms/`）
- 不改任何 skill 行为语义（SHALL→方括号模态为等义改写）
- 不验证 spec 复述文本的「真值」（语义层，归审计 skill 人判，见 D4）
- 不动 `.opencode/` 副本与 command 文件（归既有 `and update` 同步与 I1 五面管辖）

## Decisions

**D1 模态词表：采用 norms 同族（`[必须]/[禁止]/[推荐]`，禁 SHALL/MUST）**
备选 A：skill 层自定义子约定（边界声明豁免 SHALL NOT）——否，三家族并存正是发现 A 的病灶，单一词汇降低审读成本；6 处「本文件 SHALL NOT 定义…」等义改写为「[禁止] 在本文件定义…」。备选 B：只查实质规则、豁免边界声明——否，需语义分类，不可机器判定。

**D2 I4 落点与形态：并入 `check_skill_contracts.py`，词边界正则 + 代码豁免**
与 I1–I3 同文件：收口套件单入口，复用既有 skill 遍历与跳过清单。匹配 `\b(SHALL NOT|SHALL|MUST NOT|MUST)\b`（与 check_norms #14 同正则，大小写敏感）；md 侧 fenced code block 与行内代码 span 豁免；扫描域 **`skills/**/*.md` + `skills/**/*.py`**（含 `_shared/`；`.opencode/` 不在扫描域）。**扩域决策（2026-10-24，apply 时发现）**：基线 grep 实测 `_shared/worktree_gate.py` / `worktree_merge_check.py` / `worktree_ops_gate.py` 的 docstring 有 6 处 SHALL（与 gate-contract.md 同句式的复制兄弟），故 `.py` 一并纳入；豁免 `skills/_shared/tests/**`——守卫脚本自身的词表定义、正则字面量与测试用例天然自指（同 check_norms.py 以 `SHALL_MUST_EXEMPT_FILES` 豁免翻译表的精神）。`and-norm-audit` 维度表「SHALL·MUST」字面提及改写为「模态词检查」，避免误报。备选：独立新脚本——否，一个能力一个守卫文件，收口套件不必多挂一个入口。

**D3 对齐版本声明与 I5 判定：声明等值比较，requirement 数定强制性**
行格式 `对齐版本: x.y[.z]`，约定落 Purpose 段末；值与 `SKILL.md` frontmatter `version` 做**原样字符串等值**比较（不解析语义化版本）。触发条件：spec 目录 `and-*` 且非占位（沿用 I3 的 `and-version-release` 跳过清单）；`### Requirement:` 数 >1 → 必须携带（命中 qualify/admit/machine-manage 恰 3 份）；≤1 → 可选，携带即校验。备选 A：全量强制含纯指针式——否，侵蚀「纯指针 spec 零维护」的设计优势，8 份 spec 每次 bump 都要摸。备选 B：git 时间线比对（references 最后变更晚于 spec 声明即报）——否，重且跨平台时间口径脆；声明等值已达成「漂移可见」目标。

**D4 残余缝隙显式接受：版本是声明不是证明**
skill 侧忘 bump `version` 时 I5 空转。兜底两条：AGENTS-skill §五 新增义务「行为正文变更 [必须] 提升 version 并同步受影响 spec 对齐行」；`and-norm-audit` / `and-design-system-audit` 语义审计周期人判兜底。确定性守卫只负责把「忘同步」从不可见变可见，不承诺语义真值。

## Risks / Trade-offs

- [守卫上线即红（存量未清）] → 任务排序：先改 8 处文本、后加 3 份 spec 行、再改规范，最后上 I4/I5 判定；终检 pytest + 守卫全绿
- [I4 与 check_norms #14 口径漂移（正则 / 豁免规则不一致）] → 实现时对齐 #14 的正则与豁免实现，测试用例互引
- [占位 skill 未来转正漏改] → I5 沿用 I3 同一跳过清单常量，不另立清单
- [version 忘 bump 导致 I5 空转] → 接受（D4），义务条款 + 审计兜底
- [契约式 spec 追加对齐行与「行为变更不同步 spec」场景冲突？] → 不冲突：对齐行是元数据声明，非行为正文；I5 的存在恰恰使「不同步」场景从「静默」变「可判定」，spec 其余正文仍按原场景不随行为变更

## Migration Plan

apply 顺序：① 8 处文本修正（7 处 SHALL + 1 处字面提及）→ ② 3 份契约式 spec 补对齐行 → ③ norms/AGENTS-skill.md §四/§五 增补 → ④ check_skill_contracts.py 加 I4/I5 + pytest 用例 → ⑤ 终检（守卫 + pytest 全绿，I1 五面不破）。无数据迁移；回滚 = 还原脚本与文本，无持久状态。

## Open Questions

（无——版本比较取原样字符串等值已定，无 deferrable unknowns。）
