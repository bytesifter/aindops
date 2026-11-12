# Tasks

> 四段按依赖排列：契约先立（所有消费方共用同一份词汇），入口止血（止住净增长），治理拉回设计（补归属），最后一次性归零。P4 的删除动作 [必须] 经一次性批量授权后执行。

## 1. 契约与规范（P1）

- [x] 1.1 新增 `skills/_shared/references/reclaim-contract.md`：对象矩阵（产生者 / 归属 / 载体 / 授权）、可删性判据、四态账（已回收 / 已不存在 / 不应删 / 失败）、新不变量（「入口回收动词只由 admit 与 discard 驱动，tidy 只读枚举」）；验证：`python skills/_shared/tests/check_skill_contracts.py` 0 命中，且文件含四段标题
- [x] 1.2 `norms/AGENTS-deploy.md` §八 清理归属补两类对象（「集群一次性负载（Job / pod / 一次性域）」与「远端 feature 分支」）各一行归属，§3.2 第 2 步补一句「候选为空集时第 2–3 步无判定对象，可免采快照」；验证：`python skills/_shared/tests/check_norms.py .` errors 0，且 §八 grep 命中两类对象名
- [x] 1.3 三个消费方标准（`and-feature-admit/references/integration-standards.md`、`and-env-tidy/references/governance-standards.md`、`and-feature-discard/references/discard-standards.md`）各加一条指向 `reclaim-contract.md` 的指针，[禁止] 复述其正文；验证：grep 三处指针命中且 `check_skill_contracts.py` 0 命中

## 2. 入口止血（P2）

- [ ] 2.1 `deploy.sh` `verb_recycle` 两段化：删除 `ns` 与域 GC 不再受镜像判据 `hard_stop` 牵连（判据失败只锁 tag 并记「不应删（判据不可得）」）；验证：`deploy/tests/entry-contract.test.sh` 现有 (5-a)…(5-e) 五场景全绿且 (5-e) 仍断言零删除
- [ ] 2.2 七类采集改为逐类执行并保留 `kubectl` 失败摘要，报因点名失败类型；验证：桩令 `deploy,sts,ds,rs,job` 一类失败 → 报因含该类型名（新增 (5-g) 场景断言），不再只输出「七类未取全」
- [ ] 2.3 候选镜像为空集时免采快照；验证：新增 (5-f)「候选空 + 快照桩失败 → rc=0 且 ns 与域已回收」
- [ ] 2.4 `job_submit` 的 Job 清单增 `ttlSecondsAfterFinished`，取值读 `norms/agents-defaults.yaml` 的 `deploy.job_ttl`（未声明时用内置兜底），并断言 TTL ≥ `activeDeadlineSeconds`(3600) + 收证窗口；验证：`bash -n deploy/deploy.sh`、桩断言渲染出的 Job YAML 含该字段
- [ ] 2.5 `test --collect` 收证成功后显式删除该句柄 Job（成功与失败两路都清）；验证：桩断言 `kubectl delete job` 被调用且清理后域与认领行同步消失
- [ ] 2.6 `sweep_orphans` 扩为对象侧对账：对「终态且无认领行」的 Job 按四态记账（`已回收` / `不应删(附因)`），不承担主删除；验证：桩造 1 个孤儿 Job + 1 个活跃 Job → 报告两行且活跃项记「不应删」
- [ ] 2.7 `deploy/README.md` 的 `recycle` 动词契约句更新（两段语义 + 四态 + 免采条件），并补「Job 持有期」一句；验证：README 与 `entry-contract.test.sh` 场景数一致，测试全绿
- [ ] 2.8 在 101 上对一个现存 feature `ns` 跑 `recycle` 取证：成功则记 rc=0 且 `ns` 消失，失败则报因须含具体采集类型与 `kubectl` 摘要；验证：治理报告 `异常` 节记录该次实测结论（这是 D2「逐类记因」的首次根因证据）

## 3. 拉回设计：tidy 只读 / discard 兜底 / admit 补项（P3）

- [ ] 3.1 `and-env-tidy` 交出四项代码对象删除执行（本地 worktree、目标机 worktree、分支、`ns`/tag 兜底），保留会话回收、孤儿空壳清理、制品分析；验证：SKILL 义务段与 `governance-standards.md` §四 不再含 `DELETE /api/worktree` / `git worktree remove` / `recycle` 的**执行**调用（仅保留只读枚举），`check_skill_contracts.py` 0 命中
- [ ] 3.2 治理报告增第三稳定小节「已合并载体残留（无主）」（远端 A 类带尖端 SHA、脏目标机工作树附「可由 git 还原」判据结论、未删净本地 worktree、未回收 `ns`/tag），并同步 `skills/_shared/templates/governance-report.md`；验证：模板含该小节且 `check_skill_contracts.py` 0 命中
- [ ] 3.3 `and-feature-discard` 增乙档：候选面三小节、批量清单 + 一次授权 + 全量尖端 SHA 落报告、执行前逐条 `merge-base --is-ancestor` 复验（漂移即摘出该条不中止整批）；红线 §五 改写为「已合并载体 [禁止] 逐对象废弃，仅可经乙档批量兜底回收」；验证：标准含甲乙丙三档表，`check_skill_contracts.py` 0 命中
- [ ] 3.4 `and-feature-discard` 执行入口门禁放宽：候选来源接受 **admit 报告的未收敛项**（不再只认 tidy 报告），硬顺序改为「tidy 报告 或 admit 报告 或 分支台账」；验证：门禁条款含三来源，`check_skill_contracts.py` 0 命中
- [ ] 3.5 `and-feature-admit` 生命终点回收扩为 6 件套（补「测试过程产物 Job / pod / 一次性域」），未收敛项去向由 `and-env-tidy` 改为 `and-feature-discard`；验证：SKILL 与 `integration-standards.md` §四 均为 6 项且去向为 discard
- [ ] 3.6 三处载体句改为「载体无关、判据不变」（`admit` SKILL 回收段、`discard-standards` §四 删除序列、`safety-redlines` §三 本地工作树条），允许 git 原生执行且保留删除终态四项核查；验证：`grep -c 'api/worktree'` 归零、`check_norms.py .` errors 0
- [ ] 3.7 文档口径四处统一（`docs/technical/skill-system/governance-loop.md` §4、`docs/architecture/business.md` 技能执行域、`docs/user-guide/ops-skills-manual.md` 看管步骤、tidy SKILL 义务段）为「tidy 只读盘点（会话回收除外）/ admit 主回收 / discard 兜底」；验证：grep「tidy 清理已合并残留」0 命中，且三处均出现「discard 兜底」

## 4. 存量归零 episode（P4，须一次性授权）

- [ ] 4.1 经入口与 `_shared` 出三份清单并落治理报告：远端 feature 分支（113 条，逐条尖端 SHA）、`ns`（2）、归档就绪 change（2）、本地滞留 worktree（4）；验证：报告含三稳定小节 + 条目数与实测一致
- [ ] 4.2 一次授权后执行远端分支批量回收（`git push origin --delete`），每条结果记四态；验证：`git branch -r | grep -c 'origin/feature/'` = 0，且报告 SHA 清单完整
- [ ] 4.3 回收 2 个 `ns`（`recycle --ns <ns> --branch <归属分支>`，P2 判据落地后应 rc=0）；验证：`kubectl get ns` 两目标不存在
- [ ] 4.4 归档 2 个归档就绪 change（`openspec archive`，master 侧执行，遵循 §六 归档时机）；验证：`openspec list` 不再含 `iteration-as-declared-unit` / `add-dsh-target`
- [ ] 4.5 回收 4 个已合并且干净的本地滞留 worktree 与分支（载体无关判据 + 终态四项核查）；验证：`git worktree list` 仅剩 master 与当前 worktree，且对应分支 0 ahead
- [ ] 4.6 复核 Completed pod 数下降且 TTL 生效；验证：101 上 `kubectl get job -A` 的 `Completed` 数较 58 下降，且新提交 Job 的 `ttlSecondsAfterFinished` 非空

## Workflow follow-up

- 准出：`and-feature-qualify` 在本 worktree 跑 `delivery` 三层取证并推送。
- 准入：`and-feature-admit` 合并并归档本 change；关闭台账 F-15 / F-21 / F-23 / F-24 / F-29（关闭依据写本 change 与 P4 的四态账）。
- F-22 仅关闭其「本地载体」一半（载体句改 git 原生），读/写面仍归 `add-dsh-state-reader`。
