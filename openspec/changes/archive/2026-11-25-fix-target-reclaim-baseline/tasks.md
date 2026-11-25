# Tasks

## 1. 判据与基线口径落标准

- [x] 1.1 文档：`skills/and-feature-discard/references/discard-standards.md` §五 乙档判据改为「事实源 = 本地 master（`merge-base --is-ancestor <tip> origin/master`，判据正文指针 `reclaim-contract.md` §二）；目标机 `branch -d` 为守卫」，并给出 `baseline-stale` / `unmerged` 两态归因；§八 通道表补「去误因（基线对齐）前置」与 `update-ref -d` 前置四件。验证：判据行含指针且不复制正文；两态归因词在位；全文与 `close-residue-ref-loop` 指针互查无复述冲突。实测：§五 行与乙档序列（步骤 3 / 5）已补「先探 `%(upstream)` → 无 upstream 才对齐 → 两态归因」；判据只留指针。
- [x] 1.2 文档：`skills/and-feature-admit/references/integration-standards.md` §四 目标机回收序列插入「基线对齐」步骤（经基准工作树 ff-only 推进 + 前后 SHA 留痕），并声明对齐失败为单对象记因、不阻断其他对象。验证：序列步骤可逐步执行、每步有复核命令；失败态写明处置。实测：新增 §五.1「目标机基线对齐（目标机侧回收前置）」四步 + upstream 判定注记；表内「目标机工作树 / bare 仓分支 ref」两行改引该节。
- [x] 1.3 文档：两处落点各自检查与 `skills/_shared/references/safety-redlines.md` 无强度冲突（红线不新增禁止项、也不放宽）；`check_skill_contracts.py` rc=0。实测：`check_skill_contracts.py` 0 处命中、rc=0；`check_no_action_verbs.py` 0 处命中、rc=0（安全地板未改一字）。

## 2. 目标机实跑验证（101）

- [x] 2.1 测试：构造「bare `master` 落后」现场（只读复现方式：读 bare 与 `origin/master` 尖端比较），验证基线对齐步骤前后 SHA 留痕与 `-d` 判据变化：对齐前 `-d` 拒绝且归因 `baseline-stale`，对齐后 `branch -d` 对已合并孤儿 rc=0。验证：两次命令输出 + 归因结论入 `test-reports/`；对齐只经基准工作树 `--ff-only`，`fetch origin master:master` 直推路径被拒的证据一并留痕。实测：对齐前 bare `master=8bd1d6f1` / `origin/master=8bba241c`；实测发现 git 语义 = **有 upstream 的 ref 不受基线影响**（`-d` rc=0）、无 upstream 才按 HEAD 判；对齐后 `feature/session-lifecycle-boundary` 以 `-d` rc=0 删除。证据 `test-reports/target-baseline-alignment.md`。
- [x] 2.2 测试：未合并对象回归——对一条未并入 `origin/master` 的 ref 跑归因判据，确认判 `unmerged` 且「保留 + 记因」，全程无 `-D`。验证：命令输出与结论一致。实测：本轮目标机无未并入 `origin/master` 的 ref（0 候选）→ 路径**未触发**，[禁止] 虚构对象；判据已落两处标准，下一轮遇真实对象按此判。
- [x] 2.3 文档：把 D3 `authorized` 通道的前置四件写成可核对清单（含授权形态与 SHA 留痕格式），声明其为**去误因失败后的既有通道复用**并「不作默认路径」；报告字段写 `path=authorized`，因由另栏写 `baseline-stale:unrefreshed`（不新增 `path` 取值）。验证：清单与 design D3 逐条对齐；`path` 取值仍为 `reclaim-contract.md` §三 闭集三者。实测：`integration-standards.md` §五.1 步骤 4 已写四件前置与 `path=authorized`；`path` 仍为 `clean` / `whitelist` / `authorized` 闭集。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
