# 迭代需求：deploy-target-local-git-supply

> 本迭代把「开发 / 测试机部署」从「入口自举 `provision` + git 级接口（消费方只传 `--env --seed`）+ 入口从执行机 ssh 驱动」改绑为「**git 归 skill / runtime 归入口**、**入口在目标机本地（迭代分支 worktree 内）执行**」的模型，并据此给 `norms/AGENTS-deploy.md` 瘦身、重写三件套（`and-qualify` / `and-admit` / `and-tidy`）的部署与回收口径。
> 本文件是**迭代层需求文档（权威）**；openspec change `deploy-target-local-git-supply` 的 proposal / design 引用本文档（见 `norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。
> 最后更新：2026-10-08

## 一、概念对齐

- **git 归 skill / runtime 归入口**：目标机写操作按**操作类型**分属两侧（跨机），取代旧的「本地域（skill）/ 目标域（入口）」机器轴。git = base clone / `fetch` / worktree 建删；runtime = 构建 / 部署 / 升级 / ns / 镜像 / 就绪 / 冒烟 / 回收。
- **入口本地执行**：入口 = **迭代分支 worktree** 内的 `deploy/deploy.sh`，在**目标机本地**运行，由执行机经 ssh 驱动；入口以自身工作目录定位源码。
- **seed 三派生对象**：**目标机工作树**（skill 建删）+ **命名空间 `ns`** + **镜像 tag**（入口派生），同生共死。
- 术语限定：**本地工作树** = 会话工作树（消费方侧）；**目标机工作树** = 目标机上按 seed 检出的 git worktree。

## 二、目标形态（权威）

一次 feature 部署（`and-qualify`）：

```
固化 -> merge master -> 冲突解决 -> 推送分支
  -> ensure-ready（探 check --json，含凭据缺失 reason）
  -> skill 直驱目标机 git：确保 base clone（缺则 clone --bare、否则 fetch）
     -> git worktree add ~/.andops/worktrees/<project>/<seed> <分支>
  -> cd <worktree>/deploy
  -> 入口在目标机本地执行 build / up
  -> 测试（经入口 check / smoke）+ 分层报告 -> 提交 -> 再次推送
```

回收（`and-admit` 合并时主回收 / `and-tidy` 审计 + 兜底）：

```
目标机工作树  -> skill：git worktree remove（禁 --force，拒绝即停）
ns + 镜像 tag -> 入口：recycle --env <活跃环境> --seed <分支>（幂等）
本地工作树 / 分支 -> 消费方侧（收口 skill）
```

规范契约（`norms/AGENTS-deploy.md` v2.0）：入口固定路径 `deploy/deploy.sh` + 动词 `build` / `up` / `check` / `smoke` / `recycle`；`check --json` 为就绪读面；`seed` = 分支名、`ns` / 镜像 tag 由入口派生、镜像绑 rev；目录约定为 skill ↔ 入口共享契约；就绪三态；先推后拉。

## 三、参照实现（myagent，外仓）

以下属 `D:\code\myagent`（外仓）的实现范围，供其自身 change 承接；本迭代只定义规范与 skill 行为，不实现：

- **入口本地执行**：`deploy/deploy.sh` 在目标机的迭代分支 worktree 内本地运行；不再依赖固定 `REPO_DIR_ON_TARGET=/root/myagent`，改为以自身工作目录（`pwd`）定位源码；`up` 不再 ssh 回目标机。
- **seed 派生路径**：目标机 worktree 路径 `~/.andops/worktrees/<project>/<seed>` 由 skill 计算并 `git worktree add/remove`；`ns = <前缀>-<seed>` 仍由入口合成。
- **rev tag**：镜像 tag 由静态 `Chart.appVersion` 改为**绑定 rev**，使"部署了哪个 ref"可观测。
- **回收拆分**：目标机 worktree 归 skill（`git worktree remove`）；`ns` + 镜像 tag 归入口 `recycle --env <活跃环境> --seed <分支>`。
- **运行时动词**：`build` / `up` / `check`（含凭据缺失 reason）/ `smoke` / `recycle`。
- **构建拓扑**：构建机 `BUILD_HOST` 缺省 = `HOST`（构建在目标机）不变；入口在 worktree 内构建，源码即该分支的 worktree。

## 四、迁移与回滚

- **本仓（andops）**：纯文本改动（规范 / skill / 文档），回滚 = `git revert`，无数据迁移。
- **外仓（myagent）**：存量 env 的 `REPO_DIR_ON_TARGET` 语义作废（**BREAKING**）；镜像 tag 由 `appVersion` 改 rev（**BREAKING**）。
- **契约版本**：`norms/AGENTS-deploy.md` `1.0 → 2.0`（BREAKING）；`provision` 退场。

## 五、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `deploy-target-local-git-supply` 的 `proposal.md` / `design.md` 引用本文档，不复述需求正文。
- 部署接口权威：`norms/AGENTS-deploy.md`。
