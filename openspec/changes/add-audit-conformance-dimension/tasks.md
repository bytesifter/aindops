# Tasks

## 1. 符合性面立法（AGENTS-audit.md）

- [ ] 1.1 编写测试 `skills/_shared/tests/test_audit_conformance_cells.py`：① AGENTS-audit.md 符合性面机械格（X2 / X4 / X5）引擎列引用的 checker 脚本文件在仓内存在；② SKILL.md 组点名清单与 §3.1 组闭集一致（含 符合性面）。验证：`python -m pytest skills/_shared/tests/test_audit_conformance_cells.py -q` 首跑红（组与格子未立法）
- [ ] 1.2 实现代码（规范立法）：AGENTS-audit.md——§3.1 组闭集加「符合性面」；§一/§二 补符合性语义（判定态映射，design D2）与规范基址解析（自查 / 指针两形态，design D3）；§三 新增符合性面格子表（X1–X7，断言引条款锚，design D5 查重结论随格留痕）；元数据 bump 1.2→1.3。验证：`check_norms.py .` rc=0；任务 1.1 断言①转绿

## 2. 判定面与 skill 接线

- [ ] 2.1 实现代码：`skills/aind-project-audit/references/conformance-face.md`（X1–X7 判定细则：依据 / 检查项 / 判定，形态对齐 norm-face.md；含三态映射、基址两形态取数差异、checker 适用性判定）；SKILL.md 组点名清单加 符合性面。验证：任务 1.1 断言②转绿；`python skills/_shared/tests/check_skill_contracts.py` rc=0
- [ ] 2.2 实现代码：`skills/aind-project-audit/references/audit-run-standards.md` §一「全量点名 = 五组」→ 六组（符合性面），其余口径不动。验证：`check_norms.py .` rc=0；六组口径与 §3.1 逐组一致
- [ ] 2.3 装配副本同步：`skills/aind-project-audit/**` 与 `skills/_shared/tests/` 新测试文件经 `skills/_shared/tests/local_copy_sync.py` 同步至 `.dsh/skills/`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_core_snapshot.py` rc=0

## 3. 文档映射与全量回归

- [ ] 3.1 文档影响核对：`docs/reference/skill-map.md` 的 aind-project-audit 行如列组清单则同步 符合性面（不变更 skill 计数）；变更-文档映射（`AGENTS-docs-flow.md` §二）核对无漏项。验证：核对结论留痕（同步或免改各记一行 + 依据）
- [ ] 3.2 全量回归：`python -m pytest skills/_shared/tests -q` 全绿；`check_norms.py .` / `check_skill_contracts.py` / `check_docs.py` rc=0。验证：各命令退出码 0

## Workflow follow-up

- 按 AINDops 收口链执行准出（aind-feature-qualify）与准入收口（aind-feature-admit）；本 tasks 不承载收口指派。
