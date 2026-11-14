# Tasks

> 文档影响分析（`./norms/AGENTS-docs.md` §三）：文档落点即任务 1.1（§九 格式条文），`docs/` 无涉及，豁免其余文档任务。上游引用完整性：上游为 `./norms/AGENTS-deploy.md` §九（机器指针唯一权威）与本仓 design 二选一决策（proposal「What Changes」），无更高层缺层。

## 1. 规范（§九 active 文件格式）

- [x] 1.1 在 `norms/AGENTS-deploy.md` §九 机器指针条目补文件格式定义（`#` 开头行为注释 [推荐]、其余 [必须] 唯一非空行即机器名、[禁止] 多非空行；空 / 全注释 / 多非空行为畸形）并更新文件尾「最后更新 / 版本」。验证：`python skills/_shared/tests/check_norms.py` 无新增违规（errors=0，与 stash 基线一致）；格式定义与 2.1 用例逐条对应。

## 2. 解析器（先测后码）

- [x] 2.1 先在 `skills/_shared/tests/test_worktree_merge_check.py` 编写 `_machine_pointer` 用例：① 「注释行 + 机器名」→ 解析出机器名且无 note；② 单行无注释（andops 现状）→ 行为不变；③ 空 / 全注释 / 多个非空行 → 报「机器指针畸形」note 且含格式修复指引。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -k machine_pointer`（实现前应红：2 failed / 3 passed，红灯已确认；夹具 `_write` 对空串不落盘，「空文件」形态改用仅空白串落盘覆盖，缺失形态由存量用例覆盖）。
- [x] 2.2 实现 `_machine_pointer` 过滤解析（忽略空行与 `#` 行后取唯一非空行，`utf-8-sig` 与返回值语义不变），使 2.1 用例全绿且存量用例无回归。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 全量 105 passed。

## 3. 现网回归

- [x] 3.1 双现场验证：以 myagent 检出（`.dsh/machines/active` = 3 行注释 + `115`）为夹具运行检查器，`machine_pointer` 为 `115` 且不再报「非单行」note（实测 notes 为空）；以本仓检出（单行 `101`）回归确认无变化（实测解析 `101`、无 note）。验证：两条运行输出已记入 `verification-machine-pointer.md`（暂存 change 工作台，qualify 收口时归位迭代 test-reports/）。

## Workflow follow-up

- 准出收口走 and-feature-qualify，master 准入合并归档走 and-feature-admit。
- 归档后 myagent 侧现存注释文件即合法，无需迁移（使用方确认即可）。
