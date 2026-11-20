# 台账操作标准（and-workitem-register 内部权威）

本文件是 `and-workitem-register` 的**操作标准**：登记 / 定级 / 派发 / 关闭 / 查重 / 索引。台账 schema / 状态闭集在 `dev-notes/issues.md` / `backlog.md` 文件头；定级判据在 `norms/AGENTS-priority.md`；本文件只写操作面，不复述上述正文。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 一、输入

| 输入 | 来源 | 说明 |
|---|---|---|
| 待登记清单 | 收口 / 治理报告「实施发现 + 去向 / 待登记清单」 | 每条有去向 |
| 台账 | `dev-notes/issues.md` / `backlog.md` | 单写者，master worktree |
| 定级标签 | AI 逐维判断 | 每条标签带证据 |

## 二、判型与查重

- **最终判型**：现状不对（缺陷 / 债务）→ `issues.md`（F）；方向 / 能力缺失 → `backlog.md`（D）。harvest 等上游只给**建议类型**，最终类型由本 skill 判定；[禁止] 混记。
- 同证据 / 同影响面 → 合并，不新增行。
- 证据指针 [必须] 可指认；无证据的待登记项 [禁止] 登记。
- 编号稳定、不复用、不重排；新增取当前最大编号 +1（F-xx / D-xx）。

## 三、登记（register）

1. 读待登记清单；逐条查重。
2. 选目标台账：现状不对 = 问题（issues）；方向 / 能力缺失 = 需求（backlog）。
3. 逐维落标签（D1-D5），按 `AGENTS-priority.md` §四选闭集。
4. 算总分 + 保底，写「评分」列 `总分 [D1,D2,D3,D4,D5]`；「优先级」列按分带。
5. 写状态 / 去向：`待修` / `待立项` / `已派发(<change>)` / `暂缓(<复议触发点>)`。
6. 调用方报告写登记结果（编号 / 评分 / 档位 / 去向）。

## 四、定级（grade）

- 用 `scripts/ledger.py score` 复算：权重 / 保底 / 分带取 `agents-defaults.yaml` 的 `priority` 段。
- 只改当前行；[禁止] 整批重算、跨条目比较式打分。
- `P0 + 暂缓` 非法；`暂缓` 必须写复议触发点。

## 五、关闭（close）

- 关闭依据 = change / commit / 报告；日期 `YYYY-MM-DD`。
- 移入「已关闭（索引）」/「已交付 / 已拒绝（索引）」，写一句话 + 依据 + 日期。
- 归档 change 时 [必须] 复核其派发的台账项并关闭。
- 完整证据留在关闭它的 change / 报告，台账只留索引。

## 六、校验

- `check_issue_ledger.py` / `check_demand_backlog.py` 必须 rc=0。
- 评分列原子记法、P0 状态、暂缓复议点由 checker 断言；`已派发` / `已立项` 行「去向」须含 `承接:`（同 checker 断言）。
- 台账不参与准出 / 准入门禁；分数只用于排序与取数。

## 七、边界

- 只写台账；不改代码、不做 gate、不合并。
- 不替代收口 / 治理主流程；由调用方触发。
- 跨台账分数不可比；只在同一台账 / 同一迭代内排序。

## 八、派发（dispatch，流程）

全程在 **master worktree / master 分支**执行。**派发单位是「批次」，不是「单件」**：一次派发把 N 条台账项（可跨 `issues.md` / `backlog.md`）锁进同一迭代、同一工作树、同一分支；批次条数由人挑，无硬上限（`pick_n` 只作推荐提示，不截断取数）。取数判据消费 `norms/AGENTS-priority.md` §五-§六，数值取 `agents-defaults.yaml` `priority` 段，脚本内置兜底同值。

### 8.1 六步序列

1. **取数（机械）**：`scripts/ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md`——可派发项**全量**按总分降序出表；在途集从台账 `已派发` / `已立项` 行的 `承接:` **自动派生**（`in_flight_source=ledger`），承接的 worktree 不在现场即记 `anomalies`（[禁止] 静默当在途）；弃选理由只有「暂缓未触发复议点」「在途」两类。`已派发` / `已立项` 行直接不在候选内。
2. **候选呈现 → 人确认**（门）：呈现候选与理由；人挑任意 N 条或全拒。全拒 = 结束，无台账写入。
3. **写台账（锁定）**：逐条置 `已派发(<change_i>)`（需求侧 `已立项(<change_i>)`）；「去向」列记三段承接 `承接: <批次>-<feat_dir>/<feat_dir>/feature/<feat_dir>`——迭代名在派发时按「批次日期 + `feat_dir`」派生，[禁止] 写占位值；同一批次全部同值。`change_i` 取该行原「去向」的拟立名，无拟立名者不入批。
4. **落库（锁定成功判据）**：checker 双绿 → `git add dev-notes/issues.md dev-notes/backlog.md`（[禁止] `-A`）→ **一个**独立提交 `docs(ledger): dispatch <编号…> → <feat_dir>` → 领先 `origin/master` 即 push。失败即停并回退本次改动。
5. **建树**：`git worktree add .agents/worktrees/<feat_dir> -b feature/<feat_dir>`（[必须] 只建**一棵**）；失败 → 异常记账，**台账行保留**（名字确定性派生，排除障碍后重试）；确要放弃由 master 侧追加更正行。
6. **迁入**：会话工作目录切至该树；终态复核 `dispatch-verify --feat-dir <feat_dir> --item <编号…> --ledger … --require-worktree`；交回 `/openspec-propose` 立本批 change（迭代页脚 `**change 清单**` 声明本批全部 change）。

### 8.2 顺序不变量

**锁定先于建树**：台账提交已推送 = 锁定成功；建树失败不算锁定失败（异常记账）。[禁止] 在第 4 步完成前建树——杜绝「台账说已派发、树不存在」的假状态。

### 8.3 终态

**已派发并承接就绪** = 锁定提交已推送 + **一棵** worktree 已建且注册 + 会话已迁入。三件任一不满足即未达终态，按失败矩阵处置。

## 九、落库（全部写 mode 的提交义务）

register / grade / close / dispatch 的写动作结束 [必须] 以独立提交结束；committer = skill 本身（D-12 裁决），调用方与人不承担提交记忆义务。判据依据：`base-definition.md` §二「产物必达」。

### 9.1 序列

1. **前置复核（三道并发防线，F-68 判据）**：写前 `git pull --ff-only` 同步 master；写时整文件重写（[禁止] 行内拼接——行粘连的成因）；提交前重读盘面对比内存版，漂移即停交人。
2. **checker 双绿**：`check_issue_ledger.py` / `check_demand_backlog.py` rc=0（可经 `scripts/ledger.py precommit` 封装调用）。红则回退本次改动（`git checkout -- <台账>`，改动未提交，回退无损），[禁止] 把红树提交入库。
3. **独立提交**：`git add dev-notes/issues.md dev-notes/backlog.md`（[禁止] `-A`）→ 提交 `docs(ledger): <mode> <编号…>`。
4. **推送**：`rev-list --count origin/master..master > 0` → `push`（与 admit 收口提交的发布判据同款，不另造口径）。push 失败 → 停并报告，提交已在本地，[禁止] `--force`；origin 不可达 → 记 `push deferred`，不阻断写动作，下一动作顺带补推。

### 9.2 纪律

- **独立提交**：[禁止] 并入任何收口提交（admit / tidy / discard 的收口提交只含各自产物）；两者[禁止]混装。
- **幂等**：无差异不提交。
- **粒度 = 一次动作一个提交**：register 三条 + close 一条分两次调用即两个提交；**一次批次派发（N 条）= 一个提交**，不按条目拆；revert 粒度对齐动作粒度，台账提交历史本身即履历。
- **落库验收**：动作结束后 `git status --porcelain dev-notes` 为空且 `git log -1` 形如 `docs(ledger): <mode> …`。

**最后更新**：2026-11-19
**版本**：0.3.0
**相关文件**：`../../../dev-notes/issues.md`、`../../../dev-notes/backlog.md`、`../../../norms/AGENTS-priority.md`、`scripts/ledger.py`
