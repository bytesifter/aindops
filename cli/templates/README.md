# `cli/templates/` — 分发模板唯一根

本目录是**分发模板的唯一根**：模板渲染进用户项目、随 CLI 发版（`aind init` / `aind update`），受众是用户项目的开发者与其中的 AI。

- **双根口径**：skill 产物模板（AI 照抄 + 门禁机械读取）在 `skills/_shared/templates/`——两根受众与生命周期不同，[禁止] 合并；[禁止] 出现第三处模板实体（`norms/core/AGENTS-docs.md` §1.8「模板双根」）。
- **受众面声明行**：每份模板 [必须] 含受众面声明行（按各自注释形态，渲染产物无污染；`norms/core/AGENTS-writing.md` §11.1，`check_skill_contracts.py` I8 守护）。
