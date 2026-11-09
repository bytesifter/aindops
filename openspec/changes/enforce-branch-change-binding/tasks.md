# Tasks：enforce-branch-change-binding

## 1. 在途分支绑定预检（D6）

- [x] 1.1 以 `worktree_branch_changes` 口径实测 `feature/converge-dev-notes-strata` 与 `feature/define-audience-faces-converge-templates` 的关联 change 集与基数，结果留痕本迭代 README；基数 > 1 → 按绑定违规先拆分再继续后续任务。验证：两分支基数记录在案，无未处置违规

## 2. 引擎 `branch_binding` 判定块（D1-D4）

- [x] 2.1 `skills/_shared/worktree_merge_check.py` 引入 `worktree_branch_changes` 口径（该模块目标零改，如需导出接口则最小调整），`judge()` 新增判定块：关联 change 集 > 1 → reasons 记「分支绑定违规（携带 N 个 change：<清单>）」，JSON 输出 `branch_binding` 字段（reasons 透出顶层，复用 `docs_triad` 模式）；基数 0 / 1 → ok，无 CLI 新参数。验证：构造 1:1 / 堆叠 / 基数 0 三态临时样例跑 `judge()`，输出形状与 reasons 文案符合 D3
- [x] 2.2 `skills/_shared/tests/test_worktree_merge_check.py` 新增用例：①1:1 通过 ②堆叠 2 change fail-closed 且 reasons 含 change 清单 ③基数 0（纯文档迭代形态）通过 ④D4 回归——分支 merge master 后三点 diff 无 master 侧污染，关联集恒等自身。验证：pytest 全绿

## 3. skill 与标准触点（绑定面）

- [x] 3.1 `skills/and-feature-qualify/SKILL.md` [门禁] 区增绑定基数判定一条（指针式：判据引 `AGENTS-openspec.md` 绑定判定与引擎判定块，不复述正文），版本递增。验证：`check_skill_contracts.py`、`check_no_action_verbs.py` 通过，条目在位
- [x] 3.2 `skills/and-feature-admit/SKILL.md` [门禁] 区增同语义条目，版本递增。验证：同 3.1
- [x] 3.3 `skills/and-feature-admit/references/integration-standards.md` §三判据全集补「分支绑定基数」、§八「未合并（原因）」清单补「分支绑定违规」。验证：原因关键词与引擎 reasons 文案逐字一致（grep 比对留痕）
- [x] 3.4 `skills/_shared/templates/integration-report.md` 填写规则的原因枚举补「分支绑定违规」。验证：`test_integration_report_template.py` 通过

## 4. S3 声称对树核对（admit AI 检查项，D5）

- [x] 4.1 `integration-standards.md` §八 AI 门禁层语义检查项新增「声称对树核对」：收口报告「承载 / 落地 / 已入 / 已合并」类声称在写入时点对树核对（`git cat-file -e` / 路径存在性 / `git log`），失真即当轮更正后入库；冻结报告与裁定书属历史快照语义 [禁止] 回改，更正走 T2 证据提交追加「更正」行（复用 §六 既有语义，零新机制）；本文件「最后更新 / 版本」随 3.3 与本条合并一次递增。验证：标准文本含检查项且与 D5 一致；未新增任何检查器文件

## 5. norms 指针与守卫回归

- [x] 5.1 `norms/AGENTS-openspec.md` 绑定判定处补单句指针（绑定基数由合并门禁机械断言、堆叠分支属绑定违规；判据指针不复制正文），「最后更新 / 版本」递增。验证：`check_norms.py` 全绿（含 norm-anchor-resolves / skill-pointer-health）
- [x] 5.2 守卫套件回归 + 装配面同步：`check_norms.py` / `check_skill_contracts.py` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` / `test_worktree_merge_check.py` / `test_integration_report_template.py` 全绿；运行 `local_copy_sync.py` 同步装配面副本。验证：全绿输出留痕，`.opencode/skills/` 与 `skills/` 逐字节一致

## 6. 迭代三件套（随迭代产物）

- [x] 6.1 产出本迭代三件套于 `dev-notes/feature/<YYYY.MM.DD>-enforce-branch-change-binding/`（requirements.md / design.md / test-plan.md，齐备判据 `norms/AGENTS-docs.md` §1.8；test-plan 含机器读 `test-stances` 表态段，表态依据本 change 触及面确定）。验证：引擎 `docs_triad` 对本迭代判定全 ok、表态段被 `extract_declared_stances` 正确解析

## Workflow follow-up

- 准出：`/and-feature-qualify`（合入 master 同步主干、部署验证、分层测试、推送分支；引擎改动使树指纹变化，在途证据按冻结契约重取）
- 准入：`/and-feature-admit`（门禁 → 合并 → 归档 → 收口提交与发布 → master 集成验证）
- 新门禁实跑复核：首次 admit 以 `branch_binding` 判定块重评全部待合并对象（含 1.1 预检过的两分支），「未合并（原因）」区按新原因类别留痕
