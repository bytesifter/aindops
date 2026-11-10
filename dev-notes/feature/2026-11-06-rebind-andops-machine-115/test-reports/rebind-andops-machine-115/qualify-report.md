# 验证报告 rebind-andops-machine-115

- 时间：2026-11-06 13:27（验证闭环完成时刻）
- 分支：feature/rebind-andops-machine-115（HEAD = 4b10b7b）
- 档位（profile）：delivery
- 验证标准版本：verify-standards.md 2.4
- 代码指纹：5e0c66eccec2d9e82050c5afe979c456460fc3e3c4566bc7a06dcec7d37c954f（前缀 5e0c66e，HEAD = 62eff6e 提交树）

## 要点（先看这里）

- 本轮验证：全绿——前置门禁三项全过，11 步闭环零阻塞，五层证据（static / unit×2 / systest / e2e）同指纹 5e0c66e 落盘，admit 合并门禁（G3）预演 allowed=true。
- 证据：4 层产出（unit/andops + unit/cli pass；systest 18 套件 rc=0；e2e 全动词演练 pass）+ 静态检查 shell-syntax rc=0；表态段激活三层全兑现，无豁免通道、无 not_executed。
- 需要你处理 / 异常：无。本 change 全部 10 任务已于 apply 阶段完成（3.3 重 scope 经机主裁决）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py` 判携带唯一 change（source=branch），`worktree_merge_check.py --completeness-only` verdict=complete（10/10，0 incomplete）；apply 阶段 all_done（任务 3.3 重 scope 经机主裁决 2026-11-06） |
| 三方案齐备 | R=ok / P=ok / T=ok / 互引=ok | 补课提交 4b10b7b 后 `worktree_merge_check.py` docs_triad 四字段全 ok（requirements / proposals / test-plans 同名目录 + README 非空壳 + R-1~R-5 标识互引）；AI 语义判定见下「三方案语义对齐结论」 |
| 本地镜像同步 | 已同步 | 本轮改动命中 `skills/`（capability-selection.test.sh 夹具补桩，源码树 + 装配面双侧）；`local_copy_sync.py` 执行结果 mirrored=1 / removed=0，验证的 skill = 本轮改的 skill |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | apply 阶段改动已全部提交（本轮闭环起点 HEAD=674224f，含 merge master 674224f；闭环内新提交 4b10b7b 三方案补课）；工作树推送前干净 |
| 2. 同步主干 | 执行 | `git log HEAD..master` 为空 + `merge-base --is-ancestor master HEAD` = 0：master（db9acda）已含于分支（674224f merge 带入），无需再 merge |
| 3. 冲突解决 | 不适用 | 步骤 2 无 merge 动作（分支已含 master 全部提交），无冲突面 |
| 4. 一致性核对 | 执行 | 入参本步重取（branch_changes 重跑，同一 change）；openspec-verify-change 只读核对 + openspec validate `valid=true`——**可复核 CRITICAL 数：0**，无 WARNING / SUGGESTION；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `git push` e5b9b02..4b10b7b 成功（origin=gitee，目标机可 fetch） |
| 6. 检出 | 执行 | skill 直驱目标机 git：base clone `~/.andops/repos/andops.git` fetch + 迭代分支 worktree `~/.andops/worktrees/andops/feature/rebind-andops-machine-115` reset 至 4b10b7b（192.168.31.115，active=115） |
| 7. 单元测试 | 执行 | ensure-ready：`check --json` overall=pass；unit 先于构建：unit/andops pass（pytest）+ unit/cli pass（node），证据落 `latest/unit/<单位>/` |
| 8. 构建/部署 | 执行 | build 幂等成功零镜像产出（零工作负载项目）；up 幂等确保 ns `andops-feature-rebind-andops-machine-115`；入口未暴露 warm → 预热记不适用 |
| 9. 系统内 / 端到端 | 执行 | systest 18 套件全 rc=0（shell-syntax 静态检查先行 rc=0）；e2e 全动词演练 pass（build→up→check→smoke→recycle×2→entry-contract） |
| 10. 证据 | 执行 | 五层证据落 `dev-notes/test-reports/rebind-andops-machine-115/`：latest/{checks,unit/andops,unit/cli,systest/andops,e2e}（summary.json + report.md）+ runs/20261106-13*-{50e99c2,5e0c66e} 八份原始件；无豁免通道、无 not_executed 记录 |
| 11. 提交并推送 | 执行 | 验证产物（一致性核对报告 + 分层证据 + 本报告）与装配面同步回写（62eff6e）提交后推送；装配面入库使指纹漂移 → 按「取证后材料变更即重跑」复跑全链，终态证据绑定 5e0c66e |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 2 同步主干 | 无 merge 动作（分支已含 master） | verify-standards §三：同步主干语义为「内容 = 最新 master + 本轮改动」；674224f 已带入 db9acda 全部，`HEAD..master` 空即已同步，不空跑 |
| 步骤 8 预热 | 入口未暴露 warm 动词 | verify-standards §五「可选预热：未暴露 → 记不适用，[禁止] 臆断预热方式」 |
| 证据 runs 历史 | runs/ 保留 4414284（apply 首跑含 1 失败 systest）与 51bf8c4（apply 轮全绿）两代旧指纹留痕 | AGENTS-test §3.2 指纹语义：latest/ 为判定面（门禁只读最新）；runs/ 历史为过程留痕（失败暴露→裁决→修复的审计链），[禁止] 删除证据 |
| apply 轮与 qualify 轮重复取证 | 4.2（apply 内嵌验证）与 qualify 各自全链取证，指纹随提交演进 4414284→51bf8c4→50e99c2→5e0c66e | 三方案计入指纹（wire-plan-stance-assembly D1 终态 A）：取证后材料变更即重跑——三方案补课（4b10b7b）使指纹更新，重跑即诚实 |
| 装配面同步提交晚于首次取证 | 首轮 qualify 取证（50e99c2）在装配面文件未提交的工作树状态下计算；62eff6e 入库后 HEAD 树变更 → 引擎按提交树判证据 stale | 指纹口径 = HEAD 提交树（merge_check 引擎语义）；按「取证后材料变更即重跑」同步 62eff6e 至目标机复跑全链，终态证据 5e0c66e 与推送头一致——诚实性恢复，无残留偏差 |

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| rebind-andops-machine-115 | 全覆盖 | 对齐 | R-1→D1（键集照抄 + IP 勘误）→ 静态 shell-syntax rc=0 + C2 校验留痕；R-2→D2/D5（保留 101.env、指针传播既有闭环）→ systest 声明面套件（addressing / machine-env-prefix 等）锁定；R-3→D3（善后先于合并）→ master 侧治理报告留痕（非 feature 轮验证面，test-plans 已显式声明）；R-4→D4（探底裁决 + 算力校准）→ 探底证据落盘 + 闸门套件回归（owner-gate / owner-coverage / capability-selection）；R-5→D5 + 全量暴露核查 → 五层全绿证据同指纹 5e0c66e。需求五项全部有技术决策承接、决策全部落到激活层通过标准，无孤儿 R 项、无无源决策 |

## 图例

- 短把手：rebind-andops-machine-115 = 当前分支承载的 change 名（与 `dev-notes/test-reports/rebind-andops-machine-115/` 同名）。
