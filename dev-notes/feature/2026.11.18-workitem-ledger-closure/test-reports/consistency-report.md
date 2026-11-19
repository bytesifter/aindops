# change↔代码一致性核对报告（workitem-ledger-closure）

- 时间：2026-11-19 09:40
- 分支：feature/workitem-ledger-closure（HEAD 3a34199d，master 已合入 d3541b86）
- 核对对象：`add-workitem-dispatch`、`commit-ledger-writes`（本步重取，口径 = 第 3/4 门携带集）
- 方式：openspec validate 双过（skip_specs 合法）+ change 工件声明逐条对树机械核对（16 项）
- 判定档位（profile）：delivery

## 结论

**可复核 CRITICAL 数：0**

## 分组明细

### CRITICAL

（无——16 项声明核对全部命中树内事实，无带 `<file>:<lines>` 证据的未兑现声明。）

### WARNING

- D-2 取数弃选理由覆盖面：`plan_dispatch` 现产出「超出上限 / 暂缓未触发复议 / 在途」三类理由；design D1 提到的「P0 但非迭代形态」类语义弃选未单独实现（属人判层，门=人工确认兜底）。无位置证据，记账继续。

### SUGGESTION

- `parse_open_rows` 与两 checker 的 `_rows` 语义同构但实现仍各自维护（design 已声明收敛方向为 ledger.py 单实现；checker 侧收敛留待后续 change）。无位置证据，记账继续。

## 机械核对清单（16/16 过）

D-1 dispatch 流程行入 mode 表；D-2 parse_open_rows / plan_dispatch / verify_dispatch_targets 三函数在树；D-3 standards §八；D-4 两 checker 承接断言；D-5 F-08/F-09 存量迁移；D-6 mode-matrix 行；D-7 contracts/ledger.md 投影；D-8 norms 写者句；CW-1 precommit；CW-2 standards §九；CW-3 SKILL 落库义务；CW-4 norms 提交推送句；CW-5 contract §四指针。

（本报告 [禁止] 作为 and-feature-admit 合并门禁输入。）
