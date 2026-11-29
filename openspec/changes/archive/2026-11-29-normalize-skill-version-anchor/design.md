# Design

## Context

- **畸变形态单一**：50 处全是「合法值前多一个点」（`.0.4.1` / `.0.6.5` / `.0.1.1`…），无其它变体；两树同构（`skills/` 与 `.dsh/skills/` 各 25 份）。
- **合法现值 3 份 ×2**：`and-env-tidy 0.14.0`、`and-feature-discard 0.4.0`、`and-iteration-draft 0.2.0`——三个合法值都是三段 `x.y.z`。
- **守卫缺位**：`check_skill_contracts.py` 的 `frontmatter_issues()`（`TOP_LEVEL_FIELDS` ⊇ 校验）不判取值形态；`check_skill_copy_sync.py` 只判两树字节一致。故「一致地错」能长期通过。
- **规范侧张力**：`norms/core/AGENTS-skill.md` §五只说「`version` 是唯一版本锚」，未定形态；根 `AGENTS.md` §六.2 的分派写「规范 / 标准 / skill 文件为文件修订号（x.y）」。两处相加仍推不出 `x.y.z` —— 这正是台账 F-112 要裁的那件事。
- **解析入口脆弱**：`check_skill_contracts.py:162` 用 `read_text(...).split("---", 2)` 解析 frontmatter；首字节若有 BOM，`header[1]` 取空、断言静默失效（F-97 同族，已由 `check_bom_free.py` 在准出门禁拦截，本 change 不重复设防）。

## Goals / Non-Goals

**Goals:**

- 56 份 `SKILL.md` 的 `version` 全部满足 `x.y.z`，且数字与原值一一对应（只去前导点）。
- 形态违规由机械守卫拦下（不再依赖人眼），并有用例双向可证伪。
- 两树一致（副本由 `local_copy_sync.py` 再生，不是手改）。

**Non-Goals:**

- 不改根 `AGENTS.md` §六.2、不改 `norms/core/AGENTS-skill.md` 正文——形态的**规范措辞**裁决归 F-112。
- 不提任何 `version` 数字（形态修复不构成行为变更；借机提版本会让「行为正文变更才提版本」的判据失真）。
- 不动 `check_skill_contracts.py` 的 frontmatter 解析方式（BOM 由上游守卫拦截）。
- 不改 `.dsh/skills/openspec-*` 生态 skill（不属 AndOps 管理面，`check_skill_copy_sync.py` 的 `walk()` 已只遍历 `and-*` 与 `_shared`）。

## Decisions

### D1 形态取 `x.y.z`（三段数字），而非 `x.y`

- 依据：现存 6 份合法值全为三段；畸变是「前多一个点」同构产物，说明原意图就是三段被点坏了；F-112 的拟立裁决也定为 `x.y.z`。
- 代价与处置：与根 `AGENTS.md` §六.2 的「skill 文件为 x.y」措辞有张力——本 change 显式登记为 F-112 承接项，不改该条；若 F-112 裁为 `x.y`，按 D4 的回调口径处理。
- 备选：`^[0-9]+\.[0-9]+(\.[0-9]+)?$`（兼容两段 / 三段）。否决——断言留缝会让同类畸变（少一段 / 多一段）继续漏过，且用户已选定严格口径。

### D2 只去前导点，不提数字

- 理由：把 `.0.4.1` 写成 `0.4.1` 恢复的是**形态**；数字 `0.4.1` 本身已是「相对 0.4.0 提升过一次」的正确语义（原审计已记 `and-article-validate` 的正文变更已由 `768d7283` 提升为 `0.4.0`→`.0.4.1`）。再提会让版本锚与真实变更次数脱钩。
- 备选：统一提到 `0.x.y+1`。否决——本 change 不含行为正文变更，提版本会成为「为修复而造假历史」。

### D3 断言落 `frontmatter_issues()`，不新立检查器

- 理由：`frontmatter_issues()` 已是 frontmatter 面的唯一守卫函数（I7 项）；形态是该字段的取值约束，同一主题不拆两处（§六.7）。
- 备选：新增独立 `check_skill_version.py`。否决——同一字段两面守卫会分叉，且增加一条准出前置命令的成本。

### D4 回调口径写进用例边界

- 断言以 `_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")` 单点定义（不在两处写正则）；若 F-112 裁为 `x.y`，改这一处 + 复位取值即可，用例带的四态可继续复用。
- 此设计让「承接项」不是一句空话：回调面被收敛到一个常量。

## Risks / Trade-offs

- **与 §六.2 的措辞张力被固化**：守卫拦 `.0.x.y` 的同时，§六.2 仍写「x.y」→ 处置：本 change 的 tasks 明确「不改 §六.2」并在 Workflow follow-up 指认 F-112；F-112 未落地前，判据来源以 `AGENTS-skill.md` §五「唯一版本锚」+ D1 依据支撑，风险在迭代 `consistency-report.md` 明写。
- **副本由脚本再生，可能引入其它脏面**：`local_copy_sync.py` 按源全量镜像，可能顺带同步本迭代其它 change 的改动 → 处置：同步后 `git status` 逐项核对，只接受与本 change 相关的差异。
- **断言先红后绿的过程被误读为回归**：第 1 组实现断言后 `check_skill_contracts.py` 会报 25 份畸变（预期）→ 处置：在 tasks 里写明「此刻为红属预期」，验收以第 2 组复位后 rc=0 为准。

## Open Questions

（无）
