# Design

## Context

See `proposal.md` - Why。现状（已核对 andops skill 与 myagent 实测报告）：

- **`and-integrate` 现状 7 步**：Step0 门禁 → Step1 盘点+合并门禁 → Step2 合并+push → Step3 归档 → Step4 M 链 → Step5 集成验证 → Step6 报告。
- **M 链判定**（`integration-standards.md` §六 + `_shared/worktree_classify.py`）：三重门控 ①master 脏 ②项目级无 in-progress change ③有 complete/archived 锚点；全满足才 `add -A → commit → push`。
- **锚点③的来源**：`worktree_classify.py` 的 `master_commit_anchor = next(c for c in changes if status in ("complete","archived"))`，`changes` 来自 `openspec list --json`（只列活动 change，**不列 `archive/`**）；`has_in_progress_change = any(status=="in-progress")`。
- **实测不收敛**（myagent master，两份集成报告）：第一轮 归档 3 个 complete → master 脏，②✗ → 跳过；第二轮 ②✗ 且 ③✗（归档后 `changes` 无 complete）。归档产物永久滞留，`master` 持续 dirty。
- **发布点**：Step2 合并后 push，Step4 条件 push。`git merge --no-ff` 本身是提交、工作区**不脏**；若本轮无归档，①不满足 → Step4 整步跳过 → 合并可能推不出去。
- **in-progress 的两种用法要区分**：master 提交门控（本 change 处理）vs 治理侧对「in-progress change 关联分支/worktree」的自保护排除（`worktree_gate.py` / branch 级 `change 门控`，**不动**）。

## Goals / Non-Goals

**Goals:**

- 收口（merge / archive / commit / push）收敛为**原子事务**，消除「做了活却提交不了」「锚点自毁」「合并推不出去」三类非收敛。
- 单发布点：一次 run 只发布一次，且发布不依赖「本轮是否有东西要提交」。
- 判定引擎（`worktree_classify.py`）与标准/SKILL/报告模板一致更新。

**Non-Goals:**

- 不为 master 上的 in-progress 残留增加「入口异常报告」（按用户决定：接受为无害残留）。
- 不改 `and-verify` / `and-local-governance` 的职责与流程。
- 不改 `worktree_gate.py` 的自保护排除、不改 branch 级 `change 门控`（in-progress 关联分支仍保留、不 pending_merge）。
- 不排空 master 上**既有**的滞留归档产物（一次性人工动作，不在本 change）。
- 不改项目 `deploy/`、不改 `norms/`。

## Decisions

### D1: 退役硬门控②——in-progress change 不阻断收口

- **决定**：master 工作区脏时不再检查「项目级无 in-progress change」。
- **依据**：master 的 `openspec list` 只反映 master 自身树；feature 侧在飞的 change 对 master 不可见（myagent 报告已证：分支侧 in-progress 的 `agentscope-209-upgrade` 不在 master 列表）。故 master 上出现 in-progress **只可能是违规残留**；按其阻断收口会把一个无关残留放大成永久阻塞。用户已确认「接受为无害残留，收口不理会」。
- **Alternatives**：把②改成「入口异常：master 含 in-progress 即停/报」——被否（用户选「接受」，且会为一次性违规长期拦人）。

### D2: 单发布点——合并只本地，发布统一在收口末步

- **决定**：Step2 只 `git merge feature/<分支> --no-ff --no-edit`，**删除** 其后的 `git push origin master`；发布移到收口末步。
- **依据**：合并 + 归档 + 提交 是一个逻辑「收口」，应一次发布；发布②若挂在条件步骤上，条件不满足即半发布/不发布。
- **Alternatives**：保留 Step2 push（原状）→ 中间态「有合并、无归档」；否。

### D3: 发布与提交解耦——发布不挂在「脏」上

- **决定**：收口末步 = `git add -A` → **若脏则 commit**（message 锚定本轮处理对象）→ **若 HEAD 领先 `origin/master` 则 push**。
- **依据**：修正「`merge` 后工作区干净 → 条件①不满足 → 合并永远推不出去」的洞。发布由「领先」决定，提交由「脏」决定，两者正交。
- **Alternatives**：把 push 仍放在「脏则 commit 且 push」里 → 合并（干净）永不发布；否。

### D4: 锚点③降为「提交信息锚点」（采样定死）

- **决定**：锚点来源 = **本轮 Step2/Step3 处理的对象**（本轮已知）；用于 commit message 与语义，**不再作硬门控**。[禁止] 引用 post-archive 的 `openspec list`（归档把 complete 移出 `changes/`，锚点自毁）。本轮无处理对象而 master 脏时，message 记「历史滞留收口」，仍提交。
- **依据**：③ 的现实来源 `changes` 被 Step3 归档消费（实测：第二轮 ③✗）。若把③保留为硬门控，会引入新的不收敛（历史滞留无本轮对象可锚），与「收敛」目标相悖。
- **Alternatives**：③ 保留为硬门控但从 Step1 快照取 → 仍无法排空历史滞留；否。

### D5: 判定引擎同步范围（`worktree_classify.py`）

- **决定**：master worktree 分支判定改为「脏 → `solidify` + `master_commit=true`」，删除 `has_in_progress_change` 前置与 `master_commit_anchor` 门控；`reason` 更新为「master 工作区脏，收口提交（含归档产物 / 历史滞留）」。
- **不动**：branch 级 `change in-progress` 门控（关联分支 keep、不 pending_merge）、`worktree_gate.py` 的 G3 自保护排除、`merged_to_master` 判定。
- **理由**：`has_in_progress_change` 与 `master_commit_anchor` 仅服务 master 提交判定（grep 确认），退役后无其他消费者。

### D6: 文字同步

- **决定**：同步 `SKILL.md`（硬边界 L26、Step2、Step4、description 的 ⑤ 措辞）、`integration-standards.md` §六、`report-template.md` 的三条件表述、`classify-contract.md`（§solidify 行、master 判定说明、版本记录）。
- **理由**：行为正文在 `references/`，须与引擎一致；报告模板的三条件表述若不改会让执行者按旧门控行事。

## Risks / Trade-offs

- **[master 脏但无本轮业务锚点也提交]** → master 的未提交改动只可能来自 `and-integrate` 自身（归档产物 + 报告）；提交 message 记「历史滞留收口」；风险低。
- **[退役②后master 上的违规 in-progress 残留无人发现]** → 接受（用户决定）；规范 `AGENTS-openspec.md` §六仍禁止在 master 生成 change，属规范层约束，不在本 change 补检测。
- **[单发布点使合并可见性延后到收口末]** → 接受（原子性优先）；一次 run 内 merge→push 间隔短。
- **[`worktree_classify.py` 为三 skill 共享]** → 仅改 master 分支判定；branch 级门控与 gate 自保护不动；新增单测覆盖「脏 master → master_commit=true（无视 in-progress）」。
- **[发布「领先即推」可能推到非预期内容]** → 发布前 `git -C <master> status` 与 `git log origin/master..master` 已足以判断；master 是 and-integrate 独占写入口。

## Migration Plan

1. 改 `_shared/worktree_classify.py` master 分支判定 + `_shared/references/classify-contract.md` + `_shared/tests/test_worktree_classify.py`（新增用例）。
2. 改 `and-integrate/SKILL.md`（Step2 / Step4 / 硬边界 / description）与 `references/integration-standards.md` §六、`references/report-template.md`。
3. `and update` 重生成 `.opencode/skills/`（源仓库场景）。
4. 验证：`python -m pytest skills/_shared/tests/` 通过；grep 确认无残留「无 in-progress change」硬门控表述（branch 级门控除外）。

Rollback：还原上述文件即可，无数据迁移。

## Open Questions

- master 上既有滞留归档产物的一次性排空由谁执行（人工一次提交 / 下一次收口自动排空）——不影响本 change 的结构与任务。
