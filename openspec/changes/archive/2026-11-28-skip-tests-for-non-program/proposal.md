# Proposal

## Why

收口链对「改动性质」不敏感，三类无信息量的重跑被系统性重复：

- **非程序改动照跑 101 链**：docs / norms / skills / 配置迭代没有程序面改动，却仍要经目标机供给、`check`、`build`、`up` 与三层测试；验证义务实际由本地静态检查与内容面审计承接（D-16 实证：三层均 `not_needed` 而 `build` / `up` 仍在 101 执行）。
- **单分支轮 T2 无信息量**：admit 只合并一个对象、master 树相对分支尖端 diff 全落非被测面时，重测结论必然等于准出结论，却仍付全链（myagent 实测 39 分钟 / 轮，D-17）。
- **三件套语义复判重复两遍**：qualify 判过一次，admit 对**未变更**的三件套再全量 AI 重判一次，且无任何对账依据可判「未变」（D-18）。

三条同族、同一批文件（门禁引擎 + 收口标准 + 门禁 rubric），台账已各写明「同批 / 合并裁决」，故合并为一个 change。

## What Changes

- **新增「程序面改动判定」入口判据**：引擎算全部改动路径（含未提交 / 未跟踪），逐路径比对项目声明的程序面；AI 只复核 `skills/*.md` / `norms/` 等行为载体的语义影响。任一命中或存在歧义即照旧全跑（fail-closed）。T1（qualify）与 T2（admit）共用同一判定。
- **非程序改动短路**：跳过目标机供给 / `check` / `build` / `up` 与三层测试；验证义务由本地静态检查、内容面审计、一致性核对承接；结论记 `not_applicable`（一等结局），[禁止] 记 `skipped(waived)`。
- **admit 单分支轮同树短路**：本轮仅合并一个对象、且 master 树相对分支尖端的 diff 全落非被测面（现行排除面 ∪ `dev-notes/issues.md` 单写者台账 ∪ openspec 归档移动）→ 记 `covered-by-qualify`（一等结局），留痕两侧指纹等式。多分支轮或存在其他代码合入则照旧三层全跑。
- **三件套语义复判指纹承继**：qualify 报告留痕三件套内容指纹（体例小改），admit 对拍；指纹相等 → 记「复判 = 承继准出结论（指纹等式）」，仅复核机械面；指纹不等（删 / 改文档）→ 照旧全判，保留防「准出后删文档」窗口。
- **纯文档豁免收敛**：「纯文档白名单」「程序面判定」「T2 单分支轮排除面」三套判据收敛为一张**程序面路径集**声明，纯文档豁免降为其子集判定，消除三处口径并存。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`（程序面判定、单分支轮 diff 判定、三件套指纹对拍、排除面收敛）
- `skills/_shared/references/gate-rubric.md`（`covered-by-qualify` / `not_applicable` 判据与承继条件）
- `skills/and-feature-admit/references/integration-standards.md`（T1 / T2 短路条件与不继承口径）
- `skills/and-feature-admit/SKILL.md`、`skills/and-feature-qualify/SKILL.md`（义务段引用新判据）
- `skills/_shared/references/closeout-orchestration.md`（共用的短路判定在编排中的位置）
- `skills/_shared/templates/qualify-report.md`（三件套指纹字段与承继留痕节）
- 台账承接：D-16 / D-17 / D-18（三条合并裁决，同一 change）

## 上游引用

- 测试分层与分层表态义务：`norms/core/AGENTS-test.md`
- 纯文档迭代豁免（现行白名单口径）：`norms/core/AGENTS-docs.md` §1.8
- 准入 / 准出语义判据：`skills/_shared/references/gate-rubric.md`
- 收口链编排事实：`skills/_shared/references/closeout-orchestration.md`
- 台账：D-16（非程序改动短路 101 链）、D-17（单分支轮同树短路，A / B 待裁）、D-18（三件套指纹承继）
