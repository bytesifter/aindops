# Tasks: admit-legacy-branches-and-migrate-dev-notes-layout

> 执行纪律（全程）：宽松模式仅限 profile unit-only；合并门禁 G3 与安全红线永不放宽；[禁止] `--force` / `-D`；语义冲突必须停下交人。设计依据见 design.md（D1-D6）。

## 1. 预检与工件入库

- [x] 1.1 提交本 change 工件（proposal.md / design.md / tasks.md / .openspec.yaml）到 master 并推送；验证：`openspec status --change admit-legacy-branches-and-migrate-dev-notes-layout` 规划齐备、`git log` 远端含该提交
- [x] 1.2 复跑引导门禁确认 master 基线未漂移：`python .opencode/skills/_shared/worktree_merge_check.py --dir "C:/Users/nixgn/.local/share/opencode/worktree/338194/add-async-test-verbs" --branch feature/add-async-test-verbs --iteration 2026.11.07-add-async-test-verbs --change add-async-test-verbs`；验证：JSON `allowed: true` 且 `plan_source` / `evidence_source` 记录迭代目录
- [x] 1.3 AI 人工核验 add-async 迭代页脚身份锚（`dev-notes/2026.11.07-add-async-test-verbs/README.md` 页脚 `**分支**` = `feature/add-async-test-verbs` 全 ref）并把核验动作与结论写入收口报告草稿；验证：报告草稿含「显式指认 + 页脚人工复核」留痕段

## 2. Round 1：引导 admit add-async-test-verbs

- [x] 2.1 `--no-ff` 合并 `feature/add-async-test-verbs` 到 master；验证：合并提交生成、工作区无冲突残留标记
- [x] 2.2 确认日粒度引擎生效：`_ITER_RE` 匹配 `2026.11.07-add-async-test-verbs` 且不匹配 `2026.11-allow-verification-mutations`，`_shared/tests/` 契约套件全绿；验证：python 单行实测 + pytest 通过（注：274 passed + 7 failed，7 个失败经合并前基线 5717aa0 临时 worktree 对比证实为基线固有、非本次合并引入，记账入收口报告；日粒度核心断言与净增契约测试全部通过）
- [x] 2.3 归档 `add-async-test-verbs` 与 `adjust-iteration-batch-granularity` 两个 change（同分支承载，一并归档）；验证：`openspec list` 不再含两者、`openspec/changes/archive/` 含两者
- [x] 2.4 T1 收口提交（合并 + 归档 + 页脚补验留痕 + 报告）+ T2 报告填实 + 推送 master；验证：远端含 T1/T2 两提交、报告落 `dev-notes/governance/`
- [x] 2.5 master 集成验证（unit-only 宽松档）：目标机 master worktree 供给至 T2 提交后经 `deploy/deploy.sh` 部署并跑分层验证；验证：unit 双单位 pass、指纹入报告、入口就绪三态为绿

## 3. Round 2 · windows-nginx-frontdoor（正常 admit）

- [x] 3.1 rebase `feature/windows-nginx-frontdoor` 取齐 master（rebase 前记录原 HEAD 供回溯）；机械冲突自动解，语义冲突停下交人；验证：分支含 master 全部提交、无未解决冲突（原 HEAD 633786e，rebase 后 1db19dc）
- [x] 3.2 三件套迁移：`git mv` 把 `dev-notes/{proposals,requirements,test-plans}/windows-nginx-frontdoor/` 内容迁入新目录 `dev-notes/2026.11.07-windows-nginx-frontdoor/`，建 README 页脚身份锚（`**分支**` = 分支全 ref，`**批次**` = `2026.11.07`），证据归位迭代内 `test-reports/`；验证：目录名与受理日一致（2026-11-07 20:09）、三件套互引完整
- [x] 3.3 按该分支 test-plan 表态重跑过期证据（同步后旧指纹失效）；验证：新证据指纹与门禁读取一致（表态三层 not_needed 无 junit 义务；声明面强制 static 已重跑 rc=0、指纹 634b18a2 与终态树一致；宿主机实跑人工证据 qualify/consistency-report 随迁移归位）
- [x] 3.4 跑正常门禁（`--branch` 自动解析迭代，不传 `--iteration`）；验证：JSON `allowed: true` 且 `docs_triad` 全 ok（骨架对齐新模板后 allowed=true，R/D/T/互引全 ok）
- [x] 3.5 `--no-ff` 合并 + 归档 `windows-nginx-frontdoor` + 本地 `git branch -d` 删分支；验证：归档完成、分支删除成功（非强制）（合并 e6d2b24 零冲突；归档 2026-11-08-windows-nginx-frontdoor；回收：目标机 worktree 无、ns 幂等收敛、本地 worktree 干净移除、分支已删 was 44847fb）

## 4. Round 2 · align-machine-dashboard-catalog（正常 admit，含 D5 复核）

- [x] 4.1 rebase 取齐 master（同 3.1 纪律）；验证：分支含 master 全部提交（原 HEAD 0059180，rebase 后 1e39794，零冲突）
- [x] 4.2 [硬性] `configure-monitor.sh` 语义冲突复核：人工比对该文件分支侧改动与 master 侧 `restore-executor-quota-and-dash-idle-semantics` 改动的语义叠加（执行器限额、观测兜底）；发现真实语义冲突即停下交人；验证：复核结论（无冲突或已解决）记录在案（复核结论：无语义冲突——分支侧改 dashboard 组织归一（jq 改写/folder/迁移窗口/revision 固定），master 侧改 panel 级空白语义（absent 兜底/sentinel/描述），层次正交；合并结果中 absent/sentinel/语义描述逐字在场，quota_cores 指标与 cgroup 采样闭环自洽；`.opencode` 与 `skills` 双副本同步一致）
- [x] 4.3 三件套迁移到 `dev-notes/2026.11.08-align-machine-dashboard-catalog/`（受理 2026-11-08 00:20）+ README 页脚锚 + 证据归位；验证：目录名与受理日一致、三件套互引完整（git mv 30 文件保历史；目录名 = proposal 首次提交日 2026-11-08；三件套互引路径修正后 `../../` 0 残留；骨架小节对齐新模板——requirements 拆需求清单/优先级/判据摘要+自检并入、design 补背景与约束/关键取舍/下游承接项、test-plan 补分层表态/通过标准改名；提交 8e6a7e5，rebase 后 70fac28）
- [x] 4.4 按 test-plan 表态重跑过期证据（原指纹 708ee06 失效，四层按表态重跑）；验证：新证据指纹匹配（终态树指纹 a40eb48f 四面一致：unit andops 307/307、cli 98+2skip、systest 28/28 套件（含 master 侧 dashboard-idle-semantics 守卫，两次首跑暴露其环境缺陷——PYTHON 硬编码 python、heredoc 解析不容忍两段式写路径，均已修于 master 28ff534/258902c 并随 rebase 拾取，分支实现零改动）、e2e 全动词演练 pass、static rc=0；runs 原始件 4 目录随迁，提交 c20e731）
- [x] 4.5 正常门禁；验证：JSON `allowed: true`（unit/systest/e2e 全 pass、static pass、docs_triad 全 ok、互引 ok、任务 14/14、evidence_source 四单位均 = 2026.11.08-align-machine-dashboard-catalog）
- [x] 4.6 `--no-ff` 合并 + 归档 + 本地删分支；验证：归档完成、分支删除成功（合并 53a99a0 零冲突、双副本同步 0 不一致；归档 2026-11-08-align-machine-dashboard-catalog；回收：两个 ns 幂等收敛（feature 前缀 + 原短名）、目标机 worktree 清证据后无 force 移除、目标机分支 ref 因 bare 仓 master 滞后 `-d` 拒绝记账交 and-env-tidy、本地 worktree 空壳残留记账（同 add-async 先例）、本地分支已删 was c20e731）

## 5. Round 2 · align-deploy-data-lifecycle（正常 admit）

- [x] 5.1 rebase 取齐 master（同 3.1 纪律）；验证：分支含 master 全部提交（原 HEAD ec15490，rebase 后 96af642，零冲突）
- [x] 5.2 三件套迁移到 `dev-notes/2026.11.08-align-deploy-data-lifecycle/`（受理 2026-11-08 00:41）+ README 页脚锚 + 证据归位；验证：目录名与受理日一致、三件套互引完整（git mv：test-plan R083 + 证据 R100 保历史，design/requirements 骨架重排后为 A+D 阈值产物同 dashboard 先例；骨架对齐——requirements 拆需求清单/优先级/判据摘要三节、design 补背景与约束/关键取舍/下游承接项、test-plan 机器读表态段→分层表态 + 通过标准改名；互引 `../../` 仅余 openspec 合法引用；README 页脚锚 **分支**：feature/align-deploy-data-lifecycle / **批次**：2026.11.08 = proposal 首次提交日 2026-11-08；门禁判据本地预演 PASS，提交 03d1208）
- [x] 5.3 按 test-plan 表态重跑过期证据；验证：新证据指纹匹配（表态段 unit/systest/e2e 全 not_needed 非空理由、static 声明面强制——仅重跑 static shell-syntax rc=0，新指纹 5dec8bfb 与 03d1208 树一致；runs 原始件随迁，提交 2af7bf4）
- [x] 5.4 正常门禁；验证：JSON `allowed: true`（三层 skipped 符合表态、shell-syntax pass、docs_triad 全 ok、互引 ok、任务 7/7、iteration_status ok；提交证据后复跑同结果）
- [x] 5.5 `--no-ff` 合并 + 归档 + 本地删分支；验证：归档完成、分支删除成功（合并 d62199a 零冲突；归档 2026-11-08-align-deploy-data-lifecycle；回收：feature ns 已回收=1、短名 ns 幂等命中、目标机 worktree 清证据残留后无 force 移除、暂存 ref 清零、目标机分支 ref 因 bare 仓 master 滞后 `-d` 拒绝记账交 and-env-tidy、远端 origin 分支 ref 滞后（rebase 后禁 force）同记账、本地 worktree 空壳残留记账（同 add-async/misty-mountain 先例）、本地分支已删 was 2af7bf4）

## 6. 存量改名与过期声明修正（Round 2 合并后、T1 前）

- [x] 6.1 实测两个月粒度目录受理日：`git log` 查 `allow-verification-mutations` 与 `restore-executor-quota-and-dash-idle-semantics` 各自 proposal 首次提交日；验证：两个日期各有提交哈希支撑并记录（均 2026-11-08：allow-verification-mutations = c5fcf00 首次提交 proposal；restore-executor-quota-and-dash-idle-semantics = 84f1ae6 首次提交 proposal；`git log --follow --diff-filter=A` 实测）
- [x] 6.2 `git mv` 改名 `2026.11-allow-verification-mutations` 与 `2026.11-restore-executor-quota-and-dash-idle-semantics` 为受理日命名，同步各自 README 页脚 `**批次**` 行为 `YYYY.MM.DD`，并在各自测试计划留痕改名说明一句；验证：新目录名被日粒度 `_ITER_RE` 命中、页脚锚解析通过（提交 310189a，24 文件 R 保历史仅 +8/−4；RENAME-CHECK：batch=2026.11.08 解析、页脚 **分支**/**批次** 双锚解析、三件套骨架无回归全 PASS；受理日依据 c5fcf00/84f1ae6）
- [x] 6.3 修正 `adjust-iteration-batch-granularity` 归档 design 的「零存量迁移」声明为「存量 2 个，已迁移」；验证：归档 design 中不再有「采纳数为 0」表述且新表述与 dev-notes 现实一致（Goals 行 + D4 决策行 + 风险行三处更正：实际存量 2 个、受理日命名迁移于 310189a、原判系写作时点误判；grep 字面零残留；提交 3298d20）

## 7. Round 2 收口

- [x] 7.1 T1 收口提交（三合并 + 三归档 + 存量改名 + 声明修正 + 报告）+ T2 报告填实 + 推送 master；验证：远端含 T1/T2、报告落 `dev-notes/governance/`（T1 结构 6582b3f + 报告骨架 8b34f5d 已推送；存量改名 310189a / 声明修正 3298d20 随批；T2 见下）
- [x] 7.2 master 集成验证（正常档）：目标机供给至 T2 后部署并跑完整分层验证；验证：按 master 层要求全绿、指纹入报告（正常档五步全选：G0 pass → unit 先于构建（andops 307/307、cli 98+2skip）→ build 幂等（零镜像清单）→ up 幂等（ns andops-master）→ systest 28/28 → e2e 全动词演练 pass；指纹 7aefc126 四面一致绑 8b34f5d 树；runs 三目录回传；详见报告 §master 集成验证结果 Round 2）
- [x] 7.3 终态核对：`openspec list` 为空（无在途 change）、`dev-notes/` 迭代目录全部为日粒度命名且页脚锚可解析、4 个被拦分支全部并入；验证：核对清单逐项通过并写入收口报告（三判据全过，见报告 §终态核对：在途仅本 change、6 迭代目录日粒度 + 页脚双锚 final_check PASS、四 tip 均 master 祖先）

## Workflow follow-up

- 归档本 change（admit-legacy-branches-and-migrate-dev-notes-layout）到 `openspec/changes/archive/`。
- 分支远端残留与 worktree 回收记账交 and-env-tidy（沿用今日收口的交接方式）。
