# Tasks

> 交付物：把"完成度 / 处置"判定从**一元硬拦**改为**复合判定 + 人判**。设计见 `design.md`。本 change `skip_specs: true`（只改 skill `references/`、共享引擎与契约，不动 spec 正文）。
> `.opencode/skills/` 是 `skills/` 的提交副本，各组的增删改需同步镜像。

## 1. 门禁改"列 + 人判"

- [x] 1.1 改 `skills/_shared/worktree_merge_check.py`：任务完成度**只报数**（保留 `task_completeness` 字段），不再据此直接置 `allowed=false`；`--completeness-only` 行为不变。验证：更新/新增 `skills/_shared/tests/test_worktree_merge_check.py`，断言"任务未完成不使 `allowed=false`"，`python -m pytest skills/_shared/tests/ -q` 通过
- [x] 1.2 改 `skills/and-verify/SKILL.md` + `references/`：前置门禁由"未完成即停"改为"**列出未完成任务 + 交人判 + 结论留痕**"（apply 没做完=停 / archive 阶段=放行）。验证：文档不再含"未完成即硬停"措辞，且含"人判 + 留痕（写入验证报告）"要求
- [x] 1.3 改 `skills/and-integrate/SKILL.md` + `references/`：归档门控由"in-progress 禁归档"改为"列出未完成 + 人判 + 留痕"；并声明**归档组任务 = `openspec archive` 通过即达成**。验证：文档含上述两条，无"未完成即禁归档"硬措辞
- [x] 1.4 同步 1.2/1.3 的 `.opencode/skills/` 镜像。验证：与 `skills/` 源逐字一致

## 2. 治理处置复合化

- [x] 2.1 改 `skills/_shared/worktree_classify.py`：对"已合并 master + 工作区干净 + change in-progress"并入会话维度——会话活跃 → `keep`；会话闲置（`> session_idle_days`）/ 无会话 → `recycle`（删沙箱+会话，**保留分支**）。验证：`skills/_shared/tests/test_worktree_classify.py` 增两条样例（in-progress+已合并+闲置→`recycle`；+活跃→`keep`），`pytest` 通过
- [x] 2.2 改 `skills/_shared/references/classify-contract.md`：`recycle`/`keep` 处置表行与「判定顺序」加入该复合格。验证：契约含该判定（已合并+干净+in-progress+会话闲置→recycle）
- [x] 2.3 同步 `_shared` 目录镜像到 `.opencode/skills/_shared/`。验证：与 `skills/_shared/` 源逐字一致

## 3. 文档与整体回归

- [x] 3.1 改 `docs/ops-skills-manual.md`：停止纪律/门禁相关措辞与更新后的标准一致（如涉及）。验证：手册表述与 `and-verify`/`and-integrate`/治理标准无矛盾
- [x] 3.2 整体回归：`python -m pytest skills/_shared/tests/ -q` 全绿；全仓 grep 无"未完成即硬停 / in-progress 禁归档"旧口径残留（历史报告/归档除外）；`skills/` 与 `.opencode/skills/` 逐字一致；`openspec validate compound-verdict-gates` 通过
