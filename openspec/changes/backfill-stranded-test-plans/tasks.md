# Tasks

## 1. wire-test-plan-gate 补计划（宿主 clever-comet，当前分支）

- [x] 1.1 新建 `dev-notes/test-plans/wire-test-plan-gate/README.md`，五段结构（元信息头：时间 / 应用 / `test_units` 义务 / 分支 / 档位；决策摘要；` ```test-stances ` 表态段 unit/systest/e2e 全 `needed`；分层映射与通过标准——从 `dev-notes/test-reports/wire-test-plan-gate/latest/` 四份 summary 反推（unit andops / unit cli / systest / e2e，指纹 `16e4d30`）；覆盖取舍），验证：表态段逐字符合 `./norms/AGENTS-test.md` §1.3 fence 格式，通过标准与 latest/ 证据 counts 一致
- [x] 1.2 commit（纯 docs，`3c27330`）并 push 到 origin，验证：判定方三剔除口径树指纹 `0f40e9e` 不变（`dev-notes/test-plans/` 在 `FINGERPRINT_EXCLUDES` 内）。执行中实证收集方管道仍为单剔除、证据 `16e4d30` 属旧口径（与判定方 `0f40e9e` 天生不等）——口径分裂转任务组 2 修复

## 2. 指纹口径分裂修复（wire-test-plan-gate change 实现补漏）

- [x] 2.1 `deploy/deploy.sh` 的 `fingerprint()` 管道同步门禁三剔除（`test-reports/` / `test-plans/` / `governance/`），修正注释使「字节级对齐门禁 code_fingerprint」恢复为真；验证：管道输出 == `merge_check.code_fingerprint(宿主 HEAD)`（字节级一致已实测；注：deploy.sh 修复属被测面，其入库使树指纹演进——预期值不作字面记录，以工件定型后的实测为准，openspec/ 不在剔除面、工件变更即变更指纹）
- [x] 2.2 `dev-notes/test-reports/wire-test-plan-gate/consistency-report.md` 追加勘误记账：`16e4d30` 为单剔除旧口径值，「新算法于目标机收集方生效」系误报更正（当时仅证明收集方内部四份自洽）；随修复轮 commit 入库
- [x] 2.3 修复 + 勘误 + 本 change 工件更新（proposal 范围、design 决策 7、tasks 重排）commit + push wire 分支

## 3. wire 分支重取证（目标机 worktree `~/.andops/worktrees/andops/feature/wire-test-plan-gate`）

- [x] 3.1 pull wire 分支 → 入口重跑四层（`test --layer unit/andops`、`unit/cli`、`systest`、`e2e`）→ 验证：`latest/` 四份 summary 全 `pass` 且 `code_fingerprint` == `merge_check.code_fingerprint(分支 HEAD 树)`（相对断言，与 G3 判定同口径；实测值记于执行留痕）→ 证据 commit + push

## 4. add-host-liveness-probe 补计划 + 重取证（目标机 worktree `~/.andops/worktrees/andops/feature/add-host-liveness-probe`）

- [x] 4.1 `git merge feature/wire-test-plan-gate`（祖先链 fast-forward：add-host 是 wire 的祖先，天然获得修复管道、主干同步与 wire 全部内容；若产生非 fast-forward 或冲突即停交人）
- [x] 4.2 新建 `dev-notes/test-plans/add-host-liveness-probe/README.md`，同构五段结构（表态段三层全 `needed`；通过标准以其旧证据 counts 为预期基线；声明重取证原因 = 指纹口径对齐与 merge 拓扑更新），验证：表态段符合 §1.3 fence 格式
- [x] 4.3 入口重跑四层取证 → 验证：`latest/` 四份 summary 全 `pass` 且 `code_fingerprint` == `merge_check.code_fingerprint(分支 HEAD 树)`（fast-forward 后与 wire 同树，相对断言同 3.1）→ commit（docs + 证据）+ push；用例失败根源若在 liveness 代码自身即停交人

## 5. 过闸自检（跨分支集成检查）

- [x] 5.1 宿主对两分支各跑 G3 检查（`skills/_shared` 门禁引擎：计划读面 + 指纹对账 + 份数对账），验证：两分支均获放行、无 CRITICAL；若仍拦按门禁输出修正后复跑

## Workflow follow-up

- 由 and-feature-admit 一轮收两分支。拓扑事实（收口顺序由 admit 裁定）：add-host 分支经 4.1 fast-forward 后与 wire 同树，两分支合并有先后依赖——先收 wire 则 add-host 合并为既有内容、先收 add-host 则 wire 合并残留其独有 commit；两 change（wire-test-plan-gate、add-host-liveness-probe）各自归档，master 收口提交与发布，一次 master 集成验证。
- 本 change（backfill-stranded-test-plans）自身随该 admit 轮归档。
