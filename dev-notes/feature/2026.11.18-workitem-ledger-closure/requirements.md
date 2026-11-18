# 迭代需求：workitem-ledger-closure

本文件按 `skills/_shared/templates/dev-notes/requirements.md` 模板结构填写（三段契约：fence 外说明不参与判据；fence 内为骨架）。受众三面：机器读面 = 骨架 fence（`docs_triad` 门禁机械读取）；人读面 = 正文；交接面 = 无。

```markdown
# 迭代需求：workitem-ledger-closure

- 分支：feature/workitem-ledger-closure
- 批次：2026.11.18

## 需求清单

- R-1 台账派发流程：`and-workitem-ledger` 增 `dispatch` 流程 mode，按「取数 → 人确认 → 写台账锁定 → 独立提交推送 → 建 worktree → 会话迁入」六步序列执行，锁定提交已推送先于建树
- R-2 取数机械核心：`scripts/ledger.py` 提供开放表解析、按总分降序取前 `priority.pick_n` 的候选与逐条弃选理由（在途 / 暂缓 / 超上限）、dispatch 目标机械校验（master 自检 + worktree / branch / change 三名一致）
- R-3 承接可复核：`已派发` / `已立项` 行「去向」列 [必须] 含 `承接:` 记录，由 `check_issue_ledger.py` / `check_demand_backlog.py` 断言；存量 F-08 / F-09 迁移为新格式
- R-4 台账落库义务：`register` / `grade` / `close` 写动作结束 [必须] 以独立提交结束（checker 双绿 → add 台账 → `docs(ledger): …` → 领先即 push），committer = skill，与收口提交互不混装

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账「只进不出」的出口缺位（D-11），每轮取数靠人考古；承接无登记已在 F-82/F-83 实证失真 |
| R-2 | P1 | 取数不可复算则 R-1 的候选不可信；机械校验缺位则承接状态凭口头 |
| R-3 | P1 | 承接事实不可复核 = R-1 的终态不可验收；checker 是唯一机械守卫 |
| R-4 | P1 | 台账不落库可被 reset 丢失（F-76 两轮实证 + D-12 用户裁决 committer = skill） |

## 判据摘要

- R-1：`ledger.py dispatch-verify --change <c> --require-worktree` ok；SKILL.md mode 表含 dispatch 流程行（check_skill_contracts 通过：流程行有终态与门）
- R-2：`test_workitem_ledger.py` 全绿（解析 / 排序取数 / 弃选理由 / 三名一致 / worktree 缺失检出）；真实台账 `dispatch-plan` 输出候选与弃选理由
- R-3：两 checker 对现台账 rc=0；构造缺 `承接:` 的已派发行时 rc=1 且 findings 指向该行
- R-4：一次写动作后 `git status --porcelain dev-notes` 为空且 `git log -1` 形如 `docs(ledger): …`；红树（人为构造列数错）时改动被回退、不产生提交

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 本轮只改 andops 仓内 skill / 契约 / 守卫；下游项目经 `and update` 继承后自动获得新 mode，无契约断裂 | 否 | 无 |
```
