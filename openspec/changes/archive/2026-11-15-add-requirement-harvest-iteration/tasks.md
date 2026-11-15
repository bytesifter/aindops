# Tasks

## 1. 迭代四件套

- [x] 1.1 新建 `dev-notes/feature/2026.11.15-add-requirement-harvest/README.md`：标题「迭代：add-requirement-harvest」；四行 `**批次**` / `**change 清单**` / `**内容面**` / `**分支**`；`change 清单` 同时含 `add-requirement-harvest` 与 `add-requirement-harvest-iteration`；内容面 `norm`；分支 `feature/add-requirement-harvest`；结尾最后更新 / 版本；验证：文件存在，四行齐全，两个 change 名都在
- [x] 1.2 新建 `requirements.md`：R-1 新 skill（第 17 个 / 单 mode `harvest` / capability / 知识 / `observe→assess` / 无终态 / 无门 / report）；R-2 五轮为推荐方法、义务为输出/证据/只读；R-3 报告落点与不写 docs/台账；R-4 mode-matrix 加行、不改 `AGENTS-skill` 计数/清单；R-5 D-06 只记录、master 侧登记；验证：5 条编号齐全，每条含验收
- [x] 1.3 新建 `design.md`：skill = 包 / mode = 类型单位（W7 口径）；`harvest` capability；五轮 method 不是 flow；报告 reference 不新增类型；只读与台账交接；W7 checker 只运行不编辑；D-06 边界；验证：文件含 capability / method / 只读 / W7 / D-06
- [x] 1.4 新建 `test-plan.md`：`test-stances` 三段（unit `not_needed`、systest `not_needed`、e2e `not_needed`，各带 reason）；静态通过标准（`check_skill_contracts` / `check_docs` / `check_norms` / `check_contracts` + 五轮样例）；验证：`test-stances` 可解析，三条 reason 非空，静态标准齐全

## 2. W6 迭代引用

- [x] 2.1 改 `openspec/changes/add-requirement-harvest/tasks.md` 第 44 行：旧 `2026.11.14-closeout-refactor/` → `2026.11.15-add-requirement-harvest/`；不再写「与 W1-W5 同迭代」；验证：W6 tasks 不再含 `2026.11.14-closeout-refactor`，含新迭代路径
- [x] 2.2 确认本 change 不改 W6 的 proposal / design / 其他 tasks；A+B+C+D 由 W6 的 update-change 另行处理；验证：`git diff --no-index` / diff 仅含 W6 tasks 第 44 行与本迭代文件

## 3. 集成与收口

- [x] 3.1 跑 `openspec validate add-requirement-harvest-iteration`：通过；验证：rc=0
- [x] 3.2 跑 `openspec validate add-requirement-harvest`：通过（W6 仍 0/20，迭代引用已改）；验证：rc=0
- [x] 3.3 只读核对：本 change 未新增代码 / 未改 docs / 未写台账；验证：`git status` 只含迭代目录与 W6 tasks 修改

## Workflow follow-up

- 本 change 应用后再处理 W6 的 A+B+C+D（`/openspec-update-change add-requirement-harvest`）。
- W6 的 D-06 台账登记仍在 master 侧，不在本迭代。
- 归档前 `openspec validate` 通过；`skip_specs: true`，不创建 specs。
