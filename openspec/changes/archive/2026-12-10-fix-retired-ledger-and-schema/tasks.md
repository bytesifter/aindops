# Tasks

## 1. 旧名台账结构守卫（F-197 ①）

- [x] 1.1 编写测试：`test_check_skill_contracts.py` 增重复 `new` 键 / retired 项缺 `new` 两用例，`test_clean` 增结构零问题断言
- [x] 1.2 实现：`check_skill_contracts.py` 增 `retired_ledger_structure_issues()`（`yaml.compose` 原始节点树检重复键 / 缺键），并入 `main()` 的「旧名」类

## 2. 规范面三处修复

- [x] 2.1 实现：`norms/core/retired-names.yaml` 删除 `and-tidy` 项内两条孤儿 `new` 键，恢复 `and-tidy → and-env-tidy`
- [x] 2.2 实现：`norms/core/mode-schema.md` §四规则 8 闭集补 `readiness`（与 §一 对齐）
- [x] 2.3 实现：`norms/core/AGENTS-skill.md:12` 官方链接 `agents-aind-tools` 改 `agents-and-tools`

## 3. 快照、镜像与回归

- [x] 3.1 实现：`sync_core_snapshot.py` 再生 `mode-schema.md` 核心快照；`local_copy_sync.py` 同步 `.dsh/`
- [x] 3.2 回归：`pytest test_check_skill_contracts.py` 45 项全绿；`check_skill_contracts.py` 0 处命中；`sync_core_snapshot.py --check` 与 `check_skill_copy_sync.py` 0 处不一致
- [x] 3.3 文档影响分析：改动在 `norms/core/` 与 `skills/_shared/`，`docs/` 无对应文档；仅 `AGENTS-skill.md` 外部链接修复，无下游迁移
