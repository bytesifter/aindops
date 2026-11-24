# 验证报告 reclaim-chain-closure

- 时间：2026-11-24 17:58:00
- 分支：feature/reclaim-chain-closure
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10
- 代码指纹：c512be354ae3（工作树 `9c8a887a`）

## 要点（先看这里）

- 本轮验证：单层（unit）全绿，门禁 `allowed=true`，无阻塞；证据在代码变更后**重取**一轮（指纹 `c512be354ae3`）。
- 证据：unit 两单位（andops 687 例 / cli）各 `summary.json` status=pass；systest / e2e 按计划表态豁免；`checks/shell-syntax.json` pass；`lifecycle_instance=ok`（本迭代 C 实例已交付）。
- 评估器：`and-feature-assess` 判 `allow`；8 条 findings 全为 `machine_pinning` advisory（其中 1 条 dated）。
- 需要你处理 / 异常：4 条实施发现见文末（2 条门禁面缺陷、1 条引擎正则、2 条运维坑）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 6 条 change `openspec list` 全 `✓ Complete`、tasks 0 未勾 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok；C 实例=ok | 引擎 `docs_triad` + `lifecycle_instance`（`--iteration 2026.11.24-reclaim-chain-closure`） |
| 形态声明 / 复核结果 | 未声明 | 引擎 `pure_doc`：`declared=null` / `review=not_declared` / `violations=[]` |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored 12（`2d50a9e5`）+ 4（`e6a318e6`） |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 解析时间 2026-11-24 17:2x |
| 机器名硬编码自查 | 命中 8 条（1 条 dated） | `machine_pinning.items`；advisory 非阻断，合规判定交 `and-feature-assess`（`AGENTS-deploy.md` §九） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 6 条 change 全部提交；含 `26d6105e`（C 实例门禁）、`e6a318e6`（镜像）、`9c8a887a`（证据重取） |
| 2. 同步主干 | 执行 | `git merge --no-ff master`（`12c595a1`）；`origin/master...HEAD` 现为 0/17（主干未再前进，无需二次同步） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 0 条带 `<file>:<lines>` CRITICAL；明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/reclaim-chain-closure` 已建并多次推送，末态同步（0/0） |
| 6. 检出 | 执行 | 目标机 101 worktree 由 `12c595a1` 对齐到 `e6a318e6`（`fetch` + `reset --hard origin/<branch>`；`fetch br:br` 被 git 拒后改道）；`check --json` overall=pass |
| 7. 单元测试 | 执行 | unit/andops **687 例 pass**、unit/cli pass（重取句柄 `*-c512be35`） |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功；`up` 幂等建 ns `andops-feature-reclaim-chain-closure` |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 systest/e2e = not_needed（理由见 `test-plan.md` 表态段） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}`（指纹 c512be35）+ `latest/checks/shell-syntax.json` + `runs/` 批次回传入库 |
| 11. 提交并推送 | 执行 | 本报告 + 证据提交（`9c8a887a` 及本次收尾提交）并推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 门禁执行（前置） | 未传 `--iteration` 时 `plan_text_of` 取空 → 误报「无表态段」且三层全算 needed | `worktree_merge_check.py:785` 与 `:1836` 调用面不一致；显式传迭代后正确，记因 |
| 前置门禁 第 9 门（仓级 C 表） | 仓级检查器 rc=1（17 处），全部来自存量 `2026.11.22-docs-restructure/lifecycle.json`（F-159 在册） | 存量数据不归本轮修改；本轮实例 0 红；按 F-159 留待 master 侧裁决 |
| 目标机树对齐 | `git fetch origin br:br` 被拒（分支已 checkout 于工作树） | `safety-redlines.md` §二 目标机 git 归 skill；改 `fetch origin` + `reset --hard origin/<branch>`（无在跑 Job 时执行） |
| 单元证据重取 | `wait --job` 对**已收证**的旧句柄挂起（本轮实测 900s 超时） | 记因继续：改用 `kubectl delete job` 清陈旧句柄 + `kubectl wait --for=condition=complete --timeout` 有界轮询 → `test --collect` |
| 目标机 stash 行 | `fetch_target_stashes` 的 `base_branch` 正则仍 `On (\S+):`，本地已改 `(?:WIP )?on` | 未触及本批验收；记实施发现（不阻断） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.24-reclaim-chain-closure | 全覆盖：R-1..R-5 对应 D1..D5；R-1/R-2/R-3/R-5 由 unit 用例覆盖，R-4 由 unit + 目标机实跑覆盖；C 实例门禁不改变测试层义务 | 对齐 | 每 R 至少一条可观察判据且均被执行（判据摘要 = `test-reports/` 实测值） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.24-reclaim-chain-closure | code | 不适用 | 不适用（无 audit 面） | 页脚 `**内容面**：code`（`closeout-orchestration.md` §三） |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 新 | F | 门禁 CLI 不传 `--iteration` 时 `plan_text_of` 返回空串，与 `docs_triad`（按 binding 迭代）结论不一致，误报「无表态段」并把三层全算 needed | 拟立 `fix-gate-plan-text-iteration-fallback` |
| 新 | F | 准出第 9 门 C 表闭集检查面为全仓而非本轮：判据句写「迭代 lifecycle.json」、命令传仓库根，存量红（F-159）每轮阻断或需人工解释 | 拟立 `scope-lifecycle-gate-to-iteration`（与 F-159 同批裁决；本轮另立 `lifecycle_instance` 门禁已把**本轮**缺件纳入 fail-closed） |
| 新 | F | 目标机 stash 行 `base_branch` 正则未与本地同口径（`worktree_inventory.py:917`） | 随 `scan-target-stash-inventory` 后续轮修，或单立 `align-stash-base-branch-regex` |
| 新 | F | `wait --job` 对**已收证/已删句柄**会长时间挂起（本轮实测 900s 超时），无快速失败路径 | 拟立 `fail-fast-wait-missing-job`（判据：句柄不存在/已收证 → 立即 rc≠0 并给 `collect` 提示） |
| 新 | F | 目标机 `fetch origin br:br` 在分支被 checkout 时被拒，需 `fetch origin` + `reset --hard` 绕行；该绕行为无标准条目 | 建议并入 F-87（目标机 git 序列）或 `integration-standards` §五.1 补「工作树对齐」步骤 |
| F-161 | F | 迭代无 `lifecycle.json`（qualify 未产 C 实例） | **本 change 已修**：`lifecycle_instance` 门禁 + SKILL 义务 + 第 12 门 + 本轮实例（`create-lifecycle-json-at-qualify`） |
| F-141 / F-87 | F | `unmerged` 归因与未合并单元授权两条回归路径本轮无现场对象可测（0 候选） | 更新既有行（记「本轮未触发」） |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | —（`terminal_elapsed` 未产出） | — | — | 入口未回填该字段，按可选字段记「—」 |
| systest | — | — | — | 本轮豁免 |
| static | — | — | — | — |
| e2e | — | — | — | 本轮豁免 |

## 图例（optional）

- 短把手：<迭代> = `dev-notes/feature/2026.11.24-reclaim-chain-closure/`；<change> = 该分支携带的 6 条 change。

**最后更新**：2026-11-24
**版本**：0.2.0
