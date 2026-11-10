# 三场景走查：deploy-target-local-git-supply

> 本报告是 change `deploy-target-local-git-supply` 的 §6.1 三场景走查：按 `norms/AGENTS-deploy.md` v2.0 重述收口 / 看管三件套各自调的目标机 git 动作与入口动词，确认每个 `seed` 的三对象（目标机工作树 / `ns` / 镜像 tag）均有「主 + 兜底」归属。

## 场景一：and-qualify（feature 侧准出）

- **git 动作**（skill 直驱目标机 git）：确保 base clone（缺则 `clone --bare`、否则 `fetch`）→ `git worktree add ~/.andops/worktrees/<project>/<seed> <分支>`。
- **入口动词**（入口在目标机本地、该 worktree 内执行）：ensure-ready（`check --json`，含凭据缺失 reason）→ `build` / `up`；测试经 `check` / `smoke`。
- **seed 三对象**：目标机工作树（skill 建）/ `ns`（入口派生）/ 镜像 tag（入口派生，绑 rev）。
- **归属**：供给侧 = skill（git）+ 入口（runtime）。

## 场景二：and-admit（master 侧准入收口）

- **git 动作**（skill）：合并 feature→master（本地）；**主回收**目标机工作树 `git worktree remove`；删本地工作树 / 分支；集成验证供给 `git worktree add ~/.andops/worktrees/<project>/master master`。
- **入口动词**：合并后 `recycle --env <活跃环境> --seed <分支>`（`ns` + 镜像 tag，幂等）；集成验证 `build` / `up` + 三层测试。
- **归属**：目标机工作树主回收 = skill；`ns` + 镜像 tag 主回收 = 入口。

## 场景三：and-tidy（master 侧环境看管）

- **git 动作**（skill）：`git worktree list` 求差得孤儿目标机工作树；**兜底** `git worktree remove`；本地工作树 / 分支审计 + 兜底。
- **入口动词**：兜底 `recycle --env <活跃环境> --seed <分支>`。
- **归属**：审计 + 兜底（次）；主回收仍在 `and-admit`。

## 结论

- 每个 `seed` 的三对象均具「主（生命终点 `and-admit` / 检出侧 skill）+ 兜底（`and-tidy`）」归属，无孤儿路径。
- 边界收敛到 `norms/AGENTS-deploy.md` v2.0 单一权威：**git 归 skill / runtime 归入口**；入口在目标机本地执行。
- 规范未点名具体 skill（消费方措辞通用化）。
- 检查器全绿：`check_norms` errors=0；`check_skill_copy_sync` / `check_no_action_verbs` / `check_declaration_keys` / `check_no_loose_defaults` 均 0 命中。
