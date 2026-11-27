# Design

## Context

- 门禁引擎 `worktree_merge_check.py` 现有纯文档白名单 `PURE_DOC_WHITELIST = ("docs/", "articles/", "dev-notes/")`（`:634`），注释明写「`norms/` 与 `skills/` 是产品行为本体，[禁止] 视作纯文档」。
- 门禁规则文件集 `BOOTSTRAP_RULE_FILES`（`:637-642`）含 `worktree_merge_check.py`、`evidence-contract.md`、`gate-rubric.md`、`verify-standards.md`——**本 change 触碰其中三项，自身即 gate-changing change**。
- `waiver` 语义已分离：`gate-rubric.md` §三 `:55` 明写「只豁免证据义务（T1 / G3 消费），T2 的集成覆盖另记、不继承」；`:57` 要求 T2 跳层 [必须] 有独立人工确认记录。
- 准入侧 `integration-standards.md` §3.1 `:44-45` 同口径：T2 不继承 feature 计划的 `not_needed`，跳层须独立人工确认。
- 现状缺口：非程序改动仍跑 101 链；单分支轮 T2 重测无信息量；三件套在 admit 被全量重判且无非变更对账依据。

## Goals / Non-Goals

**Goals**：把「改动性质」做成**一处可判、可留痕**的判据，让三类无信息量重跑按机械条件短路；短路结论是一等结局（`not_applicable` / `covered-by-qualify`）而非豁免。

**Non-Goals**：不改测试分层定义与 `test_units` 计量口径；不改 `waiver` 语义（计划表态仍只管证据义务）；不引入「跳过门禁」的全局开关；不动 `delivery` / `smoke` / `removal` 档位定义。

## Decisions

### D1 程序面路径集走声明面单一权威

在 `norms/agents-defaults.yaml` 增 `gate.paths` 段：`program`（程序面前缀集）与 `non_program`（非程序面前缀集），二者 [必须] 互斥且互补；项目可经声明面根 `andops.yaml` 覆盖。引擎从该取值面读，删除硬编码 `PURE_DOC_WHITELIST`。

- **默认值**：`program` = `skills/` `norms/` `cli/` `deploy/` `scripts/` `AGENTS.md`；`non_program` = `docs/` `articles/` `dev-notes/` `openspec/`（`openspec/` 原在指纹排除面，非程序面）。
- **fail-closed 默认**：**未登记路径一律视为程序面**——只有显式落在 `non_program` 名单的路径才可能短路。新增目录不需要有人记得登记，最坏结果是多跑一轮。
- 理由：符合 §六.5「可迭代默认值集中 `agents-defaults.yaml`、项目经声明面覆盖」；`program ∪ non_program ∪ 未登记` 的全集划分让「漏登记」永远朝安全侧倒。
- 备选：从 `deploy/project.yaml` 的 `test_units` / `static_checks` 推导 —— 否决：`test_units` 是**测试计量单位**（`andops` / `cli` 两个被测单位），不是路径分类权威，两者语义不同。

### D2 判定机制 = 机械地板 + AI 语义复核，任一命中即照旧跑

引擎算**全部改动路径**（含未提交 / 未跟踪，`status --porcelain -uall` ∪ `merge-base..HEAD`）并逐路径归类；对行为载体（`skills/**/*.md`、`norms/**`）由 AI 复核语义影响（纯措辞级 vs 行为变更）。

四态输出，只有 `non_program` 短路：

| 态 | 含义 | 处置 |
|---|---|---|
| `program` | 命中程序面，或行为载体有语义影响 | 照旧全跑 |
| `non_program` | 全部路径落在 `non_program` 名单 | 短路 |
| `ambiguous` | AI 判不清语义影响 / 存在歧义 | 照旧全跑（fail-closed） |
| `undetermined` | git 读取失败 / 无 merge-base | 照旧全跑 |

### D3 短路落点：T1 与 T2 共用同一判定函数

新增 `program_surface_state(dirpath, review_base)`，`judge()` 输出增 `program_surface` 字段；`verify-standards.md`（qualify 侧）与 `integration-standards.md`（admit 侧）都消费**同一字段**，[禁止] 两处各算一遍。

`non_program` 时：跳过目标机供给 / `check` / `build` / `up` 与三层测试；验证义务改由本地静态检查、内容面审计、一致性核对承接并存证；结论记 `not_applicable`。

- 凭证要求：三件套的表态段与证据根 [必须] 记 `not_applicable` 及其判据来源（`program_surface` 值与路径清单），否则退回 `needed`。

### D4 单分支轮同树短路取 A（`covered-by-qualify`），否决 B（冒烟降级）

条件（三者同时成立，任一不成立照旧全跑）：

1. 本轮 admit 只合并**一个**对象（单分支轮）；
2. master 树相对该分支尖端的 diff ⊆ 非被测面集合（`non_program` ∪ `dev-notes/issues.md` ∪ `openspec/changes/` 归档移动）；
3. qualify 侧证据指纹与 master 侧重算指纹**相等**（等式留痕两侧 fp）。

成立 → T2 记 `covered-by-qualify`（一等结局），报告留痕「分支口径 fp / master 口径 fp」两列。

- 否决 B：冒烟降级只多跑 `up`，产生的新信息近乎为零，却仍要拉起目标机链；且需另定「降级到哪几层」的判据，复杂度不降反升。
- A 复用 D5 的指纹等式原语，两处不重复造轮子。

### D5 三件套语义复判走内容指纹承继

`qualify-report.md` 增 `triad_fingerprint` 节：`requirements.md` / `design.md` / `test-plan.md` 各记 sha256。admit 侧重算对拍：

- **相等** → `triad_chain` 记 `inherited`（承继准出结论），仅复核机械面；
- **不等**（删 / 改 / 换文件）→ 照旧全量语义复判，保留「准出后删文档」窗口的防线。

### D6 机械等式短路不适用「T2 跳层须人工确认」

`gate-rubric.md:57` 与 `integration-standards.md:45` 的人工确认条款，针对**语义判断型**跳层（人判「这轮不值得跑」）。本 change 的短路条件是**机械等式**（指纹相等 / diff 子集），无判断自由度，故不设人工确认——否则等于把 D1=3 的往返重新引入。

边界 [必须] 明确：条件全机械可复核；任一项不可判（读不到 diff、指纹缺失、多分支轮）→ 回退全跑，不走人工裁决。人工确认条款对 `waiver` 路径**原样保留**。

### D7 本 change 自身走 bootstrap 通道

本 change 触碰 `BOOTSTRAP_RULE_FILES` 三项（`worktree_merge_check.py` / `gate-rubric.md` / `verify-standards.md`），`bootstrap.required=true`。义务按 `gate-rubric.md` §五 `:83`：按分支口径判一次 + 双指纹留痕（分支口径 fp / master 口径 fp）+ 合并后 master 侧复核。

- 边界：bootstrap **只解锁口径自指**（判定器改判定器时的自指悖论），[禁止] 当作层证据豁免或全局跳过门禁。

## Risks / Trade-offs

- **[Risk] 短路判据自身有漏** → 缓解：fail-closed 三态兜底（`ambiguous` / `undetermined` / 未登记路径全走全跑）+ 等式留痕可事后复核 + 首轮以 advisory 形态只记录不短路（见 Migration）。
- **[Risk] 程序面名单漂移**（新增目录被误判非程序面）→ 缓解：D1 的 fail-closed 默认（未登记 = 程序面），最坏多跑一轮而非漏测。
- **[Trade-off] 单分支轮短路依赖「只有一个对象」这一前提** → 并行 batches 时自动失效回退全跑，属预期行为，不是缺陷。
- **[Trade-off] 指纹等式留痕加重报告体例**（qualify / admit 各多一节）→ 接受：这是「可复核」的代价，且复用既有 fingerprint 机制不引入新算法。

## Migration Plan

1. **advisory 阶段**：先只加 `program_surface` 判定与输出字段，门禁行为不变（只记录判定值、不短路），跑一轮 qualify + admit 观察判定准确性；
2. **启用阶段**：`gate-rubric.md` 与两侧标准落 `not_applicable` / `covered-by-qualify` 判据，短路生效；
3. **bootstrap**：本 change 自身按 D7 走分支口径 + master 口径双指纹，合并后 master 侧复核；
4. **回滚**：`program_surface` 字段保留、把短路分支改为恒走全跑即回现状（不改数据结构，只改消费点）。

**最后更新**：2026-11-27
**版本**：1.0
