# 测试计划 —— align-machine-refs-to-skill-rename

> 对象：`and-machine-manage` 的 6 个测试的**路径来源**（改为自推导）、新守卫 `skills/_shared/tests/check_skill_self_ref.py`、两个在飞 change 产物的 16 处旧名引用、`references/machine-standards.md` §4.9 不变量。
> 编排机：Windows（Git for Windows bash）+ Python；**目标机：无需**（本 change 不触机）。
> 目的：让"引用跟随改名"到位——skill 内测试不再写死自身 skill 名；两个在飞 change 恢复可校验 / 可归档。

## 分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| 单元 | 新守卫（正例 / 反例 / 豁免 + 真实仓薄封装，共 9 例）；6 个测试全绿；全量 `bash -n`；`check_skill_residue.py`；`check_norms.py`；`openspec validate` ×3 | `pytest` / `bash` / `openspec` |
| 系统内 | **不适用** —— 本 change 为纯引用 / 路径收敛，无运行时对象、无部署 | — |
| 端到端 | **不适用** —— 同上 | — |

## 判定

单元层失败=0，且：① 新守卫对真实仓 **0 命中**、其单测 **9/9**（含负向：写死路径 / `.opencode` 镜像形式 / 跨 skill 形式均须被拒）；② **6 个测试全绿**（其中改名后原本双红的 `registry-ui-surface` 与 `prepare-configure-contract` 恢复）；③ 两个在飞 change 的**旧名残留=0** 且 `openspec validate` 通过（`declare` 的"归档会被拒"消除）。

**预期红（按名记录，不计入本 change 失败）**：`check_skill_copy_sync.py` —— 两个互不相同的成因：
1. **未解 merge 冲突**（`and-machine-manage/SKILL.md`，先存）；
2. **本 change 改了源侧但未跑 `and update`** —— `.opencode/` 副本的再生按 `design.md` 非目标归 `and update`。

报告落 `dev-notes/test-reports/align-machine-refs-to-skill-rename/{unit,integration,e2e}-report.md`。

**最后更新**：2026-10-18 ｜ **版本**：1.0
