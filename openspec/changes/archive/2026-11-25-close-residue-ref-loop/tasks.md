# Tasks

## 1. 授权单元口径落标准

- [x] 1.1 文档：`skills/and-feature-discard/references/discard-standards.md` §五 增「授权单元 = 树 + 其 checkout 的分支 ref」定义与成员列名要求（含尖端 SHA、合并判定、`orphan-after-removal` 标记）；§八 执行顺序写明「先树、后 ref」与逐成员四态。验证：两节含单元定义、成员清单字段、执行顺序三件事；全文与 `fix-target-reclaim-baseline` 判据无复述冲突。实测：§五 新增「授权单元（F-87）」段；§八 序列抬头标注步骤按单元成对执行；判据仍只留 `reclaim-contract.md` §二 指针。
- [x] 1.2 文档：`skills/and-feature-admit/references/integration-standards.md` §四 回收对象集改为按单元列目（树 + 其 ref 同批），并声明 ref 不另起授权。验证：对象集与 discard 侧单元定义逐项一致。实测：§五 表后新增「授权单元（F-87）」条，与 discard 侧措辞逐项一致。
- [x] 1.3 文档：`skills/_shared/templates/governance-report.md` 候选节与 C 表补单元行与 `members[]` 投影（不改 A 表对象类型）。验证：模板小节可机械对照单元定义；`check_lifecycle_object_list.py` rc=0。实测：候选节契约句已补「按授权单元立目 + `members[]`」；仓级 lifecycle checker 的 rc=1 为存量 F-159 legacy 实例（与本轮无关），模板本身 `test_governance_report_template.py` 8 例全绿。

## 2. 现场验证

- [x] 2.1 测试：以一棵已合并工作树 + 其分支 ref 为一个单元，验证一次授权覆盖两者、执行顺序「树 → ref」、四态账完整。验证：命令输出与 C 表单元行一致，尖端 SHA 入报告。实测：目标机 101 单元 `feature/skill-contract-alignment`（`f35433d4`）——供给树 → 干净检查 0 行 → `worktree remove` rc=0 → `branch -d` rc=0；终态 `worktrees`=bare+master、`refs`=master，未产生第二轮授权。证据 `test-reports/residue-unit-reclaim.md`。
- [x] 2.2 测试：未合并单元回归——确认成员仍走甲档逐对象显式授权，未被 D1 的单元授权扩大。验证：授权记录与拒绝路径一致。实测：本轮目标机无未合并 ref（0 候选）→ 回归路径**未触发**，[禁止] 虚构对象；单元口径明确「只解决授权与候选面，不放宽任何门槛」。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
