# Tasks

> 四段按依赖排列：契约先立（所有消费方共用同一份词汇），入口止血（止住净增长），治理拉回设计（补归属），最后一次性归零。P4 的删除动作 [必须] 经一次性批量授权后执行。

## 1. 契约与规范（P1）

- [x] 1.1 新增 `skills/_shared/references/reclaim-contract.md`：对象矩阵（产生者 / 归属 / 载体 / 授权）、可删性判据、四态账（已回收 / 已不存在 / 不应删 / 失败）、新不变量（「入口回收动词只由 admit 与 discard 驱动，tidy 只读枚举」）；验证：`python skills/_shared/tests/check_skill_contracts.py` 0 命中，且文件含四段标题
- [x] 1.2 `norms/AGENTS-deploy.md` §八 清理归属补两类对象（「集群一次性负载（Job / pod / 一次性域）」与「远端 feature 分支」）各一行归属，§3.2 第 2 步补一句「候选为空集时第 2–3 步无判定对象，可免采快照」；验证：`python skills/_shared/tests/check_norms.py .` errors 0，且 §八 grep 命中两类对象名
- [x] 1.3 三个消费方标准（`and-feature-admit/references/integration-standards.md`、`and-env-tidy/references/governance-standards.md`、`and-feature-discard/references/discard-standards.md`）各加一条指向 `reclaim-contract.md` 的指针，[禁止] 复述其正文；验证：grep 三处指针命中且 `check_skill_contracts.py` 0 命中

## 2. 入口止血（P2）

- [x] 2.1 `verb_recycle` 两段化：段一只保留「目标事实不可得」全停（rc=2、`ns` 不删）；段二判据失败只锁镜像 tag（记「不应删（判据不可得）」），`ns` 回收与域 GC 照常；验证：101 实机 `entry-contract.test.sh` 全绿（含 (5-e) 改写与新增 (5-i)）
- [x] 2.2 七类采集改三条命令**逐类**执行并保留 `kubectl` 失败摘要，报因点名失败类型；验证：新增 (5-h) 桩令 `cronjob` 失败 → 报因含 `cronjob`；实机全绿
- [x] 2.3 候选镜像为空集时免采快照；验证：新增 (5-g)「候选空 + 快照桩失败 → rc=0、未发起采集、`ns` 已回收」
- [x] 2.4 `job_submit` 增 `ttlSecondsAfterFinished`（读 `deploy.job_ttl`，缺省 7200，**低于下限 3720 直接 die**）；验证：`bash -n` + (9-b) 桩断言 apply 体含该字段
- [x] 2.5 `test --collect` 收证后显式删该 Job（成功 / 失败两路都清，删除请求失败只记账）；验证：(9)/(11) 场景全绿 + collect 日志含「Job 清理」
- [x] 2.6 对象侧对账（终态 / 进行态各一行「不应删」）落在 **collect**（async 提交路径 [禁止] `get job` 轮询）；验证：新增 (5-j) 两行断言 + (9-c)「async 无 `get job`」保持全绿
- [x] 2.7 `deploy/README.md` 的 `recycle` 动词契约句更新（两段语义 + 四态 + 免采条件 + 判据不可得），`test --async` / `--collect` 条目补 Job 持有期与收证即清；验证：README 与测试场景一致，101 实机 `pass=155 fail=0`
- [x] 2.8 在 101 上对现存 `ns` 跑 `recycle` 取证：成功则记 rc=0 且 `ns` 消失，失败则报因须含采集类型与 `kubectl` 摘要；验证：治理报告 `20261112-142700` 记录首次实测 `已回收=1 / rc=0 — 删除并复核消失`（37/37 rc=0）

## 3. 拉回设计：tidy 只读 / discard 兜底 / admit 补项（P3）

- [x] 3.1 `and-env-tidy` 交出四项代码对象删除执行（本地 worktree、目标机 worktree、分支、`ns`/tag 兜底），保留会话回收、孤儿空壳清理、制品分析；验证：SKILL 义务段与 `governance-standards.md` §四 仅存「[禁止] 执行」表述，无执行调用；`check_skill_contracts.py` 0 命中
- [x] 3.2 治理报告增第三稳定小节「已合并载体残留（无主）」（远端 A 类带尖端 SHA、脏目标机工作树附「可由 git 还原」判据结论、未删净本地 worktree、未回收 `ns`/tag），并同步 `skills/_shared/templates/governance-report.md`；验证：模板含该小节（表列 = 对象 / 类型 / 尖端 SHA / 未收敛项）+ `check_skill_contracts.py` 0
- [x] 3.3 `and-feature-discard` 增乙档：候选面三小节、批量清单 + 一次授权 + 全量尖端 SHA、执行前逐条 `merge-base --is-ancestor` 复验；红线改写为「已合并载体 [禁止] 逐对象废弃，仅可经乙档批量兜底」；验证：`discard-standards.md` §二 / §三 / §五 含三档表与乙档删除序列，`check_skill_contracts.py` 0
- [x] 3.4 `and-feature-discard` 执行入口门禁放宽：三源（tidy 报告 / admit 收口未收敛项 / 分支台账）；验证：SKILL 门禁条款与标准 §二 均含三源
- [x] 3.5 `and-feature-admit` 生命终点回收扩为 6 件套（补「测试过程产物 Job / pod / 一次性域」），未收敛项去向改 `and-feature-discard`；验证：SKILL 与 `integration-standards.md` §四 均含 6 项且去向为 discard（`[禁止] 交 and-env-tidy` 明写）
- [x] 3.6 三处载体句改为「载体无关、判据不变」（`safety-redlines` §三、`admit` SKILL 回收段、`integration-standards` §四 与 `discard-standards` §四 / §五），允许 git 原生且保留终态四项核查；验证：「载体无关」命中 5 处、`check_norms.py .` errors 0
- [x] 3.7 文档口径统一（`governance-loop.md` §4、`business.md` 技能执行域、`ops-skills-manual.md` 看管步骤、tidy SKILL 概述）为「tidy 只读盘点（会话回收除外）/ admit 主回收 / discard 兜底」；验证：`清理已合并残留` 0 命中，三处均出现 discard 兜底

## 4. 存量归零 episode（P4，须一次性授权）

- [x] 4.1 出三份清单并落治理报告（`dev-notes/governance/20261112-142700/`，含 `inventory/` 逐条证据）：远端 feature 分支 113（逐条尖端 SHA）、`ns` **37**（30 契约残留 + 7 派生）、归档就绪 change 2、本地滞留 worktree 4；验证：报告含三稳定小节 + 条目数与实测一致
- [x] 4.2 一次授权后执行远端分支批量回收（`git push origin --delete`，分 10 条一批），每条结果记四态；验证：`origin/feature/*` **113 → 0**、失败 0、SHA 清单完整（`inventory/remote-results.txt`）
- [x] 4.3 回收 `ns` 池（`recycle --env test --ns <ns> --branch <归属>`，P2 判据落地后应 rc=0）；验证：`andops-*` **37 → 0**，**37/37 rc=0**，逐条「已回收 / 删除并复核消失」
- [x] 4.5 回收 4 个已合并且干净的本地滞留 worktree 与分支（载体无关判据 + 终态四项核查）；验证：4/4 已回收，`git worktree list` 仅剩 master、本 change 与新增他人 worktree，对应分支 0 ahead
- [x] 4.6 复核集群对象收敛：删 `ns` 连带清其下 Job/pod（旧 Job 无 TTL）；验证：Job **67 → 1**、Pod **81 → 25**（系统域），新提交 Job 由 `ttlSecondsAfterFinished` 保底

## Workflow follow-up

- 准出：`and-feature-qualify` 在本 worktree 跑 `delivery` 三层取证并推送。
- 准入：`and-feature-admit` 合并并归档本 change；关闭台账 F-15 / F-21 / F-23 / F-24 / F-29（关闭依据写本 change 与 P4 的四态账）。
- **归档 2 个归档就绪 change（`iteration-as-declared-unit` / `add-dsh-target`）**：`openspec archive` [必须] 在 master 侧执行（`AGENTS-openspec.md` §六），本 change 在 feature worktree 交付，故不在本 change 内完成，随 admit 轮补齐。
- F-22 仅关闭其「本地载体」一半（载体句改 git 原生），读/写面仍归 `add-dsh-state-reader`。
- 台账新增项：契约测试 `ns` 泄漏（`andops-contract-*` 30 个 / 3 天，见本轮报告「发现」）——收口轮登记新 F 项并补 `entry-contract.test.sh` 的按前缀清理。
