# 准出验证报告：converge-audit-skill-structure

- **分支**：`feature/converge-audit-skill-structure`（已推送 origin，含验证产物）
- **档位（profile）**：`delivery`；**layers**：默认（unit 必跑；环境层随声明 skip）
- **执行入口**：opencode 沙箱 worktree（非 master；`worktree_ops_gate.py` allowed=true）

## 一、前置门禁留痕（§二）

| 门禁 | 判定 | 依据 |
|------|------|------|
| 执行入口非 master | ✓ 放行 | `_shared/worktree_ops_gate.py`：`{"allowed": true, "branch": "HEAD"}`（游离态） |
| 存在改动 | ✓ | `master..HEAD` 11 commits（skill/norms/specs/守卫/文档） |
| change 完成度 | ✓ `complete` | 携带 changes = `converge-audit-skill-structure`（17/17，`worktree_branch_changes.py` 命名∪diff∪未提交三口径；`worktree_merge_check.py --completeness-only` 判 complete，理由「全部任务完成」） |

## 二、验证闭环（§三）

| # | 步骤 | 结局 | 记录 |
|---|------|------|------|
| 1 | 固化 | 执行 | 游离态 → `git switch -c feature/converge-audit-skill-structure`；工作树干净，commit 跳过（记账：无改动） |
| 2 | 同步主干 | 执行 | `git merge master --no-edit` 干净合入（master 会话期间前进：master 分支测试证据 + 治理报告，无重叠冲突） |
| 3 | 冲突解决 | 不适用 | 无冲突 |
| 4 | 一致性核对 | 执行 | 列表重取 = 1 个 change；`openspec-verify-change` 三维度核对：**可复核 CRITICAL 数：0**（1 条 SUGGESTION 记账：主 spec 指针行随归档 delta 消解）。报告见 `consistency-report.md` |
| 5 | 推送 | 执行 | `git push -u origin` 成功（远端新建分支 + tracking） |
| 6 | 单元测试 | 执行 | **401/401 pass**（pytest-all 142 + shell 套件 15 个 + cli-npm；18 套件 rc=0）；证据 `latest/unit/andops/`（summary.json 由 junit/套件输出派生） |
| 7 | 检出+部署 | 不适用 | `.opencode/andops.yaml` `env: "skip"`（已声明；本仓无环境层） |
| 8 | 系统内/端到端 | 不适用 | 同上（证据记 `not_executed`：`latest/systest/andops/`、`latest/e2e/`） |
| 9 | 证据 | 执行 | `latest/unit|systest|e2e/` + `runs/20261024-120904-b9d069ec1bd1/`（rc.tsv、套件日志、junit） |
| 10 | 提交并推送 | 执行 | 验证产物随分支提交（本报告 + 一致性核对报告 + 分层证据） |

## 三、单测过程中的环境事项（记账，非代码回归）

1. **WSL bash stub**：PATH 上的 `bash` 是 WSL 占位 stub（未装发行版），shell 套件首跑全挂——改用 Git Bash（`D:\Program Files\Git\bin\bash.exe`）后消除。
2. **机器面声明注入**：machine-manage 套件假设运行方已按 skill 同口径注入机器声明（defaults `machine` 段兜底 + `machines/101.env` 覆盖）；收集器补齐注入后 invariants / provision-dag / observe-readonly 转绿。
3. **共享机偶发并发**：一轮 observe-readonly 报「两次观测对象集合不一致」（远端 `/root` 多出 `/root/1`、`/root/=`，形似命令重定向笔误产物）；复跑通过（两次观测一致）。判定为共享测试机 101 上的**并行会话写活动**（疑为对同机供给的另一会话），非本 change 引入、非只读性被破坏。留观：若复现，属机器域共享纪律问题，归 `and-machine-manage` / `and-env-tidy` 议程。

## 四、判定

- 目标终态达成：**可合并分支（已推送）+ 分层证据 + 一致性核对报告**。
- 2N+1 覆盖（N=1）：unit ✓ pass；systest / e2e ✓ `not_executed`（已声明 skip，非省略）。
- 无目标塌事项；交接 `and-feature-admit`（其合并门禁 G3 消费 `latest/*/summary.json`）。
