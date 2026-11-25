# `_shared/templates/` — skill 产物模板唯一根

本目录是 **skill 产物模板的唯一根**：AI 照抄生成实例 + 门禁机械读取（`worktree_merge_check.py` 的 `docs_triad` 按骨架判定），随 skill 契约演进。

- **受众面声明行**：每份模板 [必须] 在 fence 外声明三面落点（`norms/core/AGENTS-writing.md` §11.1；`check_skill_contracts.py` I8 守护）。
- **双根口径**：分发模板（渲染进用户项目、随 CLI 发版）在 `cli/templates/`——两根受众与生命周期不同，[禁止] 合并；[禁止] 出现第三处模板实体（`norms/core/AGENTS-docs.md` §1.8「模板双根」）。
- **dev-notes/ 三件套是执行引擎旁信任锚**（`dev_notes_layout.py` 的 `TEMPLATE_DIR` 按模块旁路径读取），[禁止] 移动。
