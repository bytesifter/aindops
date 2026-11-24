# Tasks

## 1. 判据与基线口径落标准

- [ ] 1.1 文档：`skills/and-feature-discard/references/discard-standards.md` §五 乙档判据改为「事实源 = 本地 master（`merge-base --is-ancestor <tip> origin/master`）；目标机 `branch -d` 为守卫」，并给出 `baseline-stale` / `unmerged` 两态归因；§八 通道表补「基线对齐前置」与降级通道前置四件。验证：两节正文含两态归因词与四件前置；全文无对本 change 判据的复述冲突（与 `close-residue-ref-loop` 指针互查）。
- [ ] 1.2 文档：`skills/and-feature-admit/references/integration-standards.md` §四 目标机回收序列插入「基线对齐」步骤（经基准工作树 ff-only 推进 + 前后 SHA 留痕），并声明对齐失败为单对象记因、不阻断其他对象。验证：序列步骤可逐步执行、每步有复核命令；失败态写明处置。
- [ ] 1.3 文档：两处落点各自检查与 `skills/_shared/references/safety-redlines.md` 无强度冲突（红线不新增禁止项、也不放宽）；`check_skill_contracts.py` rc=0。

## 2. 目标机实跑验证（101）

- [ ] 2.1 测试：构造「bare `master` 落后」现场（只读复现方式：读 bare 与 `origin/master` 尖端比较），验证基线对齐步骤前后 SHA 留痕与 `-d` 判据变化：对齐前 `-d` 拒绝且归因 `baseline-stale`，对齐后 `branch -d` 对已合并孤儿 rc=0。验证：两次命令输出 + 归因结论入 `test-reports/`。
- [ ] 2.2 测试：未合并对象回归——对一条未并入 `origin/master` 的 ref 跑归因判据，确认判 `unmerged` 且「保留 + 记因」，全程无 `-D`。验证：命令输出与结论一致。
- [ ] 2.3 文档：把 D3 降级通道的前置四件写成可核对清单（含授权形态与 SHA 留痕格式），并声明「不作默认路径」。验证：清单与 design D3 逐条对齐。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
