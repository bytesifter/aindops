# Proposal

## Why

两轮项目审计（2026-12-11 冒烟首跑 + 同日二轮）实证：C6 机械格对 3 个已发布 tag 区间（1.0.0 / 1.1.0 / 1.2.0）的 194 条区间合并产出 46 条「缺归档候选」，台账列全部「未核」。其中主干同步免核判据是纯词面（`skills/aind-project-audit/scripts/tag_closeout.py:23` 的 RE_SYNC_HINT 三词 + `:30-31` 的源分支名白名单），漏检证据在案：`merge(strata): 合入 master 305ec66`、`merge: master 融合`、`merge master（机械合成…）` 等主干同步合并变体全部落在三词面之外，被误判为「准入合并候选」。历史对账债长期挂账（问题台账 F-211，已派发承接），上轮审计报告的汇总登记建议曾悬空未登记，候选面每轮审计重复产出——审计与发布两线都无法按指认复核历史合并的归档状态。

## What Changes

- **免核判据换主判据（裁决 C 案修正：拓扑主判据 + 词面降级兜底；2026-12-13 lead 裁决修正形态）**：免核 ⇔ 合并提交 M 的对方父 p2（`git log --format=%P` 第二父；单父提交不属合并）∈ HEAD 主干一阶父链（`git rev-list --first-parent HEAD` 集合成员判定）——p2 在主干一阶父链上 ⇔ 未把侧支内容引入主干，即主干同步 / 收敛合并，无独立准入 change 可核；原「`merge-base --is-ancestor` 可达区间基准」形态经首跑对拍锚证伪否决（记因见 design.md D1）。
- **词面降级兜底**：git 拓扑判定不可用时降级主题词表（RE_SYNC_HINT 保留并扩「合入 master / master 融合 / merge master」）。
- **闭环判据收紧**：两判均不中 = 准入合并候选；复核条件 = 归档目录匹配（现有 match_archive）**且**对应归档 change 在台账有承接行（承接反查），两者齐备方可由「未核」转「闭环」。
- **引擎改点**：`skills/aind-project-audit/scripts/tag_closeout.py`——`list_merges` 增 parent 采集、`classify` 换主判据（拓扑优先、词面兜底、异常降级路径）、`collect` 与输出列注记随行；脚本保持非门禁（退出码恒 0），不动共享 checker。
- **口径随行**：`norms/core/AGENTS-audit.md` §3.3 C6 矩阵行注记改「免核 = 拓扑判定（第二父属右端 tag 主干历史）」（:104-107 附近）。
- **46 条候选逐条复核**（apply 阶段执行）：跑改后脚本取候选全表，逐条拓扑判定 → 命中归档目录 ∧ 台账承接反查 → 闭环 / 剩余人工核清单；复核结论落分析报告。

## Capabilities

本仓 `openspec/` 不设 specs（AGENTS.md §六.9）；本 change 为审计工具判据修订 + 历史对账复核，无 spec 级行为变化，`.openspec.yaml` 已声明 `skip_specs: true`。

### New Capabilities

（无——本仓不设 specs。）

### Modified Capabilities

（无——同上。）

## Impact

- `skills/aind-project-audit/scripts/tag_closeout.py`：`classify` / `list_merges` / `collect` / 输出列注记改写；纯标准库实现与退出码恒 0（非门禁）不变。
- `norms/core/AGENTS-audit.md`：C6 矩阵行注记口径随行。
- 复核结论落点：分析报告按先例落 `dev-notes/analysis/<YYYYMMDD>-<主题>/README.md`（具体落点与结构裁量见 design.md）；master 侧台账写（承接行闭环 / 关闭）不进本 change tasks，随收口经 admit 归口。
- 共享 checker（check_norms / check_skill_contracts 等）不触碰。
