# Tasks

## 1. 判定引擎（classify + contract）

- [x] 1.1 扩展 `skills/_shared/worktree_classify.py`：新增 change 归档判定块——对 `inventory.changes` 中 status=complete 的 change，判定其关联分支（经 `correlations.change_to_branch`）是否已合并 master（`merged_to_master`）或无关联分支；是 → 输出归档标注（`archive_ready: true`，reason 引用 change 名）；分支未合并 → `archive_ready: false` 标 pending_merge「待合并（建议交审核）」；in-progress → 不标。验证：构造 changes=[{complete+已合并分支},{complete+未合并分支},{in-progress}] 的盘点，运行 classify 输出对应 archive_ready 标注
- [x] 1.2 同步 `skills/_shared/references/classify-contract.md`：归档判定规则（complete+已合并/无分支 → archive_ready；未合并 → pending_merge；in-progress → 不标）、输出结构增加 archive_ready 字段、版本记录追加「change 归档执行」。验证：契约文档与 classify 实际判定一致（对照 1.1 场景）

## 2. Skill 编排（SKILL.md）

- [x] 2.1 新增 Step 5a 归档子步骤：对每个 `archive_ready == true` 的 change，先按 `AGENTS-openspec.md` §二 归档钩子表逐项核验 5 项前置检查（三类任务完成 / 文档验证 / config.yaml 目录结构一致 / config.yaml 协议技术栈一致 / master 分支——master 项由门禁天然满足），全部通过后执行 `openspec archive <change> -y`；任一未过 → 停下报告进入「异常」。验证：对构造的 archive_ready change 跑归档流程，5 项检查通过后 change 移入 archive/、spec 合并进主 spec
- [x] 2.2 调整 Step 5 时序：归档（5a）→ 固化链 B 链（5b，既有不变）→ master 提交 M 链（5c）——归档产物（change 目录移动 + spec 合并）进入 M 链 `git add -A` 范围随 master 提交收口。验证：归档后 master 工作区含 archive 移动与 spec 变更，M 链提交包含这些产物并推送
- [x] 2.3 更新停止纪律：归档前置检查未过 / `openspec archive` 报错 → 停下报告记录未过项或错误，SHALL NOT 跳过检查强行归档。验证：mock 归档失败场景（如任务未全勾选），治理停下并产出「异常」报告

## 3. 治理规范（norm）

- [x] 3.1 扩展 `norms/AGENTS-worktree-governance.md`：新增 change 归档口径（complete + 分支已合并/无分支 → 归档；5 项前置检查引用 `AGENTS-openspec.md` §二 钩子表；归档产物纳入 master 提交链；分支未合并不归档标待合并），版本与最后更新递增。验证：规范文本与 spec delta「change 归档执行」需求逐条对应，`最后更新/版本` 字段更新

## 4. 报告模板

- [x] 4.1 更新 `skills/and-worktree-governance/references/report-template.md`：新增「归档」小节（change 名 / 5 项前置检查结果 / 归档结果 / spec 合并状态 / 是否随 master 提交入库），并注明归档与 master 提交链的时序关系。验证：模板覆盖归档动作结果，且不与「报告独立于被删会话」要求冲突

## 5. 集成验证

- [x] 5.1 全链路 dry-run：对当前项目跑 inventory → gate → classify，确认 change 归档标注输出正确、非 change 对象判定与修改前一致（无回归），且归档判定与既有 master 提交锚点判定（complete change 作锚点）不冲突。验证：对比修改前后 classify 输出差异仅限新增的 change 归档标注
- [x] 5.2 归档 spec delta 至主 spec 并校验：`openspec validate` 通过，`openspec archive` 后主 spec 含「change 归档执行」及修订后的「master 工作区提交」。验证：`openspec validate` 无错误，主 spec 两需求文本齐全
