# Proposal：enforce-admit-merge-form

## Why

准入链的合并形态一直是**自述**，没有机械事实面：`and-feature-admit` 已要求 `git merge --no-ff`（`skills/and-feature-admit/SKILL.md:52`、`references/integration-standards.md:60`），但合并后没有任何断言去证明「HEAD 是合并提交、第一父是合并前 master、第二父是 feature 尖端」。F-05 现场即其后果：master 被 fast-forward 后门禁 `carried []` 空跑，最终**无合并提交、无归档、无收口报告**。`closeout-chain-gaps` 1.x 修的是「门禁按 `--ref` 评估哪棵树」，没有修「合并没有合并提交」——内容是判了的，形态没判。

## 三条问题（已核验）

| 编号 | 现象 | 证据（短指针） | 后果 |
|---|---|---|---|
| F-05-a | 合并后无形态断言 | `skills/and-feature-admit/references/integration-standards.md:60` 只有 `--no-ff` 义务，无校验步骤；`SKILL.md:52` 同 | FF / 人工单提交也可被后续归档当作「已合并」 |
| F-05-b | 已合并对象无历史形态判定 | 标准 §四（合并）/ §五（归档）之间无「第二父 = 分支尖端」判定 | 绕过者可用归档「补票」，无合并提交也进档案 |
| F-05-c | 报告无形态事实 | `skills/_shared/templates/integration-report.md:31` 的合并结果列是 `已合并(--no-ff)` 自述 | 事后无法从报告区分「真 --no-ff」与「FF / 单提交」 |

## What Changes

- **新增共享判定器** `skills/_shared/worktree_merge_form.py`（纯标准库 + pytest）：
  - `postmerge`：`HEAD` 必须是合并提交，且 `HEAD^1 == before`、`HEAD^2 == feature`；
  - `precheck`：`feature` 若已是 `master` 祖先，则在 master 历史中找「第二父 == feature」的合并提交——找到 = `already_merged`，找不到 = `bypassed`（绕过 / FF，必须停）；
  - 退出码 `0` / `1` / `2`（`2` = git 不可判，[禁止] 当通过）。
- **标准 §四 接两道判定**：合并前记录 `before` / `feature_tip` 并跑 precheck；合并后立即跑 postmerge。非 0 → 停：不回收派生对象、不归档、不收口、不发布，报告三项事实（HEAD / 两父 / reason）。
- **标准 §五 归档前补历史形态判定**：对「已合并」对象用 precheck 的历史分支，缺合并提交 → 记「形态异常（绕过）」，不归档。
- **报告模板**：合并结果列改 `已合并(--no-ff, <merge_sha>，形态 ok)` / `形态异常(<reason>)`；`SKILL.md` 停止清单补「合并形态异常」（不动第 52 行，避开与在飞 change 的相邻行）。
- **负向测试**：FF / 人工单提交 / 第二父错 / `before` 被并发移动 / 历史只有 FF —— 全判 invalid 或 bypassed；`--no-ff` 与「历史找到合并提交」判 ok。

## Capabilities

本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。入口动词集合、退出码词汇、证据契约均不变——变化只在**准入编排的判定强度**（形态异常从「可继续」收紧为「停」），行为契约归 `references/integration-standards.md` 随包标准，不另立 spec。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 共享引擎 | 新增 `skills/_shared/worktree_merge_form.py` + `skills/_shared/tests/test_worktree_merge_form.py` | 2 文件 |
| 准入标准 | `skills/and-feature-admit/references/integration-standards.md` §四 / §五 | 1 文件 |
| 准入编排 | `skills/and-feature-admit/SKILL.md` 停止清单一条 | 1 行 |
| 报告模板 | `skills/_shared/templates/integration-report.md` 合并结果列与填写规则 | 1 文件 |
| 台账 | `docs/roadmap.md` §7.1 F-05 行 | 1 行 |
| 不在本 change | 历史已发生的绕过回改（只报告、不重写 master 历史）；回滚动作（`reset --hard` 只交人执行）；门禁 `judge()` 内容判定（不混入形态） | — |

**上游引用（细化链）**：愿景 = `docs/roadmap.md` §7.1 F-05（本 change 即其「去向」）；行为标准 = `skills/and-feature-admit/references/integration-standards.md` §四 / §五（skill 内部唯一权威，规则正文不改）；架构 = `docs/architecture/business.md` 收口链（无需改）；技术方案 = `docs/technical/` 无准入形态 topic，按 `norms/AGENTS-project.md` §6.3「常规修正允许显式标注该层不存在」处理。

## 风险

- **历史不回改**：已绕过 master 的形态只能报告；本 change 重在阻断下一次「先 FF 再补票」。重写历史不在范围，也不建议。
- **恢复动作破坏性**：`reset --hard <before>` 会丢合并结果，[必须] 交人确认；判定器只报事实。
- **文本邻接在飞 change**：`SKILL.md` 与 `docs/roadmap.md` 与 `close-async-evidence` 有相邻行，合并冲突为单行级，按并集解。
- **过渡期**：判定器先于真实 admit 落地，下一轮 admit 才会实际触发 postmerge / precheck；本轮以 pytest 临时仓自证。
