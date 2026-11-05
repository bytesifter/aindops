# 任务 2.3 运行留档：存量在途 change 只读门禁

- 日期：2026-11-05
- 命令：`python skills/_shared/worktree_merge_check.py --dir . --change <name>`（对当前 worktree 全部 3 个在途 change 只读执行）
- 结果：三者 `allowed: false`，`docs_triad` 三项（requirements / proposals / test-plans）全 `missing`、`cross_refs: ok`，各产生 3 条三方案阻断 reason（含补课落点提示，指向 `AGENTS-docs.md` §1.8）。
- 判读：与预期一致——三方案义务随本 change 向前生效，在途存量按 D3 fail-closed 被拦，补齐三方案后重跑即过；无误拦（reasons 中三方案条目与其他判定条目可区分）。
- 原始输出：本目录 `<change 名>.json`（引擎完整 JSON）。
