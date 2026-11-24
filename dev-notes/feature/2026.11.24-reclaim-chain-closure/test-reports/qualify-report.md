# 验证报告 reclaim-chain-closure

- 时间：2026-11-24 15:35:00
- 分支：feature/reclaim-chain-closure
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.10
- 代码指纹：e5a1c94b1b7c65c1342aa0c2b7208bd12b5c56ddcd92911aec80c451f84c87aa

## 要点（先看这里）

- 本轮验证：单层（unit）全绿，门禁 `allowed=true`，无阻塞。
- 证据：unit 两层单位（andops 683 / cli）各 `summary.json` status=pass；systest / e2e 按计划表态豁免；`checks/shell-syntax.json` pass。
- 评估器：`and-feature-assess` 判 `allow`，5 条 findings 全为 `machine_pinning` advisory（条目≠违规，判定交 assess）。
- 需要你处理 / 异常：两条门禁面缺陷与人判项见「实施发现」；本迭代缺 C 表实例文件（F-161 在册）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 5 条 change `openspec list` 全 `✓ Complete`、tasks 0 未勾（`openspec list` 2026-11-24 15:1x） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值（`worktree_merge_check.py --iteration 2026.11.24-reclaim-chain-closure`） |
| 形态声明 / 复核结果 | 未声明 | 引擎 `pure_doc`：`declared=null` / `review=not_declared` / `violations=[]` |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` → `.dsh/skills` mirrored 12，已提交 `2d50a9e5` |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 解析时间 2026-11-24 15:2x（`machines/active` = 101） |
| 机器名硬编码自查 | 命中 5 条（0 条 dated） | `machine_pinning.items` 逐条来自 5 change 的 tasks 实测行；advisory 非阻断，合规判定交 `and-feature-assess`（`AGENTS-deploy.md` §九） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 全部改动已提交（`9f8c0578` 三件套表态 → `2d50a9e5` 镜像 → `12c595a1` 主干同步） |
| 2. 同步主干 | 执行 | `git merge --no-ff master`：仅台账三文件变更，无冲突 |
| 3. 冲突解决 | 不适用 | 无冲突（merge 自动完成） |
| 4. 一致性核对 | 执行 | 0 条带 `<file>:<lines>` 的 CRITICAL；明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/reclaim-chain-closure` 已建（`git push -u`） |
| 6. 检出 | 执行 | 目标机 101 `worktree add` @ `12c595a1`（`/root/.andops/worktrees/andops/feature/reclaim-chain-closure`）；`check --json` overall=pass |
| 7. 单元测试 | 执行 | unit/andops 683 例 pass；unit/cli pass（`test --async` → `wait` → `test --collect`） |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功；`up` 幂等建 ns `andops-feature-reclaim-chain-closure` |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 systest/e2e = not_needed（理由见 `test-plan.md` 表态段） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}` + `latest/checks/shell-syntax.json` + `runs/` 三批回传入库 |
| 11. 提交并推送 | 执行 | 本报告 + 证据随分支提交推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 门禁执行（前置） | 未传 `--iteration` 时 `plan_text_of` 取空 → 误报「无表态段」且三层全算 needed；显式传迭代后 `per_layer` 正确 | `worktree_merge_check.py:785`（`if not iteration: return ""`）与 `:1836` 调用面不一致；记因继续 |
| 前置门禁 第 9 门（C 表闭集） | 仓级检查器 rc=1（17 处），全部来自存量 `2026.11.22-docs-restructure/lifecycle.json`（F-159 在册） | 存量数据不归本轮修改；按 F-159 处置留待 master 侧裁决，本轮记因 |
| 前置门禁 第 9 门（C 表实例） | 本迭代无 `lifecycle.json`（F-161 在册），检查器「无实例文件=通过」故未阻断 | `lifecycle-object-contract.md` §四 创建义务未落准出链；F-161 待修 |
| 目标机校验 | `fetch_target_stashes` 的 `base_branch` 正则仍 `On (\S+):`，本地已改 `(?:WIP )?on` | 未触及本批验收；记实施发现（不阻断） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.24-reclaim-chain-closure | 全覆盖：R-1..R-5 逐条对应 D1..D5；R-1/R-2/R-3 由 unit 用例覆盖，R-4/R-5 由 unit + 目标机实跑证据覆盖 | 对齐 | 每 R 至少一条可观察判据且均被执行（`requirements.md` 判据摘要 = `test-reports/` 实测值） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.24-reclaim-chain-closure | code | 不适用 | 不适用（无 audit 面） | 页脚 `**内容面**：code`（`closeout-orchestration.md` §三） |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 新 | F | 门禁 CLI 不传 `--iteration` 时 `plan_text_of` 返回空串，与 `docs_triad`（按 binding 迭代）结论不一致，误报「无表态段」并把三层全算 needed | 拟立 `fix-gate-plan-text-iteration-fallback` |
| 新 | F | 准出第 9 门 C 表闭集检查面为全仓而非本轮：判据句写「迭代 lifecycle.json」、执行命令传仓库根，存量红（F-159）每轮阻断或需人工解释 | 拟立 `scope-lifecycle-gate-to-iteration`（与 F-159 / F-161 同批裁决） |
| 新 | F | 目标机 stash 行 `base_branch` 正则未与本地同口径（`worktree_inventory.py:917`） | 随 `scan-target-stash-inventory` 后续轮修，或单独 `align-stash-base-branch-regex` |
| F-161 | F | 本迭代未创建 `lifecycle.json`，准出链创建义务仍缺（既有行更新） | 更新既有行（本轮实证：qualify 未创建 C 表实例） |
| F-141 / F-87 | F | `unmerged` 归因与未合并单元授权两条回归路径本轮无现场对象可测（0 候选） | 更新既有行（记「本轮未触发」） |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | — |
| systest | — | — | — | 本轮豁免 |
| static | — | — | — | — |
| e2e | — | — | — | 本轮豁免 |

## 图例（optional）

- 短把手：<迭代> = `dev-notes/feature/2026.11.24-reclaim-chain-closure/`；<change> = 该分支携带的 5 条 change。

**最后更新**：2026-11-24
**版本**：0.1.0
