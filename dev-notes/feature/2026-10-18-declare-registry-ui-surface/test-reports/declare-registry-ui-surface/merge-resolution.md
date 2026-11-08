# 本轮准出记录（分支级）—— feature/declare-registry-ui-surface

> 依据 `skills/and-feature-qualify/references/verify-standards.md`（v1.6）§三。
> 档位（profile）：`delivery` ｜ **失败：0**

## 一、前置门禁判定与留痕（§二）

`_shared/worktree_branch_changes.py` 判定为 **`incomplete`**，阻断项 = `align-machine-image-reclaim-guard`（0/18，`source=worktree`）。

- **来历（证据）**：该 change 在 **master** 上（`git ls-tree master openspec/changes/` 含之），由本次「同步主干」的 merge 带入；其 master 侧为 **stale 快照**（仅规划产物、无实现），实际工作在另一工作树 `clever-planet`（分支 `feature/align-machine-image-reclaim-guard` 已推送、18/18、基点 = 当前 master）。
- **人判**：调用者明确判定「**忽略 `align-machine-image-reclaim-guard` 未完成**」→ 按 §二「判为与本轮无关 → 放行」处理。
- **旁证（判定依据可复核）**：完成固化后**本步重取**，携带集为 `verdict: complete` 且该 change **已不在列表** —— 其原先仅由「未提交 / 未跟踪」桶携带，固化后与 master 一致即不再算携带。

## 二、冲突解决结果（§四）

一次**已在进行中**的 `git merge master`，共 **11 个未合并路径**；经判定**全部为机械冲突**（一侧是 skill 改名、另一侧是新增内容，落在不同字段 / 不同行）→ 自动解决：

| 路径 | 解法 |
|---|---|
| `skills/and-machine-manage/SKILL.md` | 取 master 的 `name: and-machine-manage` + 我方 `version: 0.5.0` |
| `docs/architecture/README.md`（2 段） | master 的改名 + 我方的 registry UI / 制品准备缝 |
| `docs/ops-skills-manual.md`（2 段） | master 的新 skill 名 + 我方机器行补充；页脚取新（2026-10-18 / 1.10） |
| `norms/AGENTS-deploy.md` | master 的改名 + 我方的 registry UI |
| `skills/and-machine-manage/{scripts/provision/configure-registry-ui.sh, tests/registry-ui-surface.test.sh, tests/prepare-configure-contract.test.sh}` | 取我方内容（新增文件，git 无对应物可映射） |
| `.opencode/skills/and-machine-manage/**`（4 路径） | 按**源侧覆盖**（副本是派生物） |

- 残留冲突标记核查：**0**（11 个路径全清）。
- 提交：`96978ed Merge branch 'master' into feature/declare-registry-ui-surface`。

## 三、分支自洽（`.opencode/` 派生物再生）

源侧改动后 `.opencode/skills/and-machine-manage/**` 副本落后（`check_skill_copy_sync` **7 处不一致**）→ 经 `and update --yes` 再生 → **0 处不一致**（并确认 `prune：无已退役 and-* 项`）。

> **披露**：`align-machine-refs-to-skill-rename` 的设计把「副本再生」列为**非目标**（归 `and update`）；本次准出为使**分支自洽**执行了该再生，属超出该 change 任务清单的**分支级**动作。

## 四、change↔代码一致性核对（§三 步骤 4）

对携带集 3 个 change **逐个喂入**（名单为门禁口径**重取**）→ 见各 change 的 `consistency-report.md`：**可复核 CRITICAL 数：0**（未触发停下）。

## 五、环境层（§五）

`.opencode/andops.yaml` 声明 `env: "skip"` → 环境层记「**不适用（已声明 skip）**」：不部署、不跑环境层测试（unit 照跑）。

## 六、unit 层覆盖口径与一次并发失败（诚实说明）

本仓 `and-machine-manage/tests/` 共 **7** 个测试。本轮 unit 复跑覆盖其中 **6** 个（见各 change 的 `unit-report.md`「合并后复跑」节）：`floor`(13/13) · `image-name-align`(3/3) · `invariants`(11/11) · `provision-dag`(3/3) · `registry-ui-surface`(8/8) · `prepare-configure-contract`(6/6)。

**第 7 个 `observe-readonly`（真机只读性：对 `101` 连跑两次完整观测）本轮首跑 FAIL —— 已定性为共享目标机上的并发写者所致，非本分支内容：**

- **现象**：两次观测的对象集合不一致 —— 首次含 **15 个悬空镜像**（`"path":"sha256:…"`），第二次**全无**；测试判据「对象集合变化 ⇒ 疑有写动作」故 FAIL。
- **排他**：① 该测试**静态段 PASS**（`观测模块无变更动词`）；② 本分支**未触机**（无部署、无 runtime 写；`env: skip`）；③ 本分支未改 `observe.sh` / `floor.lib.sh`。
- **定性依据（只读复核）**：101 上悬空镜像数现为 **0**（`15 → 0` 且保持）；另一会话的 change `align-machine-image-reclaim-guard` 的任务 6.2 恰为「悬空镜像经 `act --mech runtime --op rmi --target sha256:… --intent orphan --yes` **放行并回收成功**（回收前后 `observe` 计数下降）」——与 `15 → 0` 完全吻合；该 change 的 proposal 亦记「观测面把 **14 个**悬空镜像列为机器域可回收候选」。
- **处置**：按 §七「某层测试失败 → 报告记录」**记账 + 继续**（不判目标塌）。
- **复跑结果（补记）**：**PASS** —— `PASS 静态：观测模块无变更动词` ＋ `PASS 行为：两次观测对象集合一致（无状态改变）`。**复跑转绿本身即对定性的反证**：并发写者收工后，只读性断言恢复成立。
- **unit 层终态**：**7/7 PASS**（1 次因共享目标机并发写者导致的失败已如实记账）。

**最后更新**：2026-10-18 ｜ **版本**：1.3
