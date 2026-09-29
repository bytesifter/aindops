# Tasks

## 1. 判定引擎（classify）

- [x] 1.1 扩展 `skills/_shared/worktree_classify.py` is_master 分支：master 干净 → keep「master worktree 执行入口，自保护」；master dirty 且项目存在任一 in-progress change → keep「迭代在飞，master 不收口」；master dirty 且无 in-progress 且存在 complete change 锚点 → solidify（`master_commit: true` 标记）；master dirty 且无 complete 锚点 → keep「无 change 锚点，不臆断提交」。验证：对盘点 JSON 跑 `python worktree_classify.py --stdin`，master 脏+无锚点场景输出对应 keep 与 reason，脏+有 complete 锚点场景输出 solidify 且 master_commit=true
- [x] 1.2 判定数据复用 inventory 已有字段（`git_worktrees[].dirty`、`changes[].status`），不新增数据源；锚点取 `inventory.changes` 中 status=complete 的 change（多个取清单首个）。验证：单元构造 inventory（master dirty + changes=[{status:complete}]）输出 solidify；changes=[] 或全 in-progress 输出 keep
- [x] 1.3 同步 `skills/_shared/references/classify-contract.md`：处置表 solidify 行补充 master 分支、判定规则 is_master 优先级说明、版本记录追加「master 工作区提交」。验证：契约文档与 classify 实际判定行为一致（逐条对照 1.1 的场景）

## 2. Skill 编排（SKILL.md）

- [x] 2.1 扩展 `skills/and-worktree-governance/SKILL.md` Step 5 固化链：新增 master 分支 M0-M3 子链（M0 先落盘治理报告 → M1 `git -C <master> add -A` → M2 commit `governance: <关联 change 主题> master 收口` → M3 push origin master），与游离态 B1-B4 并列，按 `master_commit` 标记分派。验证：执行固化链分支逻辑，master_commit=true 走 M 链、其余走 B 链
- [x] 2.2 更新 Step 7 治理报告时序：master 提交场景下报告先于提交落盘（M0），报告随提交入库；非 master 提交场景保持原时序。验证：报告落盘动作在 M1 之前执行
- [x] 2.3 更新停止纪律：master 提交链任一 git 命令失败（add/commit/push）→ 停下报告进入「异常」，禁用 `--force`，与 B4 推送失败处理一致。验证：mock push 失败场景，治理停下并产出异常报告

## 3. 治理规范（norm）

- [x] 3.1 扩展 `norms/AGENTS-worktree-governance.md` §三 固化标准：增加 master 分支提交口径（触发条件三重门控：master 脏 + 项目级无 in-progress change + 存在终结 change 锚点；先落盘报告 → add -A → commit 到 master → push；message 基于关联 change 主题；无锚点不提交），版本与最后更新递增。验证：规范文本与 spec delta「master 工作区提交」需求逐条对应，`最后更新/版本` 字段更新

## 4. 报告模板

- [x] 4.1 更新 `skills/and-worktree-governance/references/report-template.md`：新增 master 提交小节（目录 / commit message / 提交 hash 由 git log 提供不写入报告 / 推送结果），并注明 master 提交场景下报告先落盘随提交入库。验证：模板覆盖 master 提交动作结果，且不与「报告独立于被删会话」要求冲突

## 5. 集成验证

- [x] 5.1 全链路 dry-run：对当前项目跑 inventory → gate → classify（idle-days 默认），确认 master 分支在新逻辑下输出正确判定且不影响既有对象处置；验证 classify 输出中非 master 对象判定与修改前一致（无回归）。验证：对比修改前后 classify 输出差异仅限 master 分支
- [x] 5.2 归档 spec delta 至主 spec 并校验：`openspec validate` 通过，`openspec archive` 后主 spec 含新增/修改需求。验证：`openspec validate` 无错误，主 spec 中「master 工作区提交」「master 工作区提交的推送边界」「master worktree 执行入口」文本齐全
