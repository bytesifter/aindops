# Tasks

## 1. 删除占位桩

- [x] 1.1 删除 `skills/and-version-release/` 目录
- [x] 1.2 删除 `.dsh/skills/and-version-release/` 镜像副本
- [x] 1.3 `.dsh/.andops-manifest.json`：skills 去 1 项（拆分后 28 → 27）

## 2. 守卫与文档

- [x] 2.1 `check_skill_contracts.py`：删除 `PLACEHOLDER = "and-version-release"` 常量与所有引用分支
- [x] 2.2 `docs/reference/mode-matrix.md`：删除 `and-version-release | release` 行
- [x] 2.3 `docs/architecture/system-model.md` §3：负责列改为「发布能力（未实现，见 `docs/reference/skill-map.md` 占位）」
- [x] 2.4 `docs/reference/loops.md` §5：同上；保留目的 / 门 / 终态 / 现状描述
- [x] 2.5 复核 `docs/reference/skill-map.md` 发布占位行（release / approve / deploy / rollback）仍完整

## 3. 验证

- [x] 3.1 `check_skill_residue.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_docs.py` 全绿
- [x] 3.2 全仓 `and-version-release` 活跃面 0 命中（历史归档与台账除外）
- [x] 3.3 命令面复核：无 `and-version-release` 目录即无该命令
