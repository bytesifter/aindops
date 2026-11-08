# 全量验证留痕（8.1 / 8.2 / 8.3）

- 执行时刻：2026-11-08（feature/converge-dev-notes-action-taxonomy 工作树，迁移完成后）
- 执行环境：本机（无 kubectl；契约测试集群段按文件自身约定显式 SKIP，全量复跑归测试机）

## 8.1 引擎与入口全量

| 命令 | 结果 | 退出码 |
|------|------|--------|
| `python -m pytest skills/_shared/tests/ -q` | 288 passed | 0 |
| `bash deploy/tests/entry-contract.test.sh`（Git Bash） | pass=93 fail=0 skip=7 | 0 |

注：契约测试 SKIP 7 项 = (1)(2)(3)(5r)(6)(6d)(6i) 目标机链（需 kubectl + 集群真实出证）；离线段 (5)(7)-(11)(6n) 全绿，(6n) 页脚守卫证明 `dev-notes/feature/` 反查已生效。

## 8.2 全仓旧路径检索（norms/ skills/ deploy/ docs/，*.md *.py *.sh *.yaml *.json）

| 模式 | 命中 |
|------|------|
| `dev-notes/\d{4}\.\d{2}\.\d{2}-`（顶层旧迭代路径） | 0 |
| `dev-notes/proposals` | 0 |
| `dev-notes/requirements` | 2（均非残留） |
| `dev-notes/test-plans` | 0 |
| `dev-notes/governance/<时间戳>.md` 平文件式落点 | 0 |

2 处命中说明：
1. `norms/agents-defaults.yaml:136` —— `_shared/templates/dev-notes/requirements.md` 为**模板文件路径**（模板目录名 `dev-notes/`），非旧树目录引用，正则字面误中。
2. `docs/architecture/data.md:38` —— 本迭代新写的「史前三树已归档至 `dev-notes/archive/`」说明行本身，预期保留。

活跃面真残留 0。

## 8.3 新布局端到端复核（`worktree_merge_check.py --dir . --branch <分支>`）

| 分支 | iteration | iteration_status | docs_triad（R/D/T/互引） |
|------|-----------|------------------|--------------------------|
| feature/add-async-test-verbs | 2026.11.07-add-async-test-verbs | ok | ok/ok/ok/ok |
| feature/windows-nginx-frontdoor | 2026.11.07-windows-nginx-frontdoor | ok | ok/ok/ok/ok |
| feature/align-deploy-data-lifecycle | 2026.11.08-align-deploy-data-lifecycle | ok | ok/ok/ok/ok |
| feature/align-machine-dashboard-catalog | 2026.11.08-align-machine-dashboard-catalog | ok | ok/ok/ok/ok |
| feature/allow-verification-mutations | 2026.11.08-allow-verification-mutations | ok | ok/ok/ok/ok |
| feature/restore-executor-quota-and-dash-idle-semantics | 2026.11.08-restore-executor-quota-and-dash-idle-semantics | ok | ok/ok/ok/ok |

负例（不误读 archive/ 与 test-reports/）：

- 不存在分支 `feature/no-such-iteration-xyz` → `iteration_status=missing`，reason「未找到 `dev-notes/feature/<YYYY.MM.DD>-no-such-iteration-xyz/`」，fail-closed。
- archive 内真实 change 名 `feature/add-capability-unit-selection` → `iteration_status=missing`，reason 仅指向 `dev-notes/feature/` 基路径——引擎不误读 `archive/` 与 `test-reports/`。
