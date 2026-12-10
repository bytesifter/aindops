---
name: aind-workitem-register
version: 0.3.4
description: "工作项台账登记（能力 · 治理线单写者 · 执行入口=master worktree）：读入「实施发现 + 待登记清单」，查重后按能力轴判型（T 任务 / F 问题 / M 里程碑 / D 需求，判据见 references/ledger-standards.md §二）写入对应台账（编号稳定、证据可指认），输出登记结果供调用方报告留痕，写动作以独立提交结束。当收口 / 治理中发现需入台账的事项、要把报告里的待登记清单落库时使用。反触发：定级（走 aind-workitem-grade）、关闭（走 aind-workitem-close）、派发（走 aind-workitem-dispatch）、准出 / 准入 / 看管 / 废弃主流程（走 aind-feature-qualify / aind-feature-admit / aind-env-tidy / aind-feature-discard）。"
metadata:
  requires:
    bins: [python, git]
---

# aind-workitem-register 台账登记（能力 · 单写者）

本 skill 是**台账登记**的唯一入口：读入待登记清单 → 查重 → 判型（T/F/M/D，判据见 `references/ledger-standards.md` §二）→ 写台账 → 输出登记结果 → 独立提交。它不做定级、关闭、派发。

**执行入口**：**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。
**标准权威源**：`references/ledger-standards.md`（台账操作唯一权威；grade / close / dispatch 亦引用它）。
**共享引擎**：`./skills/_shared/scripts/ledger/ledger.py`（台账 skill 共用；机械计算、校验与**台账唯一写入口 `append`**——事件落盘即提交，两本 md 是 render 的只读投影）。

## 执行入口

**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `register` | 能力 | 治理 | prepare | — | — | ledger, report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `input` | 必填 | — | 路径 | 不适用（无引擎消费面） | 停止并报原因 |
| `ledger` | 可选 | `dev-notes/issues.md` / `dev-notes/backlog.md` / `dev-notes/milestones.md` / `dev-notes/tasks.md` | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --ledger | 取声明默认 |

- `input`：待登记清单（报告节 / JSON）
- `ledger`：目标台账


## 安全红线（永久 · 不随档位放宽）

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- **投影只读**：[禁止] 直接编辑 `issues.md` / `backlog.md`（render 只读投影，checker 以「投影 ≡ render(events)」对拍守卫）；事实修改 [必须] 经 `ledger.py append`（判据 `references/ledger-standards.md` §九-§十）。
- [禁止] 编造证据 / 分数 / 关闭依据；每条 [必须] 带来源。
- [禁止] `P0 + 暂缓`；`暂缓` [必须] 写可判定复议触发点。
- 本 skill 不做 gate、不修代码、不合并。
- **并发写**（F-68 判据，事件面口径）：引擎 append 前做 mtime + 字节哈希 check-aind-set，冲突即停交人；[禁止] 自动重试，[禁止] 整文件重写投影。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`。

## 义务

- **[义务]** 表行插入 [禁止] 带前导 / 尾随空行、[禁止] 以「表尾 + 空行 + 标题」为插入锚；写入后 [必须] 跑 `check_issue_ledger` / `check_demand_backlog` 复核（判据 `ledger-standards.md` §九）。

- **[义务]** 读入待登记清单，逐条**受理预检**（`ledger.py accept`，判据 `references/ledger-standards.md` §2.1：受理 / 合并 / 拒绝 / 暂缓四态 + 人判字段逐条处置留痕）。
- **[义务]** **判型**：按能力轴问序 T→F→M→D 首中即入册（F 坏了拉回 / M 建新换形 / D 既有增改，硬判据与边界先例以 `references/ledger-standards.md` §二为唯一权威）；[禁止] 混记，全不中交人裁决。
- **[义务]** 编号稳定、不复用、不重排；新增取当前最大编号 +1；证据指针 [必须] 可指认，无证据 [禁止] 登记。
- **[义务]** 登记 / 更新状态 / 去向；当期不处置标 `暂缓` + 复议触发点；复发候选带 `lineage: {first, count}`（[禁止] 改旧行编号）。
- **[义务]** 输出登记结果（编号 / 评分 / 档位 / 去向）供调用方报告留痕。
- **[义务] 落库**：写动作 [必须] 经 `ledger.py append` 落事件——落盘即自动提交（committer = ledger CLI，消息 `docs(ledger): <type> <id>`）→ `precommit` 复核 → 领先 `origin/master` 即 push。判据 `references/ledger-standards.md` §九。

## 停止（目标塌）

台账缺失 / 待登记清单不可读 / 编号冲突无法查重 / 台账 schema 非法 → 停，报告原因；[禁止] 猜编号、猜证据。

## 标准驱动

- 登记 / 查重 / 索引 [必须] 运行时引用 `references/ledger-standards.md`。
- 台账 schema / 状态闭集遵循 `./dev-notes/issues.md` / `./dev-notes/backlog.md` 文件头。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/ledger/ledger.py` | `append`（唯一写入口：schema + 幂等 + CAS + 提交）/ `plan`（按证据查重生成登记计划）/ `precommit`（落库前置校验，含投影对拍） |

## 反触发

- 定级 / 评分 → `aind-workitem-grade`；关闭 → `aind-workitem-close`；派发 → `aind-workitem-dispatch`。
- 准出 / 准入 / 看管 / 废弃主流程 → `aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`。
- 代码修复 / 审计分级 → 不在本 skill。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责登记动作。
- 评分计算可调共享引擎；判断仍归 AI / 调用方。
- 标准由本 skill 承载，grade / close / dispatch 引用、不复制。
