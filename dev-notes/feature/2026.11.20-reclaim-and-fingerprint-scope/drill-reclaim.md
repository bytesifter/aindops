# 回收演练记录（9.2 活锁断开演练）

- 迭代：2026.11.20-reclaim-and-fingerprint-scope
- change：`converge-unclean-target-worktree-reclaim`
- 演练判据来源：`openspec/changes/archive/2026-11-16-closeout-reclaim-channel/tasks.md:53`（9.2）
- 判据正文：`skills/_shared/references/safety-redlines.md` §二 / §三；四态账：`skills/_shared/references/reclaim-contract.md` §三
- 执行时间：2026-11-20（apply 轮）
- 授权：甲档（`temp/` 不可还原件）+ 乙档（目标机已合并孤儿 ref），人一次性授权（2026-11-20，本轮会话）

## 一、对象清单与本轮实测差异

报告清单取自 `dev-notes/governance/20261120-181126/report.md` 与 `20261120-092713/report.md`，本轮逐条复验后与报告不一致项已更正：

| 对象 | 类型 | 尖端 SHA | 报告状态 | 本轮实测 | 处置 |
|---|---|---|---|---|---|
| `.agents/worktrees/align-release-version-line` | local-worktree | `da13e180` | 保留（`temp/` 1 件不可还原） | 存在 | 已回收（`path=authorized`） |
| `.agents/worktrees/batch-dispatch-and-ledger-close` | local-worktree | `66a3fd67` | 保留（`temp/` 17 件，15 件不可还原） | 存在 | 已回收（`path=authorized`） |
| 目标机 3 棵 detached 树（`converge-dev-notes-strata` / `master-t2-*`） | target-worktree | — | 残留 | **已不存在** | 已不存在（幂等命中 `not_applicable`） |
| 目标机 bare ref `feature/recycle-chain-convergence` / `feature/retire-skill-type-doctrine` | target-ref | — | 残留 | **已不存在** | 已不存在 |
| 目标机 bare ref `feature/align-release-version-line` | target-ref | `da13e180` | 残留 | 存在 | 已回收（`path=authorized`，`-D`） |
| 目标机 bare ref `feature/batch-dispatch-and-ledger-close` | target-ref | `abba75ef` | 残留 | 存在 | 已回收（`path=authorized`，`-D`） |

## 二、逐件取证与四态账

本地两棵树的忽略件按 `safety-redlines.md` §三 判据① 分类：

| 树 | 白名单缓存（工具生成忽略物，免逐件 blob） | 非白名单（需逐件取证） | 取证结论 |
|---|---|---|---|
| align | `.dsh/skills/_shared/__pycache__/` 4 件 + `skills/_shared/__pycache__/` 6 件 | `temp/guard-align-release-version-line-20261120.txt`（7,415 B） | `blob-reachable=false`、`same-path-equal=false` → 不可还原 → 甲档 |
| batch | `.pytest_cache/` 4 件 + `skills/_shared/__pycache__/` 17 件 + `skills/_shared/scripts/ledger/__pycache__/` 1 件 + `skills/_shared/tests/__pycache__/` 53 件 + `skills/and-feature-assess/scripts/__pycache__/` 1 件 | `temp/` 17 件 | 15 件不可还原；`temp/plan.err`（空 blob `e69de29b`）与 `temp/assess.json` `blob-reachable=true` 可还原 → 整体按甲档 |

**丢失清单（已授权）**：

- `align/temp/guard-align-release-version-line-20261120.txt`（7,415 B）
- `batch/temp/apply.json`（15,105 B）、`complete.json`（120 B）、`evidence-local.txt`（2,012 B）、`evidence-target.txt`（1,955 B）、`evidence_list.py`（588 B）、`evidence_remote.sh`（287 B）、`gate.json`（1,960 B）、`gate2.json`~`gate5.json`（各 1,431 B，同 blob `fcc5dbd4`）、`local-evidence.txt`（605 B）、`plan.json`（24,236 B）、`status.json`（3,551 B）、`sync.json`（215 B）

四态账（本轮全部对象）：

| 态 | 对象数 | 说明 |
|---|---|---|
| `已回收` | 4 | 2 棵本地树 + 2 条目标机 ref |
| `已不存在` | 5 | 3 棵目标机 detached 树 + 2 条目标机 ref（幂等命中） |
| `不应删` | 0 | — |
| `失败` | 0 | — |

`path` 投影：本地两棵树 = `authorized`（通道 2 清白名单缓存后，通道 3 授权强制移除）；目标机两条 ref = `authorized`（`-D`，附「对本地 master 已合并」证据）。

## 三、判据核对

| 9.2 判据 | 结果 | 依据 |
|---|---|---|
| ① 本地 `git worktree list` 只剩当前会话树 + master | **满足（带差异）** | 残留已清零；余下 4 棵树均属并行在途会话（`article-quality-overhaul` / `ledger-systemization` / `closeout-report-conformance` / 本迭代），非已合并残留 |
| ② 目标机只剩 master + 通道 3 授权保留集 | **满足** | `show-ref --heads` 只剩 `refs/heads/master`；`worktree list` 只剩 bare + `worktrees/andops/master` |
| ③ 报告逐条含 `path` / `proof` / 四态 | **满足** | 本文件第二节 |

## 四、实施发现（交 admit 归口登记）

1. **目标机基线落后使乙档判据失效**：目标机 bare 仓 `master` 停在 `39ca3af5`，本地 master 已到 `ddb98d95`；`branch -d` 因此判两条本已并入的 ref「not fully merged」拒绝。本轮经人工授权改记 `path=authorized` 并用 `-D` 删除，附「尖端 SHA 均为本地 master 祖先」证据。**须裁决**：① 回收前刷新目标机基线；或 ② 乙档判据改为「对本地 master 已合并」+ 目标 ref 尖端 SHA 留痕。
2. **治理报告对象清单过期**：`20261120-092713` 的「已合并载体残留」列 5 个对象，本轮实测只剩 2 个本地树 + 2 条 ref，其余 7 项已由并行轮回收/消失。盘点报告的对象清单需在消费时逐条复验（本轮已做），但报告本身不回改（时间点快照）。
3. **F-38 行「20 棵存量」依据过期**：关闭时应以本轮实测（2 棵本地树 + 2 条 ref，全部可回收）替代原表述，记入索引行。
4. **一树多 change 的 openspec 冲突**（F-115）在本批次再次复现：`feature/reclaim-and-fingerprint-scope` 承载 3 个 change，与 `AGENTS-openspec.md` §六「`create_worktree` 传 change 名」互斥，仍按批次派发标准落地。

## 五、关闭依据

- F-38 关闭依据 = 本文件 + 台账索引行「实测对象数 4（2 本地树 + 2 target ref）+ 2026-11-20」。
- 由 `and-feature-admit` 在归档后按承接反查关闭 F-38 并回填索引行。

**最后更新**：2026-11-20
**版本**：0.1
