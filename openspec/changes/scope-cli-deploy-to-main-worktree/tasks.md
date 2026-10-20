# Tasks

## 1. 目标侧准入判定

- [ ] 1.1 在 `and init` / `and update` 的单项目路径加入 linked worktree 拒绝（复用 `detectLinkedWorktree`，退出非 0 + 提示"在主工作树更新"），验证：`cli/test/cli.test.mjs` 新增用例断言两种命令均退出非 0，且目录快照零变化
- [ ] 1.2 在 `and update --all` 的计划阶段默认跳过 linked worktree（不进入写入集合，给出原因），验证：新增 dry-run 用例断言该路径无 write 动作且带跳过原因
- [ ] 1.3 实现 `--include-worktrees` 分支使 worktree 回到常规部署计划，验证：同一夹具在带该参数时出现写入动作且不报错

## 2. 参数面与 usage

- [ ] 2.1 在 `cli/src/args.ts` 用 `--include-worktrees` 替换 `--skip-worktrees`：新参数仅可与 `--all` 连用；旧参数出现即报错说明已退役，验证：`cli/test/args.test.mjs` 覆盖"新参数无 --all 报错""旧参数退役报错""合法组合可用"
- [ ] 2.2 同步更新 `usage()` 文案（命令语法、参数说明、linked worktree 语义），验证：`args.test.mjs` 对 usage 文本的断言通过

## 3. 登记表 worktree 项迁移

- [ ] 3.1 `--all` 计划阶段把 linked worktree 登记项列入待清理清单（与 `missing` / `not-installed` 同组），确认后从 `installs.json` 移除，验证：`cli/test/installs.test.mjs` 断言迁移后登记表不含该路径且 `and list` 不再列出
- [ ] 3.2 传 `--include-worktrees` 时不迁移登记项，验证：用例断言登记表项仍在
- [ ] 3.3 迁移幂等：连续两次 `--all` 不产生新增/重复清理项，验证：用例连续执行两次后登记表规模稳定

## 4. 批量状态、JSON 输出与退出码

- [ ] 4.1 计划与结果输出显式包含 worktree 跳过项与迁移计数（`--json` 与人类可读两种形态），验证：`cli.test.mjs` 断言 JSON 字段与文本摘要均含跳过原因与计数
- [ ] 4.2 `--strict` 下 worktree 迁移不计为失败，验证：用例断言退出码 0
- [ ] 4.3 `--dry-run` 零写入：迁移与跳过均只出现在计划中，验证：用例对比运行前后登记表与目标目录快照一致

## 5. 文档

- [ ] 5.1 更新 `cli/README.md`：命令语法、`--include-worktrees` 语义、`--skip-worktrees` 退役说明与 **BREAKING** 标注，验证：按文档中的命令实际执行一遍（`--dry-run`）输出与描述一致
- [ ] 5.2 更新 `docs/ops-skills-manual.md` 中 worktree / 批量更新相关条目，验证：`git grep -n "skip-worktrees" -- cli/README.md docs/ops-skills-manual.md` 仅剩"已退役"说明

## 6. 集成验证

- [ ] 6.1 运行 `cd cli && npm test`（`tsc` 构建 + `node --test`），验证：全部用例通过、0 失败
- [ ] 6.2 在本机真实登记表上执行 `and update --all --dry-run --json`，验证：2 个 linked worktree 项出现在待迁移清单、其余项目计划不含 skills 写入 worktree
- [ ] 6.3 运行 `python skills/_shared/tests/check_norms.py .`，验证：errors=0 / warnings=0（本 change 不新增规范正文，应无变化）

## Workflow follow-up

- 按项目流程产出测试计划与分层测试证据（`dev-notes/test-plans/`、`dev-notes/test-reports/`），交 `/and-feature-qualify` 准出。
- 收口后按 `converge-closeout-terminals` 的新判据清理既有脏 worktree（`quiet-knight`），不在本 change 内执行。
- 归档本 change；若 `quiet-knight` 等对象仍引用本 change 的验证结论，归档前复核。
