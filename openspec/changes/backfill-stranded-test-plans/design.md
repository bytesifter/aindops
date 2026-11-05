# Design

## Context

两分支状态（详见 proposal.md - Why）：

```
feature/wire-test-plan-gate（宿主 clever-comet @ b7bf341，已推送）
  证据：dev-notes/test-reports/wire-test-plan-gate/latest/ 四份 pass
  指纹 16e4d30（新算法，昨晚产出）——有效，只缺计划
feature/add-host-liveness-probe（无宿主 worktree；目标机
  192.168.56.101 ~/.andops/worktrees/andops/feature/add-host-liveness-probe）
  证据：目标机 worktree 内 dev-notes/test-reports/（今晨 09:20 产出）
  指纹 4cfdc8e（旧算法）——新算法下 stale，缺计划 + 缺有效证据
```

约束：

- 计划格式唯一权威 `./norms/AGENTS-test.md` §1.3（`test-stances` fence）与 §3.1（落点 `dev-notes/test-plans/<change>/README.md`）；证据语义 §3.2（寻址按指纹，[禁止] 按目录名判定）。
- 指纹排除面实证（`skills/_shared/worktree_merge_check.py`）：`FINGERPRINT_EXCLUDES = (dev-notes/test-reports/, dev-notes/test-plans/, dev-notes/governance/)`——计划与证据入库均不改变树指纹。
- 计划格式实例：`D:\code\andops\dev-notes\test-plans\align-language-norm-mechanisms\README.md`（五段结构）。
- 本机 PowerShell 无 grep/tail/heredoc；中文标点命令会被扫描器拒；openspec CLI 输出带 BOM。目标机操作经 ssh（BatchMode）。

## Goals / Non-Goals

**Goals:**

- 两分支各持一份合规测试计划，表态段可被 G3 机械解析且与已产/将产证据一致
- `add-host-liveness-probe` 在新指纹算法下重新持有一整套 pass 证据
- 两分支回到「可被 admit G3 放行」的健康态，admit 一轮可收两分支

**Non-Goals:**

- 不做 admit 收口本身（合并 / 归档 / master 集成验证归 and-feature-admit 流程，follow-up）
- 不改指纹算法、门禁引擎、规范文本、任何生产代码
- 不做新旧指纹算法双读兼容
- 不补「计划先于实现」的流程机制（openspec 工作台侧的机制位是未来 change 的种子，本 change 不碰）

## Decisions

### 决策 1：编排选路径 A（分别补齐），否决包含式收口

`feature/wire-test-plan-gate` 从 `feature/add-host-liveness-probe` HEAD（`b51b0a3`）落下，物理包含其内容；理论上可只收前者。否决理由：G3 逐分支判定，`add-host-liveness-probe` 已推送、必然出现在待合并盘点中，「已包含于其他分支」在 merge_check 引擎无对应物——收口轮要临场发明裁定语义，其 change 归档也成孤儿。省约 4 分钟机时换两个语义特例，不值。

### 决策 2：表态四层 `needed`，实跑什么表态什么

两分支表态段均为 unit / systest / e2e 三层 `needed`（表态段只有这三层；static 归声明面 `static_checks`，不进表态段）。昨晚 wire-test-plan-gate 实跑四层全 pass，`add-host-liveness-probe` 今晨实跑四层全 pass（旧指纹下）且重取证将复现。不写 `not_needed` 事后豁免——证据已产或将产，豁免语义用于改写事实会让计划在未来指纹对账中失真；G3 虽两种写法都放行（已产证据对 needed 层是超承诺不拦），表态与事实一致优先。

### 决策 3：重取证是算法迁移的一次性兑现，不做双读兼容

wire-test-plan-gate design 决策 5 已裁定：指纹算法变更走一次性迁移。`add-host-liveness-probe` 是唯一受影响分支（其证据早于排除面落地），重跑四层即完成迁移；引入新旧算法双读是为一个分支加永久复杂度，不做。

### 决策 4：执行落点分工

- 步骤 [1]（wire-test-plan-gate 补计划）：宿主 clever-comet 当前分支即是该 feature 分支，直接写 + commit + push。计划目录在排除面内，指纹不变，证据零改动。
- 步骤 [2]（add-host-liveness-probe）：宿主已无其专属 worktree（clever-comet 已切走），且证据产出依赖目标机入口（容器 / 收集方在机器面 `101`）。全程在目标机 worktree 做：merge master → 写计划 → 入口重跑四层 → commit + push（docs + 证据同一 commit）。
- 证据寻址提示：§3.2 寻址按 `summary.json` 的 `code_fingerprint`，不按目录名——重取证后 `latest/` 被新指纹证据覆盖是预期行为，旧证据留档于 `runs/`。

### 决策 5：merge master 的冲突处置边界

预期冲突与昨晚 wire-test-plan-gate 解的同款：测试清单 docstring（机械解：两侧条目并存）。规则：冲突若能机械合并（条目清单类、无语义互斥）则解之；一旦超出机械判定（§四语义冲突）即停，交人裁定——本 change 不携带着语义风险前进。

### 决策 6：计划「通过标准」从证据反推

理想流程中通过标准先于实现；本 change 是补课，通过标准从已产证据反推——wire-test-plan-gate 引用 `dev-notes/test-reports/wire-test-plan-gate/latest/` 四份 summary（unit andops 175 例 / unit cli 100 例 / systest 17 例 / e2e smoke），add-host-liveness-probe 以其旧证据 counts 为预期基线、重跑后以新证据为准。这是补课型计划的固有形态，qualify 前置门禁已把发现点提前，出生时点问题不在本 change 解决。

### 决策 7：指纹口径分裂的修复编排（执行期实证发现，任务组 2）

任务 1.2 验证揭出：wire change 只扩了判定方（`worktree_merge_check.py`）剔除面，收集方（`deploy.sh` `fingerprint()` 管道）仍单剔除——既有证据 `16e4d30`（单剔除口径，当时树上 plans 30 + governance 81 文件进了哈希）与 G3 判定值 `0f40e9e`（三剔除）天生不等，**补计划结构性过不了闸**；consistency-report「新算法于目标机收集方生效实证」系误报。修复编排：

- `deploy.sh` 管道同步三剔除（一行 `grep -v` 扩为三条），注释「字节级对齐门禁」恢复为真；修复打进 wire 分支（它是 wire change 的实现缺口，wire 分支尚在待合并态）。
- wire 分支重取证（原「补计划零重跑」承诺被口径分裂推翻，有修复这个正当理由后重跑约 4 分钟机时），证据字段与 G3 同口径（相对断言：`code_fingerprint` == 门禁对分支 HEAD 的实测树指纹；入口属被测产物，改它使旧证据过期是 §3.2 的正确行为）。
- add-host 分支 merge 目标由 master 改为 **wire 分支**（祖先链 fast-forward）：master 尚无修复，直接 merge master 拿不到新管道；fast-forward 天然获得修复 + 主干同步，且免去昨晚预期的测试清单冲突（wire 已解过同款）。
- consistency-report 只追加勘误节，不改写原文（留痕文件已推送，追加记账最诚实）。
- admit 收口顺序出现拓扑依赖（fast-forward 后两分支同树），交 admit 轮裁定（tasks Workflow follow-up 已如实记录）。

否决项：回退门禁三剔除（掏空 wire change 核心目的）、G3 兼容双口径（违反 wire design 决策 3 不做双读）。

## Risks / Trade-offs

- [add-host fast-forward 后两分支同树，admit 一方合并为空 --no-ff] → 收口报告记账即可，无语义风险（tasks follow-up 已记录交 admit 裁定）。
- [merge 冲突超机械判定] → 4.1 已改为 fast-forward 路线，预期零冲突；若 git 判定非 fast-forward 即停交人。
- [重跑暴露新失败（liveness 代码 × 新主干门禁面组合）] → 按门禁输出修正；失败根源在 liveness 代码自身即停交人。
- [表态段与声明面义务清单矛盾会拦 G3] → 表态格式逐字对齐 §1.3 fence 定义与已过闸实例，三层 needed 与 `test_units` 义务一致，风险低。
- [目标机 `latest/` 被新指纹证据覆盖] → 预期行为；旧证据在 `runs/<时间戳>-<指纹前7位>/` 留档，无损失。
- [约 8 分钟机时 + 目标机两轮往返] → 修复后两分支重取证的总成本，已接受（用户裁决选项 1）。

## Migration Plan

不适用——无行为变化，无部署面。产出即分支上的 commit（docs / docs+证据），随 admit 流程自然并入 master。

## Open Questions

（无。）
