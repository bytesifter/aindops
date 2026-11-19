# Design

## Context

见 `proposal.md` - Why。设计侧两件事实：

1. 提交序列已经在姐妹 change `add-workitem-dispatch` 的锁定步（第 4 步）落地：checker → add 台账 → 独立提交 → 领先即 push。本 change 不发明新序列，只把同一序列收拢为 register / grade / close 的共用义务。
2. 台账提交与收口提交的边界已有立法可依：`integration-standards.md`「提交（仅本次运行产物）」+ `base-definition.md` §二「产物必达」——台账是记录类产物，归属 master，写完即达；收口提交只含收口产物，两者[禁止]混装。

## Goals / Non-Goals

**Goals：**

- 台账任何写动作结束时刻，工作区不含未提交的台账改动（可机械验收：`git status --porcelain dev-notes` 为空）；
- committer 唯一且明确 = skill 本身；
- 并发写不再产生行粘连 / 编号重复（F-68 的两类实测损坏被前置拦截）。

**Non-Goals：**

- 不改台账 schema / 状态闭集 / 列结构；
- 不做 `git add -A`、不碰收口提交的编排（那是 admit / tidy / discard 的事）；
- 不引入锁文件 / 守护进程级互斥——串行化靠「写前同步 + 提交前复核 + 冲突即停」的人力兜底，F-68 频率（每轮一次人写）支撑不了更重的机制。

## Decisions

### D1 提交义务挂在 mode 末尾，不是独立 mode

`commit` 不是用户可独立调用的能力，是每次写动作的收尾段；做成 mode 会诱导「只提交不写」的空跑。落点：`SKILL.md` 义务段加一条 `[义务] 落库`，正文指向 `ledger-standards.md` 提交段。备选「独立 `commit` mode」被否。

### D2 提交粒度 = 一次动作一个提交，不攒批

`register` 三条与 `close` 一条分两次调用 = 两个提交。理由：每条登记的可追溯性优先于提交数；revert 粒度对齐动作粒度。备选「会话结束攒批一提」被否：那正是 F-76 两轮叠加驻留的成因。

### D3 并发防线三道，全部前置

1. 写前 `git pull --ff-only`（master 落后即先同步）；
2. 写前读台账全文进内存，写时整文件重写（[禁止] 行内拼接——F-68 的行粘连即拼接产物）；
3. 提交前重读盘面对比内存版，漂移即停交人（期间有他人写入）。
checker（`check_issue_ledger.py`）保留为第 4 道结构兜底，不承担并发职责。

### D4 push 判据沿「领先即推」，不新增条件

`rev-list --count origin/master..master > 0` → push。与 admit 收口提交的发布判据同款（`integration-standards.md` §「发布」），不再造第二套口径。push 失败 → 停，报告原因，[禁止] `--force`；提交已在本地，重推即可。

### D5 红树不入库

checker 非零 → `git checkout -- dev-notes/issues.md dev-notes/backlog.md` 回退本次改动（改动尚未提交，回退无损），报告失败原因。备选「带红提交后修复」被否：红行入库会让下游读面（取数 / admit 复核）消费损坏结构。

## Risks / Trade-offs

- [整文件重写丢掉他人未提交的并发行] → D3 第 3 道在提交前拦截；写窗口内（秒级）两写者相撞的概率由「master 侧单写者」纪律压低，残余风险交人判。
- [register 高频调用产生提交噪音] → 幂等（无差异不提交）+ 粒度对齐动作（D2）是可接受的账本噪音；日志型台账的提交历史本身就是履历。
- [push 依赖 origin 可达] → 不可达时提交仍已落库（本地 master），记账 `push deferred`，下一动作顺带补推；[禁止] 因此阻断写动作。

## 验证面

`test_workitem_ledger.py`（提交前置校验辅助）→ `check_issue_ledger.py` / `check_demand_backlog.py` → `check_norms.py <仓库根>` → `local_copy_sync.py` + `check_skill_copy_sync.py`；行为验收：一次 `register` 后 `git status --porcelain dev-notes` 为空且 `git log -1` 为 `docs(ledger): register …`。
