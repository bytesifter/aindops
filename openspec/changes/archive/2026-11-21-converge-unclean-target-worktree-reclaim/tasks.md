# Tasks：不受控载体回收演练与关闭依据取得

## 1. 演练准备（只读）

- [x] 1.1 取最新治理报告 `dev-notes/governance/20261120-181126/report.md` 与 `dev-notes/governance/20261120-092713/report.md` 的稳定小节，形成对象清单（本地 2 棵树 / 目标机 3 棵树 / 目标机 3 条孤儿 ref）；验证 清单逐条带 path + 尖端 SHA
- [x] 1.2 逐条复验实时状态：`merge-base --is-ancestor <尖端> master`、未跟踪 / 忽略件可还原判定（两档证据标签）；验证 漂移即摘出并记因
- [x] 1.3 只读预演：本地 `git worktree list`、目标机 `git worktree list`、`git branch --merged`（bare 仓）；验证 与报告清单逐条一致

## 2. 乙档批量执行（可还原对象）

- [x] 2.1 展示批量清单（对象 / 类型 / 尖端 SHA / 可还原判据）+ 一次授权请求；验证 授权记录（对象数 / 理由 / 时间）入报告
- [x] 2.2 执行乙档删除（本地 / 目标机树 / bare ref），逐条复验对象消失；验证 四态账 `已回收` / `已不存在` 计数与清单一致
- [x] 2.3 目标机不可达时记「未观测（原因）」且不阻断本地段；验证 报告写明观测结论

## 3. 甲档逐对象执行（不可还原对象）

- [x] 3.1 对 `temp/` 不可还原的两棵树逐对象授权，展示丢失清单（未入 master 提交 / 未跟踪文件 / 远端 ref）；验证 授权与丢失清单逐条入报告
- [x] 3.2 执行后复验 9.2 判据①：本地 `git worktree list` 只剩当前会话树 + master；验证 命令输出与判据对齐
- [x] 3.3 复验 9.2 判据②：目标机只剩 master + 通道 3 授权保留集；验证 或记 `not_observed` 并写原因

## 4. 收口与关闭依据

- [x] 4.1 落演练报告（四态账 + 逐条 `path` / `proof` / 尖端 SHA + 判据核对结论）；验证 9.2 判据③ 满足
- [x] 4.2 演练缺口与新发现写「实施发现 + 待登记清单」，不静默跳过；验证 清单非空或显式写「无」
- [x] 4.3 F-38 关闭依据登记：报告路径 + 实测对象数 + 日期，交 `and-feature-admit` 归档后关闭；验证 索引行文字齐备

## Workflow follow-up

- 台账更正：关闭时把 F-38 行「20 棵存量」依据更新为实测对象数 4（2 本地树 + 2 target ref）+ 本迭代 `drill-reclaim.md`（master 侧执行，本树不写台账）。

## 执行记录（apply 轮 2026-11-20）

对象清单（以当日实测为准，报告清单已部分过时）：

| 对象 | 类型 | 尖端 SHA | 判定 | 处置结果 |
|---|---|---|---|---|
| `.agents/worktrees/align-release-version-line` | 本地 worktree（已合并） | `da13e180` | 白名单缓存 10 件（`__pycache__`）+ `temp/` 1 件不可还原 → 甲档 | 已回收（通道 2 清缓存 → 通道 3 授权强制移除，`path=authorized`）；本地分支 `-d` 已删 |
| `.agents/worktrees/batch-dispatch-and-ledger-close` | 本地 worktree（已合并） | `66a3fd67` | 白名单缓存 73 件（`__pycache__` / `.pytest_cache`）+ `temp/` 17 件（15 件不可还原）→ 甲档 | 同上（`path=authorized`）；本地分支 `-d` 已删 |
| 目标机 `/root/.andops/worktrees/andops/feature/converge-dev-notes-strata` 等 3 棵 detached 树 | target-worktree | — | — | 已不存在（`git worktree list` 只剩 bare + master） |
| 目标机 bare ref `feature/align-release-version-line` | target-ref（已合并于本地 master） | `da13e180` | 乙档 | 已回收（`path=authorized`，`-D`；附「尖端为本地 master 祖先」证据） |
| 目标机 bare ref `feature/batch-dispatch-and-ledger-close` | target-ref | `abba75ef` | 乙档 | 已回收（同上） |
| 目标机 bare ref `feature/recycle-chain-convergence` / `feature/retire-skill-type-doctrine` | target-ref | — | — | 已不存在（报告清单过时） |

**实施发现（本轮新增，须登记）**：目标机 bare 仓 `master` 落后本地 master（`39ca3af5` vs `ddb98d95`），使乙档判据「对目标 master 的 `merge-base --is-ancestor`」对两条本已并入的 ref 判未合并并拒绝 `branch -d`（`-D` 需强制删除授权）。两处口径需裁决：① 回收前刷新目标机基线；② 或把乙档判据改为「对本地 master 已合并」+ 目标 ref 尖端 SHA 留痕。本轮经人二次授权用 `-D` 删除并记 `path=authorized`；缺口保留为实施发现。

**判据核对**：① 无已合并残留 → 满足（本地 4 棵树均为在途会话树，非残留）；② 满足（目标机 refs 仅剩 `master`，worktree 仅 bare + master）；③ 满足（演练记录落 `dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/drill-reclaim.md`，第二节含逐条 `path` / `proof` / 四态）。
