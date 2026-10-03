# Tasks

## 1. 共享判定模块：合并门禁检查（worktree_merge_check.py）

- [x] 1.1 编写 `skills/_shared/tests/test_worktree_merge_check.py`（pytest，纯标准库判定函数测试），先于实现：覆盖测试计划声明需 unit/integration/e2e 且报告 0 失败→通过；声明层报告缺失→阻断且 reasons 含该层；报告存在但有失败→阻断；计划声明不需要的层报告缺失→通过（按需豁免）；测试计划目录缺失→按默认需全部层从严阻断；无代码任务 change（档位 1）→跳过 G3 不阻断。验证：`pytest skills/_shared/tests/test_worktree_merge_check.py` 全绿。
- [x] 1.2 实现 `skills/_shared/worktree_merge_check.py`（纯标准库，只读判定，复用 `git -C` 显式锁定/路径归一化/JSON 输出模式）：输入 `--dir <feature worktree>` + `--change <name>`，读取 test-plans/test-reports 目录、config.yaml 与 change 状态，输出 `{allowed, tier, reasons[], per_layer: {...}}`。验证：上述 pytest 用例通过，且 `python skills/_shared/worktree_merge_check.py --dir <样例> --change <name>` 输出合法 JSON。

## 2. 共享判定模块：classify 增加未合并原因字段

- [x] 2.1 扩展 `skills/_shared/tests/test_worktree_classify.py`（或同目录新用例）：断言 `pending_merge` 对象输出含 `reasons: []` 字段且默认空，孤儿分支/in-progress 分支标注不受影响。验证：`pytest skills/_shared/tests/` 全绿。
- [x] 2.2 修改 `skills/_shared/worktree_classify.py`：`pending_merge` 标注增加 `reasons: []` 字段（默认空 = 待合并门禁判定回填），inventory 输出契约同步。验证：2.1 用例通过。
- [x] 2.3 更新 `skills/_shared/references/classify-contract.md`：处置类型表与输出 JSON 示例增加 `reasons` 字段说明（`pending_merge` 默认空、由合并门禁判定结果回填）。验证：文档与 2.2 实现字段一致。

## 3. 行为标准：合并边界重写与 G3 判据（governance-standards.md）

- [x] 3.1 修订 `skills/and-worktree-governance/references/governance-standards.md` §七 合并边界：由「[禁止] feature→master 合并、只标注待合并」改为「门禁通过后自动执行 feature→master 合并（D8：`merge --no-ff` + push，冲突即停交人工）」；同步更新 §二/§五 中「待合并交审核」相关表述。验证：通读确认 §七 无残留「治理不执行合并」表述，且与 D8 一致。
- [x] 3.2 在 governance-standards.md 新增 G3 测试完整性判据小节（D2/D3 口径）：计划承诺→报告兑现逐层判定表、计划缺失默认需全部层、档位 1/2 分档（D1：按 change 是否有代码实现任务）。验证：判据表与 design D2/D3/D1 一致，可由 AI 直接照表判定。
- [x] 3.3 更新 governance-standards.md §八 报告要求：新增「未合并（原因）」区要求——只列门禁拦下的质量类原因（测试计划/报告缺失、任务未勾完、文档豁免失效、config 不一致），git 状态类（未推送/未提交/游离）由固化自愈不列原因（D5）。验证：报告要求与 D5 一致。

## 4. 行为标准：SKILL.md 执行步骤时序重构

- [x] 4.1 重构 `skills/and-worktree-governance/SKILL.md` Step 5 时序为 D9：Step 5a 固化 B 链 → Step 5b 合并门禁（调 `worktree_merge_check.py`，AI 补语义判定）→ Step 5c 自动合并（merge --no-ff + push）→ Step 5d 归档动作（A 链，master 合并后）→ Step 5e master 提交 M 链；Step 5a 归档小节（原 A0 前置检查）改为「A0 检查已前移至 Step 5b 合并门禁，归档动作执行 openspec archive，工具 validate 作第二道防线」。验证：通读时序图与 D9 一致，无残留「归档前置 5 项在 Step 5a 执行」表述。
- [x] 4.2 更新 `skills/and-worktree-governance/SKILL.md` 硬边界与反触发：「合并边界 [禁止] 执行 feature→master」改为「合并门禁通过后自动执行，冲突即停」；反触发「合并 feature→master → 不在本 skill 范围」删除/改为「合并冲突解决 → 人工介入」。验证：通读确认硬边界/反触发与 3.1 一致。
- [x] 4.3 更新 `skills/and-worktree-governance/SKILL.md` Step 4 总览示例与 Step 6 清理：`pending_merge` 列示改为「门禁过→合并 / 门禁不过→未合并(原因)」；已合并分支进入终端态清理（D9 Step 6）。验证：示例表格与 D5/D9 一致。

## 5. 报告模板：未合并原因区

- [x] 5.1 更新 `skills/and-worktree-governance/references/report-template.md`：将「待合并（建议交审核）」小节改为「未合并（原因）」，列为 `| 分支 | change | 档位 | 未合并原因 |`（原因可多项）；「归档」小节标注前置检查已前移合并门禁。验证：模板与 3.3/4.1 一致，填写规则同步。

## 6. 规范层：归档钩子表与归档时机修订

- [x] 6.1 修订 `norms/AGENTS-openspec.md` §三 openspec-archive-change 阶段钩子表：标注 4 项质量检查（三类任务勾选/文档差异/config 目录结构/config 协议技术栈）已前移至合并门禁在 feature worktree 执行，归档阶段保留「master 分支」位置约束；§六 归档时机补充「归档动作在 feature 合并进 master 之后执行」。验证：钩子表与 D4 前移口径一致，无残留「归档前执行全部 5 项」表述。

## 7. Spec 采用声明（已完成规划期，应用期核对）

- [x] 7.1 核对 `openspec/changes/add-worktree-merge-capability/specs/and-worktree-governance/spec.md`（delta：ADDED 合并能力采用声明 + MODIFIED 行为标准权威指针）与主 spec `openspec/specs/and-worktree-governance/spec.md`（Purpose 已更新为「合并 feature→master 门禁自动执行」）一致；应用阶段按 delta 执行归档合并。验证：`openspec validate` 通过，delta 与主 spec 措辞对齐。

## 8. 集成验证

- [x] 8.1 全量单测：`pytest skills/_shared/tests/` 全部通过（含既有 worktree_ops_gate / inventory / gate / classify 用例无回归）。验证：pytest 全绿。
- [x] 8.2 端到端演练（feature worktree 或本地样例仓库）：构造一个含代码任务的 complete change（测试计划声明 unit+integration、报告 0 失败）跑治理 Step 5b-5c——门禁过→自动 merge--no-ff→push；再构造「测试报告缺失」change——门禁拦、报告「未合并（原因：测试报告缺失）」、不合并。验证：两种场景行为符合 D2/D3/D8。
- [x] 8.3 文档一致性：通读 proposal/design/specs/tasks 与落地后的 SKILL.md/governance-standards.md/report-template/AGENTS-openspec.md 相互一致，无矛盾表述。验证：人工通读 + `openspec validate` 通过。
