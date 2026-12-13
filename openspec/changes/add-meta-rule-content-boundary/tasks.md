# Tasks

## 1. 守卫扩展（先红）

- [x] 1.1 编写测试扩展 `skills/_shared/tests/test_audit_conformance_cells.py`：④ 列闭集——三维度行表列头恰为「编号 / 锚 / 引擎 / 状态」（维度①③无对象域小节列）；⑤ 报告纪律单权威——`dev-notes/analysis` 在 norms/core/AGENTS-audit.md 零命中；⑥ §六.11 在场——AGENTS.md 含「11. 规范与能力的内容边界」条目且单一权威家族归族行含 §六.11。验证：`python -m pytest skills/_shared/tests/test_audit_conformance_cells.py -q` 新三断言红（④列未瘦 / ⑤未迁 / ⑥未立法）

## 2. 宪法立法与规范瘦身

- [x] 2.1 实现代码（修宪）：AGENTS.md——§六 新增条目 11「规范与能力的内容边界」（design D10 正文）；§六 前言归族表单一权威家族加「§六.11 宿主内容边界」；元数据 bump 4.22 → 4.23、最后更新 2026-12-13。验证：`check_norms.py .` rc=0；任务 1.1 断言⑥转绿
- [x] 2.2 实现代码（瘦身）：norms/core/AGENTS-audit.md——§3.3 三维度行表瘦为四列（编号 / 锚 / 引擎 / 状态），断言散文删除、N 行锚直指 `AGENTS.md` §六.x（design D11 映射）、适用形态上收维度小节、字段闭集与 §3.1 同步（含扫漏条款 design D13）；§五 瘦为两条（只发现不修 / 沉淀规则与引擎池）；版本 2.0 → 2.1。验证：`check_norms.py .` rc=0；任务 1.1 断言①④转绿（行数 29 + 7 不变）

## 3. 吸收与接线

- [x] 3.1 实现代码：`skills/aind-project-audit/references/audit-run-standards.md`——finding 门槛与语义格纪律并入 §二、报告与待登记清单并入 §五（合并去重，design D12）；版本 1.1 → 1.2。验证：任务 1.1 断言⑤转绿；`check_norms.py .` rc=0
- [x] 3.2 实现代码：`norms/core/AGENTS-skill.md` §四 加从属声明行（本节为 §六.11 的 skill 侧细则，投影从属关系）。验证：`check_norms.py .` rc=0；人工核对 §四 原判定口径未变
- [x] 3.3 装配副本同步：`skills/_shared/tests/`、`skills/aind-project-audit/**` 经 `skills/_shared/local_copy_sync.py` 同步至 `.dsh/skills/`。验证：`check_skill_copy_sync.py` rc=0；`check_core_snapshot.py` rc=0

## 4. 全量回归

- [x] 4.1 全量回归：`python -m pytest skills/_shared/tests -q` 全绿（6 守卫断言 + 既有 969）；`check_norms.py .` / `check_skill_contracts.py` / `check_docs.py` rc=0。验证：各命令退出码 0

## 5. §六.11 贯彻（对象模型去项目化 + 登记簿迁出，design D16）

- [x] 5.1 编写测试调整：守卫断言①③④改读 `skills/aind-project-audit/references/cells.md`（新标记 `## 维度①/②/③`）；AGENTS-audit.md 侧加「无行表残留（ROW_ID 零命中）+ 登记簿指针在场」断言。验证：pytest 红（cells.md 未建）
- [x] 5.2 实现代码：AGENTS-audit.md v2.2——§1.1 三对象语义定义 + 落点两形态（自查投影标注 / 指针按被审项目声明解析）；§3 重构（§3.1 维度模型 + 扫漏 + 变更注记；§3.2 行登记簿指针与状态字段语义；§3.3 三维度声明块，行表移除）；版本 2.1 → 2.2。验证：`check_norms.py .` rc=0；norm 无行表残留断言绿
- [x] 5.3 实现代码：新建 `skills/aind-project-audit/references/cells.md`——三维度登记簿（36 行四列迁入 + 行 schema + 对象域子点名口径）。验证：断言①③④绿
- [x] 5.4 实现代码：`audit-run-standards.md` 权威源行更新（矩阵判定权威源 = norm §三 维度模型 + cells.md 行登记簿）。验证：`check_norms.py .` rc=0
- [x] 5.5 镜像同步与全量回归：`local_copy_sync.py` → `check_skill_copy_sync.py` / `check_core_snapshot.py` rc=0；`pytest skills/_shared/tests -q` 全绿；`check_norms.py .` / `check_skill_contracts.py` / `check_docs.py` rc=0。验证：各命令退出码 0

## Workflow follow-up

- 迭代页脚 change 清单随三件套起草补本 change（与前置 change 同分支承载）；按收口链走准出 / 准入，本 tasks 不承载收口指派。
