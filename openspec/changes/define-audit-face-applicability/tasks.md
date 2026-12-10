# Tasks

## 1. 判据成文

- [x] 1.1 `skills/aind-design-audit/references/audit-standards.md` §适用范围 增三态判据（适用 / 不适用〔仅层缺位，须引依据〕/ 未命中〔diff 未触碰，记 skip〕）。验证：grep 三态名称与「[禁止] 记为 N/A」命中
- [x] 1.2 同节增豁免原则句（豁免依据须落本面判据、[禁止] 跨条援引他项先例）。验证：grep 「跨条援引」命中且未新增单例条款
- [x] 1.3 `skills/aind-design-audit/SKILL.md` 义务 / 报告口径增「适用性结论」行要求（三态 + 依据）。验证：grep 「适用性结论」命中；`check_skill_contracts` 不新增命中（存量 2 处旧名在 master 基线同红，非本 change 引入）

## 2. 样例验证（本迭代自证）

- [x] 2.1 以本迭代（`checker-consistency`）为对象跑一次 `aind-design-audit`，报告含三态结论行与依据。验证：报告 grep 三态取值 + 依据段（缺位声明 / diff 触碰面）
- [x] 2.2 反向用例：设计文档层存在但本轮未触碰 → 结论为「未命中（skip）」而非「不适用」。验证：同一报告内该情形不出现 `N/A` 误判

## 3. 收尾

- [x] 3.1 文档一致性。验证：`check_docs.py` / `check_norms.py .` `rc=0`（skill 文件不被 §六.2 结尾字段约束）
- [x] 3.2 change 校验。验证：`openspec validate "define-audit-face-applicability" --type change` `rc=0`

## Workflow follow-up

- 内容面路由闭集扩展（implementation / upstream 两审计）由另一迭代的 change 承载，本 change 不触碰 `closeout-orchestration.md` / `gate-rubric.md`。
- 准出与准入按项目流程执行。
