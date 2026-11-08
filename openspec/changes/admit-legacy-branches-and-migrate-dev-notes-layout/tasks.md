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
- [ ] 2.4 T1 收口提交（合并 + 归档 + 页脚补验留痕 + 报告）+ T2 报告填实 + 推送 master；验证：远端含 T1/T2 两提交、报告落 `dev-notes/governance/`
- [ ] 2.5 master 集成验证（unit-only 宽松档）：目标机 master worktree 供给至 T2 提交后经 `deploy/deploy.sh` 部署并跑分层验证；验证：unit 双单位 pass、指纹入报告、入口就绪三态为绿

## 3. Round 2 · windows-nginx-frontdoor（正常 admit）

- [ ] 3.1 rebase `feature/windows-nginx-frontdoor` 取齐 master（rebase 前记录原 HEAD 供回溯）；机械冲突自动解，语义冲突停下交人；验证：分支含 master 全部提交、无未解决冲突
- [ ] 3.2 三件套迁移：`git mv` 把 `dev-notes/{proposals,requirements,test-plans}/windows-nginx-frontdoor/` 内容迁入新目录 `dev-notes/2026.11.07-windows-nginx-frontdoor/`，建 README 页脚身份锚（`**分支**` = 分支全 ref，`**批次**` = `2026.11.07`），证据归位迭代内 `test-reports/`；验证：目录名与受理日一致（2026-11-07 20:09）、三件套互引完整
- [ ] 3.3 按该分支 test-plan 表态重跑过期证据（同步后旧指纹失效）；验证：新证据指纹与门禁读取一致
- [ ] 3.4 跑正常门禁（`--branch` 自动解析迭代，不传 `--iteration`）；验证：JSON `allowed: true` 且 `docs_triad` 全 ok
- [ ] 3.5 `--no-ff` 合并 + 归档 `windows-nginx-frontdoor` + 本地 `git branch -d` 删分支；验证：归档完成、分支删除成功（非强制）

## 4. Round 2 · align-machine-dashboard-catalog（正常 admit，含 D5 复核）

- [ ] 4.1 rebase 取齐 master（同 3.1 纪律）；验证：分支含 master 全部提交
- [ ] 4.2 [硬性] `configure-monitor.sh` 语义冲突复核：人工比对该文件分支侧改动与 master 侧 `restore-executor-quota-and-dash-idle-semantics` 改动的语义叠加（执行器限额、观测兜底）；发现真实语义冲突即停下交人；验证：复核结论（无冲突或已解决）记录在案
- [ ] 4.3 三件套迁移到 `dev-notes/2026.11.08-align-machine-dashboard-catalog/`（受理 2026-11-08 00:20）+ README 页脚锚 + 证据归位；验证：目录名与受理日一致、三件套互引完整
- [ ] 4.4 按 test-plan 表态重跑过期证据（原指纹 708ee06 失效，四层按表态重跑）；验证：新证据指纹匹配
- [ ] 4.5 正常门禁；验证：JSON `allowed: true`
- [ ] 4.6 `--no-ff` 合并 + 归档 + 本地删分支；验证：归档完成、分支删除成功

## 5. Round 2 · align-deploy-data-lifecycle（正常 admit）

- [ ] 5.1 rebase 取齐 master（同 3.1 纪律）；验证：分支含 master 全部提交
- [ ] 5.2 三件套迁移到 `dev-notes/2026.11.08-align-deploy-data-lifecycle/`（受理 2026-11-08 00:41）+ README 页脚锚 + 证据归位；验证：目录名与受理日一致、三件套互引完整
- [ ] 5.3 按 test-plan 表态重跑过期证据；验证：新证据指纹匹配
- [ ] 5.4 正常门禁；验证：JSON `allowed: true`
- [ ] 5.5 `--no-ff` 合并 + 归档 + 本地删分支；验证：归档完成、分支删除成功

## 6. 存量改名与过期声明修正（Round 2 合并后、T1 前）

- [ ] 6.1 实测两个月粒度目录受理日：`git log` 查 `allow-verification-mutations` 与 `restore-executor-quota-and-dash-idle-semantics` 各自 proposal 首次提交日；验证：两个日期各有提交哈希支撑并记录
- [ ] 6.2 `git mv` 改名 `2026.11-allow-verification-mutations` 与 `2026.11-restore-executor-quota-and-dash-idle-semantics` 为受理日命名，同步各自 README 页脚 `**批次**` 行为 `YYYY.MM.DD`，并在各自测试计划留痕改名说明一句；验证：新目录名被日粒度 `_ITER_RE` 命中、页脚锚解析通过
- [ ] 6.3 修正 `adjust-iteration-batch-granularity` 归档 design 的「零存量迁移」声明为「存量 2 个，已迁移」；验证：归档 design 中不再有「采纳数为 0」表述且新表述与 dev-notes 现实一致

## 7. Round 2 收口

- [ ] 7.1 T1 收口提交（三合并 + 三归档 + 存量改名 + 声明修正 + 报告）+ T2 报告填实 + 推送 master；验证：远端含 T1/T2、报告落 `dev-notes/governance/`
- [ ] 7.2 master 集成验证（正常档）：目标机供给至 T2 后部署并跑完整分层验证；验证：按 master 层要求全绿、指纹入报告
- [ ] 7.3 终态核对：`openspec list` 为空（无在途 change）、`dev-notes/` 迭代目录全部为日粒度命名且页脚锚可解析、4 个被拦分支全部并入；验证：核对清单逐项通过并写入收口报告

## Workflow follow-up

- 归档本 change（admit-legacy-branches-and-migrate-dev-notes-layout）到 `openspec/changes/archive/`。
- 分支远端残留与 worktree 回收记账交 and-env-tidy（沿用今日收口的交接方式）。
