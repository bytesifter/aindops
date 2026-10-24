# Tasks

## 1. 五面改名（两 skill 标识迁移）

- [x] 1.1 `git mv` 两 skill 目录（`skills/and-design-system-audit` → `skills/and-design-audit`、`skills/and-openspec-upstream-audit` → `skills/and-upstream-audit`），并替换目录内全部自引用名（`and-design-audit` 侧：SKILL.md 3 处 + `references/audit-standards.md` 3 处；`and-upstream-audit` 侧：SKILL.md 2 处 + `references/audit-standards.md` 2 处 + `lint.py` 1 处）。验证：`git grep -n "and-design-system-audit|and-openspec-upstream-audit"` 限定两 skill 新目录内 0 命中
- [x] 1.2 spec 目录改名（`openspec/specs/and-design-system-audit/` → `openspec/specs/and-design-audit/`、`openspec/specs/and-openspec-upstream-audit/` → `openspec/specs/and-upstream-audit/`）并替换指针文本内名（各 3 处，Requirements 与场景语义不变）。验证：`openspec validate` 通过，两份 spec 文件内旧名 0 命中
- [x] 1.3 `.opencode` 面对齐：删除旧 `.opencode/commands/<old>.md` 与 `.opencode/skills/<old>/`，运行 `skills/_shared/local_copy_sync.py` 自举本 worktree 镜像。验证：`check_skill_contracts.py` I1 五面一致全绿

## 2. 活跃面交叉引用与台账

- [x] 2.1 替换根 `AGENTS.md` §三（1 处）、`docs/architecture/README.md`（1 处）、`docs/roadmap.md`（1 处）中的旧名。验证：`git grep` 三文件旧名 0 命中
- [x] 2.2 替换其他 skill 交叉引用：`skills/and-env-ready/`（SKILL.md 1 + readiness-standards.md 1）、`skills/and-implementation-audit/`（SKILL.md 4 + audit-standards.md 1）、`skills/and-norm-audit/`（SKILL.md 2）。验证：活跃面 `git grep` 两旧名命中仅剩 `norms/retired-names.yaml` 台账自身
- [x] 2.3 `norms/retired-names.yaml`：新增 2 条（`and-design-system-audit` → `and-design-audit`、`and-openspec-upstream-audit` → `and-upstream-audit`，`since` 记本 change 生效日），并把既有 `audit-design-system`、`audit-openspec` 两条的 `new` 目标更新为最终名（design D2）。验证：`check_skill_contracts.py` I2 扫描绿 + `--check-allow` 无新增豁免需求

## 3. 规范微编辑（skip_specs）

- [x] 3.1 `norms/AGENTS-skill.md` §二 命名块补一句「对象段 [必须] 为单个词」（措辞按 design D4：[禁止] 对象段内连字符复合，多层概念取上位词、细节由 description 承载），元数据更新（版本 2.7 → 2.8，最后更新 2026-10-24）。验证：`check_norms.py` 全绿（模态 / 加粗 / 元数据检查含新句）

## 4. 集成验证

- [x] 4.1 三守卫全绿：`check_skill_contracts.py`、`check_skill_residue.py`、`check_norms.py`；`_shared` unit 套件（`pytest skills/_shared/tests/`）通过。验证：退出码 0
- [x] 4.2 路由面核对：两 skill 新 `description` 反触发互指新名（`and-design-audit` ↔ `and-upstream-audit`）；`openspec list --specs` 显示 `and-design-audit`、`and-upstream-audit` 新 spec id。验证：清单与 description 读面一致

## Workflow follow-up

- 按 `AGENTS-skill.md` §二改名纪律：merge 及本 change 归档之后，在长期 worktree 复跑旧名终检（五面 + I2 + residue）——feature worktree 结构性看不见空壳目录与归档写回。
- master 侧 `and update` 再生 `.opencode/skills/` 副本；提交信息与治理报告写明改名，提醒已安装项目更新副本。
