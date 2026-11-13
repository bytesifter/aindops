# 静态自检证据（6.1 全量守卫）

- 时刻：2026-11-12 22:40（Asia/Shanghai）
- 基线：`feature/wire-priority-contract-consumers` @ `0025175b`（worktree `.agents/worktrees/feature/wire-priority-contract-consumers`）
- 结论：三项守卫全部退出 0

## 1. pytest 全量（`python -m pytest skills/_shared/tests/ -q`）

```
........................................................................ [ 42%]
........................................................................ [ 63%]
........................................................................ [ 84%]
......................................................                   [100%]
342 passed in 98.19s (0:01:38)
```

- 退出码：0
- 含本迭代新增/改造的 `test_check_issue_ledger.py` 10/10，其中**断言真实命中路径**：
  - `test_score_format_rejected`：评分格式坏样例（`55[4,2,1,3,4]`）→ rc=1，命中「评分列非法」断言
  - `test_p0_deferred_rejected`：`P0 + 暂缓` 坏样例 → rc=1，命中「P0 与暂缓互斥」断言（F-34 裁决的非法面）
  - `test_p0_dispatched_allowed`：`P0 + 已派发` 合法正例全绿（F-34 裁决的合法面）
  - `test_repo_ledger_passes`：真实台账（迁移后 9 列 22 行）rc=0

## 2. check_norms（`python skills/_shared/tests/check_norms.py .`）

```json
  "findings": [],
  "summary": {
    "errors": 0,
    "warnings": 0
  }
```

- 退出码：0（覆盖判据修订后的 AGENTS-priority.md：元数据 / 模态 / 引用锚 / 加粗承担模态等 13 项检查）

## 3. check_issue_ledger（`python skills/_shared/tests/check_issue_ledger.py`）

```
[issue-ledger] OK
```

- 退出码：0（真实台账：开放表 9 列 22 行，评分列原子记法 + P0 状态断言全过）

## 覆盖对照

| 需求 | 通过标准（test-plan） | 结果 |
|---|---|---|
| R-1 | 旧措辞 0 命中 / check_norms 0 / 版本 0.2 | ✓ |
| R-2 | 台账 9 列 22 行原子记法 / ledger rc=0 | ✓ |
| R-3 | pytest 10/10 / 源副本 diff 全 0 | ✓ |
| R-4 | 四标准指针各 1 处 / 八文件 diff 全 0 | ✓ |

## 入口轮（qualify · 机器 101 · shared-runner）

- ensure-ready：`check --json` → `{"overall":"pass"}`
- 分层执行：`test --layer unit --async` 双句柄 + `test --layer static --async`（同步完成）
- 句柄与结局：
  - `andops-unit-andops-bae2fc31`：wait rc=0 → collect rc=0，**368/368 pass**（fp `bae2fc31…`）
  - `andops-unit-cli-bae2fc31`：wait rc=0 → collect rc=0，**114/114 pass**（fp 同上）
  - `andops-static-shell-syntax-1794495301`：rc=0，证据落 `latest/checks/shell-syntax.json`（门禁首判 stale 即愈）
- 证据回分支：scp 自目标机 `test-reports/latest/` → 本迭代目录（收证即清 Job，TTL 兜底）
- 指纹一致性：证据 `bae2fc31…` = 本地现 tip（cacd8cdf）现算值；judge#1 快照 `978ebf9…` 为互引修复（8b6d6f52，非排除面文件）前的旧值，已被终态取代
- 本地补充：`warm` 入口未暴露（记不适用）；build/up 不适用（systest/e2e 计划豁免，无构建产物消费方）
